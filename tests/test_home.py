from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Medical Symptom Tracker V2 API"
    assert data["docs_url"] == "/docs"
    assert "Pain" in data["valid_symptoms"]
    assert data["severity_scale"] == "1-10"
    assert "log_symptom" in data["available_routes"]
    assert "disclaimer" in data


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}