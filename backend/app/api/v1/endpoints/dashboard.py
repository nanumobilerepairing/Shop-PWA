from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.report import DashboardSummaryResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> DashboardSummaryResponse:
    return DashboardService(db).get_summary()


@router.get("/activity")
def get_dashboard_activity(
    limit: int = Query(default=8, ge=1, le=50),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
):
    return DashboardService(db).get_recent_activity(limit=limit)


@router.get("/charts")
def get_dashboard_charts(
    days: int = Query(default=14, ge=7, le=90),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
):
    return DashboardService(db).get_charts(days=days)
