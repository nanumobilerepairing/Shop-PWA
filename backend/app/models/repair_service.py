import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntPKType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class RepairService(Base):
    __tablename__ = "repair_services"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    repair_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("repair_jobs.id"), nullable=False)
    category_id: Mapped[int] = mapped_column(BigIntPKType, ForeignKey("service_categories.id"), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    repair = relationship("RepairJob", back_populates="services")
    category = relationship("ServiceCategory", lazy="joined")
