import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy import DateTime, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, JSONBType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ShopSettings(Base):
    __tablename__ = "shop_settings"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    shop_name: Mapped[str] = mapped_column(String(150), nullable=False, default="Nanu Mobile Repairing")
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timezone: Mapped[str] = mapped_column(String(60), nullable=False, default="Asia/Kolkata")
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="INR")
    opening_hours: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONBType, nullable=True)
    settings: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONBType, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
