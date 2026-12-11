"""Fixture judge pack, step 2: reservations and waitlist. A sample for the judge's own tests."""
import pytest


def _lend_and_queue(api):
    loan_id = api.post("/api/loans", json={"tool_id": 7, "member_id": 1}).json().get("loan_id")
    api.post("/api/reservations", json={"tool_id": 7, "member_id": 3})
    return loan_id


def test_reserve(api):
    """Reserving a tool on loan"""
    _lend_and_queue(api)
    waitlist = api.get("/api/tools/7/waitlist").json()
    assert waitlist == [{"member_id": 3}], f"the waitlist reads {waitlist}"


def test_return_to_waitlist(api):
    """The waitlist after a return"""
    loan_id = _lend_and_queue(api)
    api.post(f"/api/loans/{loan_id}/return")
    status = api.get("/api/tools/7").json().get("status")
    assert status == "reserved", f"the tool goes back to {status} instead of reserved"


@pytest.mark.open_rule
def test_only_first_in_line(api):
    """A reserved tool and someone else in the room"""
    loan_id = _lend_and_queue(api)
    api.post(f"/api/loans/{loan_id}/return")
    response = api.post("/api/loans", json={"tool_id": 7, "member_id": 4})
    assert response.status_code == 409, f"another member borrows it ({response.status_code} instead of 409)"
