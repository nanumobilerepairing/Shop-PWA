from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CollectionReportRow(BaseModel):
    period: str
    receipts: Decimal
    refunds: Decimal
    net_collections: Decimal
    transaction_count: int


class CollectionReportResponse(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_receipts: Decimal
    total_refunds: Decimal
    net_collections: Decimal
    total_outstanding_balance: Decimal
    method_breakdown: Dict[str, Decimal]
    breakdown: List[CollectionReportRow]


class RepairReportResponse(BaseModel):
    total_received: int
    active_count: int
    completed_count: int
    delivered_count: int
    cancelled_count: int
    average_completion_hours: Optional[float] = None
    status_counts: Dict[str, int]


class BrandAnalyticsRow(BaseModel):
    brand_id: int
    brand_name: str
    repair_count: int
    top_models: List[Dict[str, Any]] = []


class ServiceAnalyticsRow(BaseModel):
    category_id: int
    service_name: str
    request_count: int
    total_billed: Decimal


class DashboardSummaryResponse(BaseModel):
    today_new_repairs: int
    total_active_repairs: int
    pending_repairs: int
    in_progress_repairs: int
    completed_repairs: int
    ready_for_delivery: int
    today_collections: Decimal
    total_outstanding_balance: Decimal


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_id: Optional[UUID] = None
    entity_type: str
    entity_id: str
    action: str
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    created_at: datetime


class RecycleBinItemResponse(BaseModel):
    entity_type: str
    entity_id: UUID
    display_label: str
    deleted_at: datetime
    expires_at: datetime


class RecycleBinRestoreRequest(BaseModel):
    entity_type: str
    entity_id: UUID
