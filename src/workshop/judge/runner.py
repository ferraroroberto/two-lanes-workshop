"""Run a judge pack against one lane: pytest in-process, a fresh copy of the app for every test.

A fresh app per test keeps one failure from spilling into the next. A start takes a couple
of seconds and a test far less, so the next few apps start while the current test runs.
"""
from __future__ import annotations

import contextlib
import io
import tempfile
from collections import deque
from collections.abc import Callable, Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from typing import Any, Optional

import httpx
import pytest

from src.workshop.judge.model import FAILED, NOT_RUN, PASSED, Outcome
from src.workshop.lane_app import DidNotStart, LaneApp
from src.workshop.shop import WorkshopError
from src.workshop.writes import put_bytes, put_text

#: Apps starting at once while a test runs: enough to hide the start, light on a laptop.
AHEAD = 3
REQUEST_TIMEOUT_S = 5
#: The marker on a test of a rule the change request leaves to a question (docs/judge.md).
OPEN_RULE = "open_rule"
#: The judge packs, and the aging factory's hidden suite (docs/aging.md).
PYTEST_INI = ("[pytest]\npython_files = step_*.py backlog_*.py\npython_functions = test_*\n"
              f"markers =\n    {OPEN_RULE}: a rule the change request leaves to a question\n")


class AppSupply:
    """Fresh apps for one lane, each started ahead of the test that takes it."""

    def __init__(self, folder: Path, python: Path, count: int, *, dead_reason: str = "",
                 start_timeout: float = 30) -> None:
        self.folder, self.python, self.start_timeout = folder, python, start_timeout
        self.dead_reason = dead_reason
        self._left = 0 if dead_reason else count
        self._queued: deque[Future[LaneApp]] = deque()
        self._pool = ThreadPoolExecutor(max_workers=AHEAD, thread_name_prefix="judge-app")
        self._fill()

    def _start(self) -> LaneApp:
        app = LaneApp(self.folder, self.python, self.start_timeout)
        try:
            return app.__enter__()
        except OSError as exc:
            raise DidNotStart(str(exc)) from exc

    def _fill(self) -> None:
        while self._left and len(self._queued) < AHEAD:
            self._queued.append(self._pool.submit(self._start))
            self._left -= 1

    @contextlib.contextmanager
    def fresh(self) -> Iterator[LaneApp]:
        if self.dead_reason:
            raise DidNotStart(self.dead_reason)
        if not self._queued:
            raise DidNotStart("no copy of the app was prepared for this test")
        future = self._queued.popleft()
        self._fill()
        app = future.result()
        try:
            yield app
        finally:
            app.__exit__(None, None, None)

    def close(self) -> None:
        """Stop every app still starting or waiting, so none outlives the judge."""
        self._left = 0
        while self._queued:
            future = self._queued.popleft()
            if future.cancel():
                continue
            with contextlib.suppress(DidNotStart):
                future.result().__exit__(None, None, None)
        self._pool.shutdown(wait=True)


def _detail(exc: BaseException) -> str:
    """What went wrong, as the test or the failure states it, never as a traceback."""
    if isinstance(exc, AssertionError):
        first = str(exc).splitlines()[0].strip() if str(exc) else ""
        return "" if first.startswith("assert ") else first
    if isinstance(exc, DidNotStart):
        return "a fresh copy of the app did not start"
    if isinstance(exc, httpx.TimeoutException):
        return f"the app did not answer within {REQUEST_TIMEOUT_S} s"
    if isinstance(exc, httpx.TransportError):
        return "the app stopped answering"
    if isinstance(exc, ValueError):
        return "the answer is not the JSON the contract describes"
    return f"the answer could not be read ({type(exc).__name__})"


def _sentence(item: pytest.Item) -> str:
    doc = (getattr(item, "function", None).__doc__ or "").strip()
    return doc.splitlines()[0].strip().rstrip(".") if doc else item.name.replace("_", " ")


class _Judging:
    """The pytest plugin: provides `api` and records each test's outcome in collection order."""

    def __init__(self, supply_for: Callable[[int], AppSupply]) -> None:
        self._supply_for = supply_for
        self.supply: Optional[AppSupply] = None
        self.order: list[str] = []
        self.sentences: dict[str, str] = {}
        self.open_rules: set[str] = set()
        self.outcomes: dict[str, str] = {}
        self.details: dict[str, str] = {}
        self.broken: list[str] = []

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.failed:
            lines = str(report.longrepr).strip().splitlines()
            self.broken.append(f"{report.nodeid}: {lines[-1] if lines else 'it could not be collected'}")

    def pytest_collection_finish(self, session: pytest.Session) -> None:
        self.order = [item.nodeid for item in session.items]
        self.sentences = {item.nodeid: _sentence(item) for item in session.items}
        self.open_rules = {item.nodeid for item in session.items if item.get_closest_marker(OPEN_RULE)}
        self.supply = self._supply_for(len(session.items))

    @pytest.fixture
    def api(self) -> Iterator[httpx.Client]:
        assert self.supply is not None
        with self.supply.fresh() as app:
            # trust_env off: a network proxy must not see a loopback request.
            with httpx.Client(base_url=f"http://127.0.0.1:{app.port}", timeout=REQUEST_TIMEOUT_S,
                              trust_env=False) as client:
                yield client

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_makereport(self, item: pytest.Item, call: pytest.CallInfo[Any]) -> Any:
        report = yield
        if call.excinfo is not None and report.failed:
            self.details.setdefault(item.nodeid, _detail(call.excinfo.value))
        return report

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.when == "call":
            self.outcomes[report.nodeid] = PASSED if report.passed else FAILED
        elif report.when == "setup" and not report.passed:
            self.outcomes[report.nodeid] = NOT_RUN


def run_tests(pack: dict[str, bytes], folder: Path, python: Path, *, dead_reason: str = "") -> list[Outcome]:
    """Every test in the pack against the lane's app; a lane whose app is dead gets every test `not run`."""
    with tempfile.TemporaryDirectory(prefix="judge-", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        for name, data in pack.items():
            put_bytes(root / name, data)
        put_text(root / "pytest.ini", PYTEST_INI)
        plugin = _Judging(lambda count: AppSupply(folder, python, count, dead_reason=dead_reason))
        args = [str(root), "-c", str(root / "pytest.ini"), "--rootdir", str(root), "--import-mode=importlib",
                "--noconftest", "-p", "no:cacheprovider", "-p", "no:logging", "-q"]
        chatter = io.StringIO()
        try:
            with contextlib.redirect_stdout(chatter), contextlib.redirect_stderr(chatter):
                code = pytest.main(args, plugins=[plugin])
        finally:
            if plugin.supply is not None:
                plugin.supply.close()
    if plugin.broken or code not in (pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED):
        problem = "; ".join(plugin.broken) or f"pytest exit {int(code)}"
        raise WorkshopError(f"the judge pack could not be run: {problem}")
    return [Outcome(name=nodeid, sentence=plugin.sentences[nodeid], outcome=plugin.outcomes.get(nodeid, NOT_RUN),
                    detail=plugin.details.get(nodeid, ""), open_rule=nodeid in plugin.open_rules)
            for nodeid in plugin.order]
