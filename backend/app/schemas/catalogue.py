from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BrandCreate(BaseModel):
    brand_name: str = Field(..., min_length=1, max_length=100)
    is_active: bool = True


class BrandUpdate(BaseModel):
    brand_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    is_active: Optional[bool] = None


class BrandResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    brand_name: str
    normalized_name: str
    is_active: bool
    created_at: datetime


class ModelAliasResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    manufacturer_code: Optional[str] = None
    device_code: Optional[str] = None
    region: Optional[str] = None


class ModelCreate(BaseModel):
    brand_id: int = Field(..., gt=0)
    model_name: str = Field(..., min_length=1, max_length=200)
    release_year: Optional[int] = Field(default=None, ge=1995, le=2100)
    manufacturer_code: Optional[str] = Field(default=None, max_length=150)
    device_code: Optional[str] = Field(default=None, max_length=150)
    region: Optional[str] = Field(default=None, max_length=100)
    is_custom: bool = True


class ModelUpdate(BaseModel):
    model_name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    release_year: Optional[int] = Field(default=None, ge=1995, le=2100)
    is_active: Optional[bool] = None


class ModelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    brand_id: int
    brand_name: str
    model_name: str
    is_custom: bool
    is_active: bool = True
    release_year: Optional[int] = None
    source_name: Optional[str] = None
    aliases: List[ModelAliasResponse] = []


class CatalogueImportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_name: str
    inserted_count: int
    updated_count: int
    skipped_count: int
    status: str
    created_at: datetime
