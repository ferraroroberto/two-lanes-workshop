"""`workshop bug`: replay the step 7 field scenario in both workshop lanes.

Reserve, let the reservation expire, damage, repair; then ask the page, the API and
a loan request the same question and print what each one says.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

from src.workshop.lane_app import DidNotStart, LaneApp, Reply
from src.workshop.lanes import require_lane
from src.workshop.page import canonical, row_status, tool_row
from src.workshop.shop import EXIT_NOT_CONFIRMED, LANES, Workshop, venv_python

log = logging.getLogger("workshop")

# Seed ids: the field report is Noa and the family tent.
TENT, TENT_NAME = 3, "family tent"
NOA, IKER = 1, 2
#: The step whose field report this replays, which also names the round it runs in.
BUG_STEP = 7
START_DAY, AFTER_EXPIRY = "2027-03-01", "2027-03-04"

AGREE, DISAGREE, NOT_CONFIRMED = "agree", "DISAGREE", "not confirmed"
# The tent and Noa are seed data, so these mean the lane has no loan endpoint to ask.
NO_ENDPOINT = (404, 405)


@dataclass(frozen=True)
class Seen:
    """What the lane showed after the scenario; None is something it did not establish."""

    page_row: Optional[str]
    page: Optional[str]
    api_word: Optional[str]
    waitlist_first: Optional[int]
    borrow: Optional[int]
    broken_steps: int

    @property
    def expected_borrow(self) -> Optional[int]:
        """What the contract says a loan request by Noa gets, given the status the API reports."""
        status = canonical(self.api_word or "")
        if status == "available":
            return 201
        if status == "reserved":
            if self.waitlist_first is None:
                return None
            return 201 if self.waitlist_first == NOA else 409
        return 409 if status else None

    @property
    def verdict(self) -> str:
        status = canonical(self.api_word or "")
        borrow = None if self.borrow in NO_ENDPOINT else self.borrow
        pairs = ((self.page, status), (borrow, self.expected_borrow))
        if any(first is not None and second is not None and first != second for first, second in pairs):
            return DISAGREE
        unknown = any(value is None for pair in pairs for value in pair)
        return NOT_CONFIRMED if unknown or self.broken_steps else AGREE


def replay(app: LaneApp) -> Seen:
    broken = 0

    def step(label: str, method: str, path: str, body: Optional[dict] = None) -> Reply:
        nonlocal broken
        reply = app.request(method, path, body)
        ok = reply.status is not None and 200 <= reply.status < 300
        broken += not ok
        log.info("  %s %-34s %s", "·" if ok else "⚠️", label, reply.status or "no answer")
        return reply

    step(f"clock {START_DAY}", "PUT", "/api/clock", {"today": START_DAY})
    loan = step("Iker borrows the family tent", "POST", "/api/loans", {"tool_id": TENT, "member_id": IKER}).data
    step("Noa reserves it", "POST", "/api/reservations", {"tool_id": TENT, "member_id": NOA})
    loan_id = loan.get("loan_id") if isinstance(loan, dict) else None
    if loan_id is None:
        broken += 1
        log.info("  ⚠️ no loan_id came back, so nothing can be returned")
    else:
        step("Iker returns it", "POST", f"/api/loans/{loan_id}/return")
    step(f"clock {AFTER_EXPIRY} (reservation expired)", "PUT", "/api/clock", {"today": AFTER_EXPIRY})
    for action in ("damage", "repair-start", "repair-done"):
        step(action, "POST", f"/api/tools/{TENT}/{action}")

    page = app.request("GET", "/")
    row = tool_row(page.text, TENT_NAME) if page.status == 200 else None
    tool = app.request("GET", f"/api/tools/{TENT}").data
    word = tool.get("status") if isinstance(tool, dict) else None
    waiting = app.request("GET", f"/api/tools/{TENT}/waitlist").data
    first = waiting[0].get("member_id") if isinstance(waiting, list) and waiting and isinstance(waiting[0], dict) else None
    # Last: a loan that succeeds changes everything read above.
    borrow = app.request("POST", "/api/loans", {"tool_id": TENT, "member_id": NOA}).status
    return Seen(
        page_row=row, page=row_status(row, TENT_NAME) if row else None,
        api_word=word if isinstance(word, str) else None,
        waitlist_first=first, borrow=borrow, broken_steps=broken,
    )


def _report(seen: Seen) -> None:
    shown = seen.page or (f"{NOT_CONFIRMED} (row: {seen.page_row})" if seen.page_row else f"{NOT_CONFIRMED} (no row)")
    answer = {201: "yes (201)", None: "no answer"}.get(seen.borrow, f"refused ({seen.borrow})")
    log.info("  page shows:        %s", shown)
    log.info("  API says:          %s", seen.api_word or NOT_CONFIRMED)
    log.info("  can Noa borrow it: %s", answer)
    if canonical(seen.api_word or "") != "available" and not seen.broken_steps:
        log.info("  ⚠️ after this scenario the tent should be available")
    mark = {AGREE: "✅", DISAGREE: "❌"}.get(seen.verdict, "⚠️")
    log.info("  %s page, API and loan request: %s", mark, seen.verdict)


def replay_both(shop: Workshop) -> int:
    shop = shop.for_step(str(BUG_STEP))
    lanes = [(name, require_lane(shop, name)) for name in LANES]
    result = 0
    for name, folder in lanes:
        log.info("\nLANE %s", name.upper())
        try:
            with LaneApp(folder, venv_python(shop.venv(name))) as app:
                seen = replay(app)
        except DidNotStart as exc:
            log.error("  ❌ the app did not start: %s", exc)
            result = EXIT_NOT_CONFIRMED
            continue
        _report(seen)
        if seen.verdict == NOT_CONFIRMED:
            result = EXIT_NOT_CONFIRMED
    return result
