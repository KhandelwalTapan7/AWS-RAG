from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert "status" in resp.json()


def test_ask_empty_query_returns_400():
    resp = client.post("/ask", json={"query": "   "})
    assert resp.status_code == 400


def test_ask_without_ingest_returns_400():
    resp = client.post("/ask", json={"query": "test question"})
    assert resp.status_code in (400, 422)
