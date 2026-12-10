import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntPKType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Device(Base):
    __tablename__ = "devices"
    __table_args__ = (
        Index("idx_devices_customer_id", "customer_id"),
        Index("idx_devices_model_id", "model_id"),
        Index("idx_devices_imei_1", "imei_1"),
        Index("idx_devices_imei_2", "imei_2"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    customer_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("customers.id"), nullable=False)
    model_id: Mapped[int] = mapped_column(BigIntPKType, ForeignKey("mobile_models.id"), nullable=False)
    imei_1: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    imei_2: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    colour: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    customer = relationship("Customer", back_populates="devices", lazy="joined")
    model = relationship("MobileModel", lazy="joined")
    repair_jobs = relationship("RepairJob", back_populates="device", lazy="select")
