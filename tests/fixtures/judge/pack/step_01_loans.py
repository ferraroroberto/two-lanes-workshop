"""Fixture judge pack, step 1: borrow and return. A sample for the judge's own tests, not the real pack."""


def test_borrow(api):
    """Borrowing an available tool"""
    response = api.post("/api/loans", json={"tool_id": 6, "member_id": 1})
    assert response.status_code == 201, f"a loan answers {response.status_code} instead of 201"
    assert isinstance(response.json().get("loan_id"), int), "the answer has no loan_id"
    status = api.get("/api/tools/6").json().get("status")
    assert status == "on_loan", f"the tool reads {status} instead of on_loan"


def test_borrow_taken_tool(api):
    """Borrowing a tool already on loan"""
    api.post("/api/loans", json={"tool_id": 6, "member_id": 1})
    response = api.post("/api/loans", json={"tool_id": 6, "member_id": 2})
    assert response.status_code == 409, f"a second loan answers {response.status_code} instead of 409"


def test_return(api):
    """Returning a loan"""
    loan_id = api.post("/api/loans", json={"tool_id": 6, "member_id": 1}).json().get("loan_id")
    response = api.post(f"/api/loans/{loan_id}/return")
    assert response.status_code == 200, f"the return answers {response.status_code} instead of 200"
    status = api.get("/api/tools/6").json().get("status")
    assert status == "available", f"the tool reads {status} instead of available"
