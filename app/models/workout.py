from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.exercise import Exercise
    from app.models.posture_measurement import PostureMeasurement
    from app.models.user import User


class Workout(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "workouts"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(String(20), default="planned")
    adaptation_reason: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    user: Mapped["User"] = relationship(back_populates="workouts")
    workout_exercises: Mapped[list["WorkoutExercise"]] = relationship(
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    posture_measurements: Mapped[list["PostureMeasurement"]] = relationship(
        back_populates="workout",
        cascade="all, delete-orphan",
    )


class WorkoutExercise(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "workout_exercises"

    workout_id: Mapped[UUID] = mapped_column(
        ForeignKey("workouts.id"),
        index=True,
    )
    exercise_id: Mapped[UUID] = mapped_column(
        ForeignKey("exercises.id"),
        index=True,
    )
    sets: Mapped[int] = mapped_column(Integer)
    reps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    rest_seconds: Mapped[int] = mapped_column(Integer, default=60)
    target_weight_kg: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
    order_index: Mapped[int] = mapped_column(Integer)

    workout: Mapped["Workout"] = relationship(back_populates="workout_exercises")
    exercise: Mapped["Exercise"] = relationship(back_populates="workout_exercises")
