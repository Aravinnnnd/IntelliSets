from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import APIModel, IdentifiedResponse


class PostureMeasurementCreate(APIModel):
    captured_at: datetime
    exercise_name: str = Field(min_length=1, max_length=120)
    camera_angle: str = Field(pattern="^(front|side|back|three-quarter)$")
    is_correct: bool
    confidence: float = Field(ge=0, le=1)
    issues: str = Field(default="", max_length=2000)


class PostureMeasurementResponse(IdentifiedResponse, PostureMeasurementCreate):
    workout_id: UUID
