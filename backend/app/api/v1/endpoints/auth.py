from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.schemas.auth import StaffProfileResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/me", response_model=StaffProfileResponse)
def get_me(current_user: StaffProfileResponse = Depends(get_current_user)) -> StaffProfileResponse:
    """Return the authenticated staff member's profile."""
    return current_user
