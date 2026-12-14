"""Fixture hidden suite, request 1: the members. A sample for the judge's own tests."""


def test_list_members(api):
    """The member list"""
    members = api.get("/api/members").json()
    assert len(members) == 2, f"the list holds {len(members)} members instead of 2"


def test_tool_by_id(api):
    """One tool by its id"""
    response = api.get("/api/tools/2")
    assert response.status_code == 200, f"a tool answers {response.status_code} instead of 200"
