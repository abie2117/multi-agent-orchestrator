from fastapi.testclient import TestClient

import app.api.routes as routes
from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/").json()["status"] == "ok"


def test_orchestration_api_returns_human_approval_gate(monkeypatch):
    monkeypatch.setattr(
        routes,
        "execute",
        lambda request: {
            "request": request,
            "plan": {"objective": "test", "tasks": []},
            "results": [],
            "review": {"approved": True, "rationale": "Reviewed", "requires_human_approval": True},
            "trace": [],
            "execution_allowed": False,
        },
    )
    response = client.post(
        "/orchestrate", json={"request": "Review a delayed supplier delivery"}
    )

    assert response.status_code == 200
    assert response.json()["execution_allowed"] is False
    assert response.json()["review"]["requires_human_approval"] is True


def test_orchestration_rejects_short_requests():
    response = client.post("/orchestrate", json={"request": "bad"})
    assert response.status_code == 422
