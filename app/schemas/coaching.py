from typing import Literal

from pydantic import BaseModel, Field


class CoachingContext(BaseModel):
    goal: Literal["strength", "endurance", "mobility", "weight_loss"] = "strength"
    fitness_level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    injuries_or_limitations: str | None = Field(default=None, max_length=1000)
    available_equipment: list[str] = Field(default_factory=list)
    heart_rate_bpm: int | None = Field(default=None, ge=30, le=230)
    hrv_ms: float | None = Field(default=None, ge=0, le=1000)
    posture_issues: list[str] = Field(default_factory=list)
    planned_intensity: Literal["light", "moderate", "hard"] = "moderate"
    duration_minutes: int = Field(default=45, ge=5, le=240)


class CoachedExercise(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    sets: int = Field(ge=1, le=20)
    reps: int | None = Field(default=None, ge=1, le=100)
    duration_seconds: int | None = Field(default=None, ge=10, le=3600)
    rest_seconds: int = Field(ge=20, le=300)
    rationale: str = Field(min_length=1, max_length=500)


class CoachingResponse(BaseModel):
    status: Literal["ok", "stop", "reduced"]
    summary: str = Field(min_length=1, max_length=1000)
    exercises: list[CoachedExercise] = Field(max_length=12)
    safety_flags: list[str] = Field(default_factory=list)
