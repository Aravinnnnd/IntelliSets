from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import APIModel, IdentifiedResponse


class WorkoutExerciseCreate(APIModel):
    exercise_id: UUID
    sets: int = Field(ge=1, le=100)
    reps: int | None = Field(default=None, ge=1, le=1000)
    duration_seconds: int | None = Field(default=None, ge=1, le=86400)
    rest_seconds: int = Field(default=60, ge=0, le=3600)
    target_weight_kg: float | None = Field(default=None, ge=0, le=1000)
    order_index: int = Field(ge=0)


class WorkoutCreate(APIModel):
    started_at: datetime
    status: str = Field(
        default="planned",
        pattern="^(planned|active|completed|cancelled)$",
    )
    adaptation_reason: str | None = Field(default=None, max_length=2000)
    exercises: list[WorkoutExerciseCreate] = Field(default_factory=list)


class WorkoutExerciseResponse(IdentifiedResponse, WorkoutExerciseCreate):
    workout_id: UUID


class WorkoutResponse(IdentifiedResponse, WorkoutCreate):
    user_id: UUID
