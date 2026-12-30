"""The step 7 replay: what it concludes from a lane's answers, and from a real lane process."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Optional

import pytest

from src.workshop.bug import AGREE, DISAGREE, NOT_CONFIRMED, replay
from src.workshop.lane_app import DidNotStart, LaneApp, Reply
from src.workshop.page import row_status, tool_row
from src.workshop.shop import CLONE_ROOT

PAGE = "<table><tr><td>family tent</td><td>{status}</td><td><button>Borrow</button></td></tr></table>"


class FakeLane:
    """A lane that accepts every step, then answers with the given page, status and borrow."""

    def __init__(self, page: str, api: str, borrow: int) -> None:
        self.page, self.api, self.borrow = page, api, borrow
        self.asked: list[str] = []

    def request(self, method: str, path: str, body: Optional[dict] = None) -> Reply:
        self.asked.append(f"{method} {path}")
        if path == "/":
            return Reply(200, PAGE.format(status=self.page))
        if path == "/api/tools/3":
            return Reply(200, json.dumps({"status": self.api}))
        if path.endswith("/waitlist"):
            return Reply(200, "[]")
        if method == "POST" and path == "/api/loans":
            scenario_loan = self.asked.count("POST /api/loans") == 1
            return Reply(201, '{"loan_id": 1}') if scenario_loan else Reply(self.borrow, "{}")
        return Reply(200, "{}")


@pytest.mark.parametrize(
    ("page", "api", "borrow", "verdict"),
    [
        ("available", "available", 201, AGREE),
        ("available", "available", 409, DISAGREE),  # the field report
        ("available", "reserved", 409, DISAGREE),
        ("on loan", "borrowed", 409, AGREE),
        ("?", "available", 201, NOT_CONFIRMED),
    ],
)
def test_the_verdict_compares_page_api_and_a_loan_request(page: str, api: str, borrow: int, verdict: str) -> None:
    lane = FakeLane(page, api, borrow)
    assert replay(lane).verdict == verdict
    assert lane.asked[:5] == [
        "PUT /api/clock", "POST /api/loans", "POST /api/reservations", "POST /api/loans/1/return", "PUT /api/clock",
    ]
    assert lane.asked[-1] == "POST /api/loans", "the loan attempt changes state, so it goes last"


def test_button_words_are_not_read_as_a_status() -> None:
    row = tool_row(PAGE.format(status="under repair"), "family tent")
    assert row_status(row, "family tent") == "under_repair"
    assert tool_row("<p>family tent</p>", "family tent") is None


def test_a_form_label_is_not_read_as_a_status() -> None:
    # A checkbox's caption names the action, as a button's does: the row's status is still on_loan.
    page = ('<table><tr><td>family tent</td><td class="status">on_loan</td>'
            '<td><label><input type="checkbox"> Damaged</label></td></tr></table>')
    assert row_status(tool_row(page, "family tent"), "family tent") == "on_loan"


def test_a_lane_without_the_endpoints_is_not_confirmed() -> None:
    """The untouched starter answers 404 to every action, so agreement cannot be claimed."""
    with LaneApp(CLONE_ROOT / "data" / "starter", Path(sys.executable)) as app:
        seen = replay(app)
    assert (seen.page, seen.api_word) == ("available", "available")
    assert seen.verdict == NOT_CONFIRMED
    assert seen.broken_steps


def test_a_lane_that_cannot_start_says_why(tmp_path: Path) -> None:
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text("raise RuntimeError('boom in lane')\n", encoding="utf-8")
    with pytest.raises(DidNotStart, match="boom in lane"):
        with LaneApp(tmp_path, Path(sys.executable)):
            pass


def test_a_lane_runs_its_own_app_whatever_pythonpath_it_inherits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A regular `app` package on PYTHONPATH outranks a lane's `app` folder that has no `__init__.py`."""
    other, lane = tmp_path / "other", tmp_path / "lane"
    (other / "app").mkdir(parents=True)
    (other / "app" / "__init__.py").write_text("", encoding="utf-8")
    (lane / "app").mkdir(parents=True)
    (lane / "app" / "main.py").write_text("raise RuntimeError('boom in lane')\n", encoding="utf-8")
    monkeypatch.setenv("PYTHONPATH", str(other))
    with pytest.raises(DidNotStart, match="boom in lane"):
        with LaneApp(lane, Path(sys.executable)):
            pass
