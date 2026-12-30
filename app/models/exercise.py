from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.workout import WorkoutExercise


class Exercise(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "exercises"

    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    category: Mapped[str] = mapped_column(String(50), index=True)
    primary_muscle: Mapped[str] = mapped_column(String(80))
    instructions: Mapped[str | None] = mapped_column(String(4000), nullable=True)

    workout_exercises: Mapped[list["WorkoutExercise"]] = relationship(
        back_populates="exercise",
    )
