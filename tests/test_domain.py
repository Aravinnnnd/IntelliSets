from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.db.base import Base
from app.models import Exercise, User, Workout
from app.schemas.physiology import PhysiologicalSampleCreate
from app.schemas.posture import PostureMeasurementCreate
from app.schemas.user import UserCreate
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate


def test_orm_metadata_contains_core_entities() -> None:
    table_names = set(Base.metadata.tables)

    assert {
        "users",
        "exercises",
        "equipment",
        "physiological_samples",
        "workouts",
        "workout_exercises",
        "posture_measurements",
    }.issubset(table_names)


def test_user_rejects_invalid_fitness_level() -> None:
    with pytest.raises(ValidationError):
        UserCreate(
            email="athlete@example.com",
            name="Athlete",
            fitness_level="expert",
        )


def test_physiological_sample_rejects_impossible_heart_rate() -> None:
    with pytest.raises(ValidationError):
        PhysiologicalSampleCreate(
            measured_at="2026-12-30T12:00:00Z",
            heart_rate_bpm=300,
        )


def test_posture_measurement_accepts_valid_result() -> None:
    measurement = PostureMeasurementCreate(
        captured_at="2026-12-30T12:00:00Z",
        exercise_name="Squat",
        camera_angle="side",
        is_correct=True,
        confidence=0.92,
        issues="",
    )

    assert measurement.exercise_name == "Squat"
    assert measurement.confidence == 0.92


def test_workout_accepts_exercise_plan() -> None:
    exercise_id = uuid4()
    workout = WorkoutCreate(
        started_at="2026-12-30T12:00:00Z",
        exercises=[
            WorkoutExerciseCreate(
                exercise_id=exercise_id,
                sets=3,
                reps=12,
                rest_seconds=60,
                order_index=0,
            )
        ],
    )

    assert len(workout.exercises) == 1
    assert workout.exercises[0].exercise_id == exercise_id
