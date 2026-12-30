from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import APIModel, IdentifiedResponse


class PhysiologicalSampleCreate(APIModel):
    measured_at: datetime
    source: str = Field(default="manual", max_length=50)
    heart_rate_bpm: int | None = Field(default=None, ge=30, le=230)
    hrv_ms: float | None = Field(default=None, ge=0, le=1000)
    resting_heart_rate_bpm: int | None = Field(default=None, ge=30, le=230)
    oxygen_saturation_percent: float | None = Field(default=None, ge=50, le=100)


class PhysiologicalSampleResponse(IdentifiedResponse, PhysiologicalSampleCreate):
    user_id: UUID
