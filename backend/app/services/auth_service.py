from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.integrations.supabase_auth import SupabaseAuthClient
from app.models.profile import Profile
from app.schemas.auth import StaffProfileResponse


class AuthService:
    """Authenticates staff bearer tokens against Supabase Auth and active profiles."""

    def __init__(self, db: Session, auth_client: Optional[SupabaseAuthClient] = None) -> None:
        self.db = db
        self.auth_client = auth_client or SupabaseAuthClient()

    def authenticate_token(self, token: str) -> StaffProfileResponse:
        claims = self.auth_client.verify_access_token(token)
        try:
            user_id = UUID(str(claims["sub"]))
        except (KeyError, ValueError) as exc:
            raise AuthenticationError("Invalid user identifier in token") from exc

        profile = self.db.execute(select(Profile).where(Profile.id == user_id)).scalar_one_or_none()
        if profile is None:
            raise AuthenticationError("Staff profile is not registered")
        if not profile.is_active:
            raise PermissionDeniedError("Staff account is inactive")

        return StaffProfileResponse(
            id=profile.id,
            email=claims.get("email"),
            full_name=profile.full_name,
            role=profile.role,
            is_active=profile.is_active,
            created_at=profile.created_at,
        )
