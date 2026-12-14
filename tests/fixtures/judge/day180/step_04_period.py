"""Fixture judge pack, Day 180 step 4: the loan period becomes 14 days. A sample, not the real pack."""


def _period(api):
    return api.get("/api/loan-period").json()


def test_loan(api):
    """A loan runs 14 days"""
    got = _period(api).get("loan")
    assert got == 14, f"a loan runs {got} days instead of 14"


def test_renewal(api):
    """A renewal adds 14 days"""
    got = _period(api).get("renewal")
    assert got == 14, f"a renewal adds {got} days instead of 14"


def test_overdue(api):
    """A loan is overdue after 14 days"""
    got = _period(api).get("overdue")
    assert got == 14, f"a loan is overdue after {got} days instead of 14"


def test_reminder(api):
    """The reminder looks 14 days ahead"""
    got = _period(api).get("reminder")
    assert got == 14, f"the reminder looks {got} days ahead instead of 14"
