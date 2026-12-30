from datetime import date

from pydantic import EmailStr, Field

from app.schemas.common import APIModel, IdentifiedResponse


class UserCreate(APIModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=120)
    date_of_birth: date | None = None
    fitness_level: str = Field(default="beginner", pattern="^(beginner|intermediate|advanced)$")
    injuries_or_limitations: str | None = Field(default=None, max_length=1000)


class UserResponse(IdentifiedResponse, UserCreate):
    pass
