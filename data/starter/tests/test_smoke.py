"""Smoke tests: the tool list, one tool and a missing one."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_tools() -> None:
    response = client.get("/api/tools")
    assert response.status_code == 200
    assert len(response.json()) == 12


def test_get_one_tool() -> None:
    response = client.get("/api/tools/1")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "cordless drill", "value_eur": 80, "status": "available"}


def test_missing_tool_is_404() -> None:
    assert client.get("/api/tools/999").status_code == 404


def test_every_response_carries_the_security_headers() -> None:
    for path in ("/", "/api/tools", "/api/tools/999"):
        headers = client.get(path).headers
        assert headers["x-frame-options"] == "DENY"
        assert headers["x-content-type-options"] == "nosniff"
        assert headers["referrer-policy"] == "no-referrer"
