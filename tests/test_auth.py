import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.db.session import get_db
from app.db.base import Base

# Use SQLite for tests (no MySQL needed in unit tests)
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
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


def test_register_user():
    response = client.post("/api/v1/auth/register", json={
        "full_name": "Priya Test",
        "email": "priya@test.com",
        "password": "StrongPass123!",
        "role": "patient",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "priya@test.com"
    assert data["role"] == "patient"
    assert "hashed_password" not in data


def test_register_duplicate_email():
    payload = {"full_name": "A", "email": "dup@test.com", "password": "pass123", "role": "patient"}
    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400


def test_login_success():
    client.post("/api/v1/auth/register", json={
        "full_name": "Priya", "email": "login@test.com", "password": "pass123", "role": "patient"
    })
    response = client.post("/api/v1/auth/login", data={
        "username": "login@test.com", "password": "pass123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password():
    client.post("/api/v1/auth/register", json={
        "full_name": "Priya", "email": "fail@test.com", "password": "rightpass", "role": "patient"
    })
    response = client.post("/api/v1/auth/login", data={
        "username": "fail@test.com", "password": "wrongpass"
    })
    assert response.status_code == 401


def test_get_me():
    client.post("/api/v1/auth/register", json={
        "full_name": "Priya", "email": "me@test.com", "password": "pass123", "role": "patient"
    })
    token_resp = client.post("/api/v1/auth/login", data={"username": "me@test.com", "password": "pass123"})
    token = token_resp.json()["access_token"]

    response = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "me@test.com"
