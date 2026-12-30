from pydantic import Field

from app.schemas.common import APIModel, IdentifiedResponse


class ExerciseCreate(APIModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=50)
    primary_muscle: str = Field(min_length=1, max_length=80)
    instructions: str | None = Field(default=None, max_length=4000)


class ExerciseResponse(IdentifiedResponse, ExerciseCreate):
    pass
