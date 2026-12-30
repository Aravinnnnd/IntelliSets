from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.workout import Workout


class PostureMeasurement(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "posture_measurements"

    workout_id: Mapped[UUID] = mapped_column(ForeignKey("workouts.id"), index=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    exercise_name: Mapped[str] = mapped_column(String(120), index=True)
    camera_angle: Mapped[str] = mapped_column(String(20))
    is_correct: Mapped[bool]
    confidence: Mapped[float] = mapped_column(Float)
    issues: Mapped[str] = mapped_column(String(2000), default="")

    workout: Mapped["Workout"] = relationship(back_populates="posture_measurements")
