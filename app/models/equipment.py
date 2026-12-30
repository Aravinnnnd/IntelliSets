from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDMixin


class Equipment(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "equipment"

    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    category: Mapped[str] = mapped_column(String(50), index=True)
    detection_class: Mapped[str] = mapped_column(String(120), index=True)
    confidence_threshold: Mapped[float] = mapped_column(
        Float,
        default=0.75,
    )
