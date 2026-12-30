from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app


client = TestClient(app)


def test_rejects_non_image_upload() -> None:
    response = client.post(
        "/api/v1/equipment/detect",
        files={"image": ("test.txt", b"not an image", "text/plain")},
    )

    assert response.status_code == 415


def test_accepts_valid_image_but_returns_no_model_prediction() -> None:
    buffer = BytesIO()
    Image.new("RGB", (320, 240), "white").save(buffer, format="PNG")

    response = client.post(
        "/api/v1/equipment/detect",
        files={"image": ("gym.png", buffer.getvalue(), "image/png")},
    )

    assert response.status_code == 200
    assert response.json()["detected"] == []
    assert "No supported equipment" in response.json()["message"]
