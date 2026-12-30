from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.physiological_sample import PhysiologicalSample
    from app.models.workout import Workout


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    fitness_level: Mapped[str] = mapped_column(String(20), default="beginner")
    injuries_or_limitations: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    physiological_samples: Mapped[list["PhysiologicalSample"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    workouts: Mapped[list["Workout"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
