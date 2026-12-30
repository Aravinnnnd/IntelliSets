from pydantic import Field

from app.schemas.common import APIModel, IdentifiedResponse


class EquipmentCreate(APIModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=50)
    detection_class: str = Field(min_length=1, max_length=120)
    confidence_threshold: float = Field(default=0.75, ge=0, le=1)


class EquipmentResponse(IdentifiedResponse, EquipmentCreate):
    pass
