import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, Numeric, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class RepairJob(Base):
    __tablename__ = "repair_jobs"
    __table_args__ = (
        Index("idx_repair_jobs_reference", "repair_reference"),
        Index("idx_repair_jobs_customer_id", "customer_id"),
        Index("idx_repair_jobs_device_id", "device_id"),
        Index("idx_repair_jobs_status", "status"),
        Index("idx_repair_jobs_received_at", "received_at"),
        Index("idx_repair_jobs_deleted_at", "deleted_at"),
        CheckConstraint("status IN ('in_progress', 'completed')", name="ck_repair_jobs_status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    repair_reference: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    customer_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("customers.id"), nullable=False)
    device_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("devices.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="in_progress")
    estimated_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    agreed_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("profiles.id"), nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    customer = relationship("Customer", back_populates="repair_jobs", lazy="joined")
    device = relationship("Device", back_populates="repair_jobs", lazy="joined")
    services = relationship("RepairService", back_populates="repair", cascade="all, delete-orphan", lazy="selectin")
    payments = relationship("Payment", back_populates="repair", lazy="selectin")
    status_history = relationship(
        "RepairStatusHistory",
        back_populates="repair",
        order_by="RepairStatusHistory.changed_at.asc()",
        lazy="select",
    )
