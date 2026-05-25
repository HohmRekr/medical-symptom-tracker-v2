import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite:///test_summary_trends_report.db"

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


def test_summary_no_entries():
    response = client.get("/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_entries"] == 0
    assert data["average_severity"] is None
    assert data["highest_severity"] is None
    assert data["most_common_symptom"] is None
    assert data["latest_entry"] is None


def test_summary_with_entries():
    client.post("/symptoms", json={"symptom": "Pain", "severity": 7})
    client.post("/symptoms", json={"symptom": "Pain", "severity": 9})
    client.post("/symptoms", json={"symptom": "Fatigue", "severity": 4})
    response = client.get("/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_entries"] == 3
    assert data["average_severity"] == 6.7
    assert data["highest_severity"] == 9
    assert data["most_common_symptom"] == "Pain"
    assert data["latest_entry"] is not None


def test_trends_no_entries():
    response = client.get("/trends")
    assert response.status_code == 200
    data = response.json()
    assert data["period_days"] == 5
    assert data["dominant_symptom"] is None
    assert data["occurrence_count"] == 0
    assert data["average_severity"] is None
    assert "No trend available" in data["recommendation"]


def test_trends_with_entries():
    client.post("/symptoms", json={"symptom": "Pain", "severity": 7})
    client.post("/symptoms", json={"symptom": "Pain", "severity": 9})
    client.post("/symptoms", json={"symptom": "Fatigue", "severity": 4})
    response = client.get("/trends")
    assert response.status_code == 200
    data = response.json()
    assert data["period_days"] == 5
    assert data["dominant_symptom"] == "Pain"
    assert data["occurrence_count"] == 2
    assert data["average_severity"] == 8.0
    assert "pain" in data["recommendation"].lower()


def test_report_no_entries():
    response = client.get("/report")
    assert response.status_code == 200
    data = response.json()
    assert "generated_at" in data
    assert data["entries"] == []
    assert data["summary"]["total_entries"] == 0
    assert data["trend"]["occurrence_count"] == 0
    assert "disclaimer" in data
    assert len(data["disclaimer"]) > 0


def test_report_with_entries():
    client.post("/symptoms", json={"symptom": "Pain", "severity": 7})
    client.post("/symptoms", json={"symptom": "Pain", "severity": 9})
    client.post("/symptoms", json={"symptom": "Fatigue", "severity": 4})
    response = client.get("/report")
    assert response.status_code == 200
    data = response.json()
    assert "generated_at" in data
    assert len(data["entries"]) == 3
    assert data["summary"]["total_entries"] == 3
    assert data["summary"]["most_common_symptom"] == "Pain"
    assert data["trend"]["dominant_symptom"] == "Pain"
    assert data["trend"]["occurrence_count"] == 2
    assert "disclaimer" in data
    assert len(data["disclaimer"]) > 0