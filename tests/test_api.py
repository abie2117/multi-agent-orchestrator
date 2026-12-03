from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/").json()["status"] == "ok"

def test_orchestration_requires_human_approval():
    response = client.post("/orchestrate", json={"request": "Review a delayed supplier delivery"})
    assert response.status_code == 200
    assert response.json()["execution_allowed"] is False
