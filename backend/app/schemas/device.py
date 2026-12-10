from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils.imei_validator import validate_imei_format


class DeviceCreate(BaseModel):
    customer_id: UUID
    model_id: int = Field(..., gt=0)
    imei_1: Optional[str] = Field(default=None, max_length=30)
    imei_2: Optional[str] = Field(default=None, max_length=30)
    colour: Optional[str] = Field(default=None, max_length=60)

    @field_validator("imei_1", "imei_2")
    @classmethod
    def validate_imei(cls, v: Optional[str]) -> Optional[str]:
        return validate_imei_format(v)


class DeviceUpdate(BaseModel):
    model_id: Optional[int] = Field(default=None, gt=0)
    imei_1: Optional[str] = Field(default=None, max_length=30)
    imei_2: Optional[str] = Field(default=None, max_length=30)
    colour: Optional[str] = Field(default=None, max_length=60)

    @field_validator("imei_1", "imei_2")
    @classmethod
    def validate_imei(cls, v: Optional[str]) -> Optional[str]:
        return validate_imei_format(v)


class DeviceLookupRequest(BaseModel):
    imei: str = Field(..., min_length=6, max_length=30)


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    customer_id: UUID
    model_id: int
    brand_id: Optional[int] = None
    brand_name: Optional[str] = None
    model_name: Optional[str] = None
    imei_1: Optional[str] = None
    imei_2: Optional[str] = None
    masked_imei_1: Optional[str] = None
    masked_imei_2: Optional[str] = None
    colour: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class DeviceLookupResponse(BaseModel):
    found: bool
    devices: List[DeviceResponse] = []
    has_active_repair: bool = False
    active_repair_references: List[str] = []
    warning: Optional[str] = None
