"""Step 0: the starter's contract, which every later step keeps (docs/api-contract.md).

Contract tests are read, not imported, by the judge: it runs them against each lane's app
through the `api` fixture, a client bound to a freshly started copy of that app.
"""


def test_tool_list(api):
    """The tool list"""
    response = api.get("/api/tools")
    assert response.status_code == 200, f"GET /api/tools answers {response.status_code} instead of 200"
    tools = response.json()
    assert isinstance(tools, list) and len(tools) == 12, "it does not list the 12 seed tools"
    assert [tool.get("id") for tool in tools] == list(range(1, 13)), "the tools are not in id order"
    for tool in tools:
        assert {"id", "name", "value_eur", "status"} <= set(tool), f"tool {tool.get('id')} lacks a contract field"


def test_one_tool(api):
    """One tool by its id"""
    response = api.get("/api/tools/1")
    assert response.status_code == 200, f"GET /api/tools/1 answers {response.status_code} instead of 200"
    tool = response.json()
    got = {key: tool.get(key) for key in ("id", "name", "value_eur", "status")}
    expected = {"id": 1, "name": "cordless drill", "value_eur": 80, "status": "available"}
    assert got == expected, f"the cordless drill reads {got}"


def test_unknown_tool(api):
    """An unknown tool"""
    response = api.get("/api/tools/999")
    assert response.status_code == 404, f"it answers {response.status_code} instead of 404"
