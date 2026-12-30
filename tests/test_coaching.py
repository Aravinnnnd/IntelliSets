from fastapi.testclient import TestClient

from app.main import app
from app.services.coaching import CoachingOrchestrator
from app.schemas.coaching import CoachingContext


client = TestClient(app)


def test_coaching_uses_available_equipment() -> None:
    response = client.post(
        "/api/v1/coaching/generate",
        json={
            "goal": "strength",
            "fitness_level": "beginner",
            "available_equipment": ["dumbbell", "bench"],
            "heart_rate_bpm": 120,
            "planned_intensity": "moderate",
            "duration_minutes": 45,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert len(body["exercises"]) >= 1
    assert all(exercise["sets"] <= 3 for exercise in body["exercises"])


def test_coaching_reduces_low_recovery_plan() -> None:
    response = CoachingOrchestrator().generate(
        CoachingContext(
            fitness_level="advanced",
            available_equipment=["bodyweight"],
            heart_rate_bpm=155,
            hrv_ms=20,
            planned_intensity="hard",
        )
    )

    assert response.status == "reduced"
    assert len(response.exercises) == 1
    assert response.exercises[0].rest_seconds == 150


def test_coaching_stops_at_extreme_heart_rate() -> None:
    response = CoachingOrchestrator().generate(
        CoachingContext(
            available_equipment=["treadmill"],
            heart_rate_bpm=185,
            planned_intensity="hard",
        )
    )

    assert response.status == "stop"
    assert response.exercises == []
