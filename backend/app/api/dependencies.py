from typing import Optional

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError
from app.core.permissions import (
    ALL_STAFF_ROLES,
    AUTHORIZED_STAFF_ROLES,
    OWNER_ONLY_ROLES,
    ensure_role,
)
from app.core.security import rate_limiter
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.services.auth_service import AuthService


def get_current_user(
    request: Request,
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> StaffProfileResponse:
    """Validate Bearer token and return active authenticated staff profile."""
    settings = get_settings()
    client_host = request.client.host if request.client else "unknown"
    rate_limiter.check(f"api:{client_host}", limit=settings.RATE_LIMIT_REQUESTS_PER_MINUTE)

    if not authorization or not authorization.startswith("Bearer "):
        raise AuthenticationError("Authentication required")

    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise AuthenticationError("Authentication required")

    user = AuthService(db).authenticate_token(token)
    ensure_role(user.role, ALL_STAFF_ROLES)
    return user


def require_authorized_staff(current_user: StaffProfileResponse = Depends(get_current_user)) -> StaffProfileResponse:
    """Allow owner or authorized shop employee (blocks technician-only accounts from financial/admin routes)."""
    ensure_role(current_user.role, AUTHORIZED_STAFF_ROLES)
    return current_user


def require_owner(current_user: StaffProfileResponse = Depends(get_current_user)) -> StaffProfileResponse:
    """Restrict operation strictly to shop owner credentials."""
    ensure_role(current_user.role, OWNER_ONLY_ROLES)
    return current_user
