import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.db.session import get_db
from app.db.base import Base

SQLALCHEMY_TEST_URL = "sqlite:///./test_health.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def get_auth_token(email="patient@test.com", password="pass123"):
    client.post("/api/v1/auth/register", json={
        "full_name": "Test Patient", "email": email, "password": password, "role": "patient"
    })
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    return r.json()["access_token"]


def test_create_health_record():
    token = get_auth_token()
    response = client.post(
        "/api/v1/health-records/",
        json={
            "record_type": "blood_test",
            "title": "Annual Blood Work",
            "blood_pressure": "120/80",
            "heart_rate": 72,
            "glucose_level": 95.5,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Annual Blood Work"
    assert data["record_type"] == "blood_test"


def test_list_health_records():
    token = get_auth_token("list@test.com")
    headers = {"Authorization": f"Bearer {token}"}
    for i in range(3):
        client.post("/api/v1/health-records/", json={
            "record_type": "general", "title": f"Record {i}"
        }, headers=headers)
    response = client.get("/api/v1/health-records/", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_update_health_record():
    token = get_auth_token("update@test.com")
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/v1/health-records/", json={
        "record_type": "general", "title": "Old Title"
    }, headers=headers)
    record_id = r.json()["id"]

    response = client.put(f"/api/v1/health-records/{record_id}",
        json={"title": "Updated Title"}, headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"


def test_delete_health_record():
    token = get_auth_token("delete@test.com")
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/v1/health-records/", json={
        "record_type": "general", "title": "To Delete"
    }, headers=headers)
    record_id = r.json()["id"]

    response = client.delete(f"/api/v1/health-records/{record_id}", headers=headers)
    assert response.status_code == 204

    get_resp = client.get(f"/api/v1/health-records/{record_id}", headers=headers)
    assert get_resp.status_code == 404
