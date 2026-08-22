import sys
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from app import app


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    return app.test_client()


def image_file(name="part.jpg", color=(30, 120, 200), content_type="image/jpeg"):
    image = Image.new("RGB", (420, 300), color)
    payload = BytesIO()
    image.save(payload, format="JPEG")
    payload.seek(0)
    return {"image": (payload, name, content_type)}


def test_health_reports_fallback(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "ok"
    assert body["supported_parts"] == 49


def test_detect_success_and_button_payload_shape(client):
    response = client.post("/api/detect", data=image_file(), content_type="multipart/form-data")
    assert response.status_code == 200
    body = response.get_json()
    assert body["success"] is True and len(body["detections"]) >= 1
    assert all(item["guidance"] for item in body["detections"])


def test_missing_invalid_and_mismatched_uploads(client):
    assert client.post("/api/detect").status_code == 400
    malformed = {"image": (BytesIO(b"broken"), "broken.jpg", "image/jpeg")}
    assert client.post("/api/detect", data=malformed).status_code == 400
    mismatch = {"image": (BytesIO(b"broken"), "broken.png", "image/png")}
    assert client.post("/api/detect", data=mismatch).status_code == 400


def test_text_endpoint_validates_input(client):
    assert client.post("/api/text", json={"query": ""}).status_code == 400
    assert client.post("/api/text", json={"query": "brake rotor noise"}).status_code == 200
    assert client.post("/api/text", json={"query": "kitchen sink"}).status_code == 422


def test_frontend_assets_are_served(client):
    index = client.get("/")
    assert index.status_code == 200 and b"Torque Bay" in index.data
    assert client.get("/assets/app.css").status_code == 200
    assert client.get("/assets/app.js").status_code == 200
