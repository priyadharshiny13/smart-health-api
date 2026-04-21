import io
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.db.session import get_db
from app.db.base import Base

SQLALCHEMY_TEST_URL = "sqlite:///./test_predict.db"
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


def make_test_image() -> bytes:
    """Create a minimal valid JPEG image for testing."""
    img = Image.new("RGB", (224, 224), color=(200, 150, 130))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def get_token():
    client.post("/api/v1/auth/register", json={
        "full_name": "Predict User", "email": "predict@test.com",
        "password": "pass123", "role": "patient"
    })
    r = client.post("/api/v1/auth/login", data={"username": "predict@test.com", "password": "pass123"})
    return r.json()["access_token"]


def test_predict_oral_cancer():
    token = get_token()
    image_bytes = make_test_image()

    response = client.post(
        "/api/v1/predict/oral-cancer",
        files={"file": ("test.jpg", image_bytes, "image/jpeg")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["prediction_label"] in ["Cancer", "Non-Cancer"]
    assert 0.0 <= data["confidence_score"] <= 1.0
    assert "risk_message" in data


def test_predict_history():
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}
    image_bytes = make_test_image()

    client.post("/api/v1/predict/oral-cancer",
        files={"file": ("a.jpg", image_bytes, "image/jpeg")}, headers=headers)
    client.post("/api/v1/predict/oral-cancer",
        files={"file": ("b.jpg", image_bytes, "image/jpeg")}, headers=headers)

    response = client.get("/api/v1/predict/history", headers=headers)
    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_predict_invalid_file_type():
    token = get_token()
    response = client.post(
        "/api/v1/predict/oral-cancer",
        files={"file": ("doc.pdf", b"%PDF-fake", "application/pdf")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 415
