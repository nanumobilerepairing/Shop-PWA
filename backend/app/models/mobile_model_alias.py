from typing import Optional

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntPKType


class MobileModelAlias(Base):
    __tablename__ = "mobile_model_aliases"
    __table_args__ = (
        Index("idx_model_aliases_model_id", "model_id"),
        Index("idx_model_aliases_manufacturer_code", "manufacturer_code"),
    )

    id: Mapped[int] = mapped_column(BigIntPKType, primary_key=True, autoincrement=True)
    model_id: Mapped[int] = mapped_column(BigIntPKType, ForeignKey("mobile_models.id"), nullable=False)
    manufacturer_code: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    device_code: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    model = relationship("MobileModel", back_populates="aliases")
