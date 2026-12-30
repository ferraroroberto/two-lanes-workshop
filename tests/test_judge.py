"""The judge end to end: real lanes in git, real app processes, a sealed fixture pack.

The fixture lanes are `tests/fixtures/judge/`: "clean" is a tidy lane through step 2,
"messy" a lane A with synonyms, a broken waitlist and a main.py padded here to lane A's size.
"""
from __future__ import annotations

import json
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Optional

import pytest
import pyzipper

from src.workshop.judge import command
from src.workshop.lanes import commit_all, git, init_repository
from src.workshop.shop import CLONE_ROOT, Workshop

FIXTURES = Path(__file__).parent / "fixtures" / "judge"
PASSWORD = "fixture-step-two"
#: Generated legacy reports that bring the messy main.py to lane A's size.
PADDING_FUNCTIONS, PADDING_BRANCHES = 13, 28


def _padding() -> str:
    chunks = []
    for index in range(PADDING_FUNCTIONS):
        lines = [f"def legacy_report_{index}(tools):", "    lines = []", "    for t in tools:"]
        for branch in range(PADDING_BRANCHES):
            lines.append(f"        if t.get('state') == 'borrowed' and t.get('value_eur', 0) > {branch}:")
            lines.append(f"            lines.append(t['name'] + ' {index}.{branch}')")
        lines.append("    return lines")
        chunks.append("\n".join(lines))
    return "\n\n\n" + "\n\n\n".join(chunks) + "\n"


def _lane(shop: Workshop, name: str, fixture: Optional[str] = None, *, pad: bool = False,
          main: Optional[str] = None) -> Path:
    lane = shop.lane(name)
    shutil.copytree(CLONE_ROOT / "data" / "starter", lane, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    if fixture:
        shutil.copytree(FIXTURES / fixture, lane, dirs_exist_ok=True)
    if pad:
        with (lane / "app" / "main.py").open("a", encoding="utf-8") as source:
            source.write(_padding())
    if main is not None:
        (lane / "app" / "main.py").write_text(main, encoding="utf-8")
    init_repository(lane)
    commit_all(lane, "fixture")
    return lane


@pytest.fixture
def shop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # The test machine's clipboard is not the test's to change.
    monkeypatch.setattr(command, "copy_to_clipboard", lambda text: True)
    return Workshop(clone=tmp_path / "clone", home=tmp_path / "two-lanes", keep=tmp_path / "keep")


@pytest.fixture
def started(monkeypatch: pytest.MonkeyPatch) -> list[subprocess.Popen]:
    """Every process the judge starts, to prove none outlives it."""
    processes: list[subprocess.Popen] = []
    real = subprocess.Popen

    def spy(*args, **kwargs) -> subprocess.Popen:
        process = real(*args, **kwargs)
        processes.append(process)
        return process

    monkeypatch.setattr(subprocess, "Popen", spy)
    return processes


def _snapshot(lane: Path) -> tuple[str, str]:
    return git(lane, "rev-parse", "HEAD"), git(lane, "status", "--porcelain", "--ignored")


def _judged(shop: Workshop, step: str, caplog: pytest.LogCaptureFixture, **options) -> str:
    """What the participant reads: every line the judge logs."""
    caplog.set_level(logging.INFO, logger="workshop")
    assert command.judge(shop, step, **options) == 0
    return "\n".join(record.getMessage() for record in caplog.records)


def test_judge_0_on_two_fresh_lanes(shop: Workshop, started: list[subprocess.Popen],
                                    caplog: pytest.LogCaptureFixture) -> None:
    lanes = [_lane(shop, name) for name in ("a", "b")]
    before = [_snapshot(lane) for lane in lanes]
    out = _judged(shop, "0", caplog, answer=lambda: pytest.fail("step 0 asks nothing"))
    assert "STEP 0  A 3/3 · page ✓ · 93 loc · 0 statuses\n        B 3/3 · page ✓ · 93 loc · 0 statuses" in out
    assert "Both lanes are clean" in out
    assert [_snapshot(lane) for lane in lanes] == before, "the judge changed a lane"
    assert started and all(process.poll() is not None for process in started), "an app outlived the judge"


def test_the_messy_lane_gets_the_golden_score_line_and_summary(
        shop: Workshop, started: list[subprocess.Popen], caplog: pytest.LogCaptureFixture) -> None:
    _lane(shop, "a", "messy", pad=True)
    _lane(shop, "b", "clean")
    (shop.clone / "data" / "vault").mkdir(parents=True)
    with pyzipper.AESZipFile(shop.clone / "data" / "vault" / "judge-02.zip", "w", encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(PASSWORD.encode())
        for test in sorted((FIXTURES / "pack").glob("step_*.py")):
            archive.writestr(f"tests/{test.name}", test.read_bytes())

    out = _judged(shop, "2", caplog, ask=lambda prompt: PASSWORD, answer=lambda: "7 y 2")
    golden = (FIXTURES / "golden" / "step-2.txt").read_text(encoding="utf-8")
    assert golden in out
    record = json.loads((shop.home / "results.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert record["prompts"] == {"a": 7, "b": 2} and record["step"] == "2"
    assert golden.startswith(record["score_line"]) and golden.endswith(record["summary"] + "\n")
    assert all(process.poll() is not None for process in started), "an app outlived the judge"


def test_an_app_that_does_not_start_scores_zero(shop: Workshop, started: list[subprocess.Popen],
                                                caplog: pytest.LogCaptureFixture) -> None:
    _lane(shop, "a", main="this is not python\n")
    _lane(shop, "b")
    out = _judged(shop, "0", caplog, explain=True)
    assert "STEP 0  A 0/3 · app did not start · 27 loc · 0 statuses" in out
    assert "Lane A: The app did not start, so all 3 checks score 0." in out
    assert "app          did not start: " in out
    report = (shop.home / "judge-0.md").read_text(encoding="utf-8")
    assert "A 0/3 · app did not start" in report and "solo lectura" in report
    assert all(process.poll() is not None for process in started), "an app outlived the judge"


def test_final_adds_the_cost_from_the_recorded_answers(shop: Workshop, caplog: pytest.LogCaptureFixture,
                                                       monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("a", "b"):
        _lane(shop.for_step("final"), name)
    shop.home.mkdir(parents=True, exist_ok=True)
    answers = [{"step": "1", "prompts": {"a": 5, "b": 2}}, {"step": "2", "prompts": {"a": 4, "b": 1}}]
    (shop.home / "results.jsonl").write_text("".join(json.dumps(a) + "\n" for a in answers), encoding="utf-8")
    # The final pack's tests are step 0's here: what is under test is the cost line.
    monkeypatch.setattr(command, "load_pack", lambda shop, label, ask: _step0_pack())
    out = _judged(shop, "final", caplog, answer=lambda: pytest.fail("the final run asks nothing"))
    assert "STEP FINAL  A 3/3" in out
    assert ("Cost: lane A took 9 prompts and lane B 3, over the 2 steps with an answer. "
            "Steps 3, 4, 5, 6, 7 have no answer, so their cost is not confirmed.") in out


def _step0_pack() -> dict[str, bytes]:
    from src.workshop.judge.packs import STEP0

    return {path.name: path.read_bytes() for path in STEP0.glob("step_*.py")}
