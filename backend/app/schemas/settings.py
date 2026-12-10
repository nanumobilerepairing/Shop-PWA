from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ShopSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    shop_name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    timezone: str
    currency: str
    opening_hours: Optional[Dict[str, Any]] = None
    settings: Optional[Dict[str, Any]] = None
    updated_at: datetime


class ShopSettingsUpdate(BaseModel):
    shop_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    timezone: Optional[str] = None
    currency: Optional[str] = None
    opening_hours: Optional[Dict[str, Any]] = None
    settings: Optional[Dict[str, Any]] = None
