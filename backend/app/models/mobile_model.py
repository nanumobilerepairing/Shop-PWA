from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntPKType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MobileModel(Base):
    __tablename__ = "mobile_models"
    __table_args__ = (
        UniqueConstraint("brand_id", "normalized_name", name="uq_mobile_models_brand_norm"),
        Index("idx_models_brand", "brand_id"),
        Index("idx_models_name", "normalized_name"),
    )

    id: Mapped[int] = mapped_column(BigIntPKType, primary_key=True, autoincrement=True)
    brand_id: Mapped[int] = mapped_column(BigIntPKType, ForeignKey("mobile_brands.id"), nullable=False)
    model_name: Mapped[str] = mapped_column(String(200), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(200), nullable=False)
    release_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    source_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    brand = relationship("MobileBrand", back_populates="models", lazy="joined")
    aliases = relationship("MobileModelAlias", back_populates="model", cascade="all, delete-orphan", lazy="selectin")
