"""One app, one loopback connection: the judge must not open a connection per request or per poll."""
from __future__ import annotations

import socket
import sys
from pathlib import Path

import pytest

from src.workshop.judge.runner import run_tests
from src.workshop.lane_app import LaneApp
from src.workshop.shop import CLONE_ROOT

STARTER = CLONE_ROOT / "data" / "starter"
PACK = {"step_00_reuse.py": (
    "def test_first(api):\n"
    "    for _ in range(4):\n"
    "        assert api.get('/api/tools').status_code == 200\n"
    "\n"
    "def test_second(api):\n"
    "    assert api.get('/api/tools').status_code == 200\n"
    "    assert api.get('/').status_code == 200\n").encode("utf-8")}


@pytest.fixture
def connects(monkeypatch: pytest.MonkeyPatch) -> list[tuple]:
    """Every loopback connect this process makes, successful or not."""
    seen: list[tuple] = []
    real = socket.socket.connect

    def counting(self: socket.socket, address: tuple) -> None:
        if address[0] == "127.0.0.1":
            result = real(self, address)
            # Only a connection that was made: the boot wait's refused tries are not reuse.
            seen.append(address)
            return result
        return real(self, address)

    monkeypatch.setattr(socket.socket, "connect", counting)
    return seen


def test_requests_to_one_app_share_one_connection(connects: list[tuple]) -> None:
    with LaneApp(STARTER, Path(sys.executable)) as app:
        for _ in range(5):
            assert app.request("GET", "/api/tools").status == 200
        assert app.request("GET", "/nothing-here").status == 404
        port = app.port
    assert [address[1] for address in connects] == [port]


def test_the_judge_opens_one_connection_per_app(connects: list[tuple]) -> None:
    outcomes = run_tests(PACK, STARTER, Path(sys.executable))
    assert [outcome.outcome for outcome in outcomes] == ["passed", "passed"]
    # Two tests, two fresh apps, and 5 and 2 requests on them: two connections, not seven or more.
    assert len(connects) == 2 and len({address[1] for address in connects}) == 2



def test_the_answer_picker_keeps_one_client(monkeypatch: pytest.MonkeyPatch) -> None:
    from src.workshop.dryrun import answers

    monkeypatch.setattr(answers, "_picker_client", None)
    first = answers._picker()
    try:
        assert answers._picker() is first
    finally:
        first.close()
