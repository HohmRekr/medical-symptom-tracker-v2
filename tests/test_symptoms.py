import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite:///test_symptom_tracker.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_post_symptom_valid():
    response = client.post("/symptoms", json={"symptom": "Pain", "severity": 7})
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Symptom logged successfully."
    assert data["entry"]["symptom"] == "Pain"
    assert data["entry"]["severity"] == 7
    assert "id" in data["entry"]
    assert "logged_at" in data["entry"]


def test_get_symptoms_returns_entries():
    client.post("/symptoms", json={"symptom": "Fatigue", "severity": 5})
    response = client.get("/symptoms")
    assert response.status_code == 200
    data = response.json()
    assert len(data["entries"]) == 1
    assert data["entries"][0]["symptom"] == "Fatigue"


def test_get_symptom_by_id():
    post_response = client.post("/symptoms", json={"symptom": "Nausea", "severity": 4})
    symptom_id = post_response.json()["entry"]["id"]
    response = client.get(f"/symptoms/{symptom_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == symptom_id
    assert data["symptom"] == "Nausea"
    assert data["severity"] == 4


def test_delete_symptom():
    post_response = client.post("/symptoms", json={"symptom": "Sleep", "severity": 3})
    symptom_id = post_response.json()["entry"]["id"]
    delete_response = client.delete(f"/symptoms/{symptom_id}")
    assert delete_response.status_code == 200
    data = delete_response.json()
    assert data["message"] == "Symptom entry deleted successfully."
    assert data["deleted_id"] == symptom_id


def test_get_symptom_after_deletion_returns_404():
    post_response = client.post("/symptoms", json={"symptom": "Swelling", "severity": 6})
    symptom_id = post_response.json()["entry"]["id"]
    client.delete(f"/symptoms/{symptom_id}")
    response = client.get(f"/symptoms/{symptom_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Symptom entry not found."


def test_post_invalid_symptom_returns_422():
    response = client.post("/symptoms", json={"symptom": "Headache", "severity": 7})
    assert response.status_code == 422


def test_post_invalid_severity_returns_422():
    response = client.post("/symptoms", json={"symptom": "Pain", "severity": 0})
    assert response.status_code == 422