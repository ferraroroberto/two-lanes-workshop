"""Does the page say what the API says? A heuristic, labelled as one wherever it is shown.

A fresh app shows every tool available, which proves little, so a short tour first puts
tools in each status the step's contract allows. A refused action is no matter: whatever
state the lane ends in, its page and its API must agree on it.
"""
from __future__ import annotations

from typing import Optional

from src.workshop.judge.model import PageCheck
from src.workshop.lane_app import LaneApp
from src.workshop.page import canonical, row_status, tool_row

# Seed ids. Each member holds at most one loan, so the tour stays within every tier's limit.
DRILL, LADDER, WASHER, SAW = 1, 2, 4, 5
NOA, IKER, SOFIA = 1, 2, 3


def tour(app: LaneApp, step: int) -> None:
    """Leave tools on loan, reserved, damaged and under repair, as far as the step goes."""
    if step >= 1:
        app.request("POST", "/api/loans", {"tool_id": DRILL, "member_id": NOA})
    if step >= 2:
        loan = app.request("POST", "/api/loans", {"tool_id": LADDER, "member_id": IKER}).data
        app.request("POST", "/api/reservations", {"tool_id": LADDER, "member_id": SOFIA})
        loan_id = loan.get("loan_id") if isinstance(loan, dict) else None
        if loan_id is not None:
            app.request("POST", f"/api/loans/{loan_id}/return")
    if step >= 4:
        app.request("POST", f"/api/tools/{WASHER}/damage")
        app.request("POST", f"/api/tools/{SAW}/damage")
        app.request("POST", f"/api/tools/{SAW}/repair-start")


def _api_status(app: LaneApp, tool_id: object) -> Optional[str]:
    tool = app.request("GET", f"/api/tools/{tool_id}").data
    word = tool.get("status") if isinstance(tool, dict) else None
    return canonical(word) if isinstance(word, str) else None


def check_page(app: LaneApp, step: int) -> Optional[PageCheck]:
    """None when the page or the tool list cannot be read at all."""
    tour(app, step)
    tools = app.request("GET", "/api/tools").data
    page = app.request("GET", "/")
    if not isinstance(tools, list) or page.status != 200:
        return None
    disagree, unknown = [], []
    named = [tool for tool in tools if isinstance(tool, dict) and isinstance(tool.get("name"), str)]
    for tool in named:
        name = tool["name"]
        row = tool_row(page.text, name)
        shown = row_status(row, name) if row else None
        said = _api_status(app, tool.get("id"))
        if shown is None or said is None:
            unknown.append(name)
        elif shown != said:
            disagree.append(name)
    return PageCheck(checked=len(named), disagree=disagree, unknown=unknown)
