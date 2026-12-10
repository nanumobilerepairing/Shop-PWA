from typing import Any, Dict, Optional

import httpx

from app.core.config import Settings, get_settings
from app.core.exceptions import AuthenticationError
from app.core.security import decode_supabase_jwt


class SupabaseAuthClient:
    """Wrapper for Supabase Auth JWT verification and user lookup."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()

    def verify_access_token(self, token: str) -> Dict[str, Any]:
        """
        Verify a Supabase access token locally via JWT secret/JWKS, or fallback to Supabase Auth /user
        when local JWT verification keys are not configured.
        """
        if self.settings.SUPABASE_JWT_SECRET or self.settings.SUPABASE_URL:
            try:
                return decode_supabase_jwt(token, self.settings)
            except AuthenticationError:
                if not (self.settings.SUPABASE_URL and self.settings.SUPABASE_ANON_KEY):
                    raise

        if self.settings.SUPABASE_URL and self.settings.SUPABASE_ANON_KEY:
            url = f"{self.settings.SUPABASE_URL.rstrip('/')}/auth/v1/user"
            headers = {
                "Authorization": f"Bearer {token}",
                "apikey": self.settings.SUPABASE_ANON_KEY,
            }
            try:
                response = httpx.get(url, headers=headers, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    return {"sub": data["id"], "email": data.get("email"), "role": data.get("role")}
            except httpx.HTTPError as exc:
                raise AuthenticationError("Unable to validate authentication token") from exc

        raise AuthenticationError("Invalid or expired authentication token")
