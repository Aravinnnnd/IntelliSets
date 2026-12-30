from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.user import User


class PhysiologicalSample(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "physiological_samples"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True,
    )
    source: Mapped[str] = mapped_column(String(50), default="manual")
    heart_rate_bpm: Mapped[int | None] = mapped_column(nullable=True)
    hrv_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    resting_heart_rate_bpm: Mapped[int | None] = mapped_column(nullable=True)
    oxygen_saturation_percent: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    user: Mapped["User"] = relationship(back_populates="physiological_samples")
