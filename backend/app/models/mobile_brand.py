from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntPKType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MobileBrand(Base):
    __tablename__ = "mobile_brands"

    id: Mapped[int] = mapped_column(BigIntPKType, primary_key=True, autoincrement=True)
    brand_name: Mapped[str] = mapped_column(String(100), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    models = relationship("MobileModel", back_populates="brand", lazy="select")
