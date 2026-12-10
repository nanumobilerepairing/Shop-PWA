from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.dependencies import require_authorized_staff
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.report import (
    BrandAnalyticsRow,
    CollectionReportResponse,
    RepairReportResponse,
    ServiceAnalyticsRow,
)
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports & Analytics"])


@router.get("/collections", response_model=CollectionReportResponse)
def get_collections_report(
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    granularity: str = Query(default="daily"),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> CollectionReportResponse:
    return ReportService(db).get_collections_report(start_date=start_date, end_date=end_date, granularity=granularity)


@router.get("/repairs", response_model=RepairReportResponse)
def get_repairs_report(
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> RepairReportResponse:
    return ReportService(db).get_repairs_report(start_date=start_date, end_date=end_date)


@router.get("/brands", response_model=List[BrandAnalyticsRow])
def get_brand_analytics(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> List[BrandAnalyticsRow]:
    return ReportService(db).get_brand_analytics()


@router.get("/services", response_model=List[ServiceAnalyticsRow])
def get_service_analytics(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> List[ServiceAnalyticsRow]:
    return ReportService(db).get_service_analytics()


@router.get("/export")
def export_report(
    export_format: str = Query(default="csv", alias="format"),
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    payment_status: Optional[str] = Query(default=None),
    brand_id: Optional[int] = Query(default=None),
    received_from: Optional[datetime] = Query(default=None),
    received_to: Optional[datetime] = Query(default=None),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> Response:
    content, media_type, filename = ReportService(db).export_repairs_report(
        export_format=export_format,
        search=search,
        status=status_filter,
        payment_status=payment_status,
        brand_id=brand_id,
        received_from=received_from,
        received_to=received_to,
    )
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
