from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_normal_adaptation() -> None:
    response = client.post(
        "/api/v1/physiology/adapt",
        json={
            "heart_rate_bpm": 120,
            "resting_heart_rate_bpm": 60,
            "hrv_ms": 45,
            "planned_intensity": "moderate",
            "duration_minutes": 45,
            "fitness_level": "intermediate",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "normal"
    assert body["recommended_intensity"] == "moderate"
    assert body["recommended_duration_minutes"] == 34


def test_low_recovery_reduces_workload() -> None:
    response = client.post(
        "/api/v1/physiology/adapt",
        json={
            "heart_rate_bpm": 130,
            "resting_heart_rate_bpm": 60,
            "hrv_ms": 20,
            "planned_intensity": "hard",
            "duration_minutes": 60,
            "fitness_level": "advanced",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "reduce"
    assert body["recommended_intensity"] == "light"
    assert body["intensity_multiplier"] == 0.60


def test_extreme_heart_rate_stops_workload() -> None:
    response = client.post(
        "/api/v1/physiology/adapt",
        json={
            "heart_rate_bpm": 185,
            "planned_intensity": "hard",
            "duration_minutes": 45,
            "fitness_level": "advanced",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "stop"
    assert body["recommended_intensity"] == "rest"
    assert body["intensity_multiplier"] == 0
