"""Fixture hidden suite, request 2: the old loan period, which step 4 replaces."""


def test_loan_is_seven_days(api):
    """A loan runs 7 days"""
    got = api.get("/api/loan-period").json().get("loan")
    assert got == 7, f"a loan runs {got} days instead of 7"
