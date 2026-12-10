import time
from collections import defaultdict, deque
from typing import Any, Deque, Dict, Optional

import jwt
from jwt import InvalidTokenError, PyJWKClient

from app.core.config import Settings, get_settings
from app.core.exceptions import AuthenticationError, RateLimitError


class InMemoryRateLimiter:
    """Simple sliding-window rate limiter for API protection."""

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int, window_seconds: int = 60) -> None:
        now = time.monotonic()
        bucket = self._buckets[key]
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            raise RateLimitError()
        bucket.append(now)

    def clear(self) -> None:
        self._buckets.clear()


rate_limiter = InMemoryRateLimiter()


def decode_supabase_jwt(token: str, settings: Optional[Settings] = None) -> Dict[str, Any]:
    """
    Validate a Supabase JWT access token.

    Validates signature, expiration, issuer (when configured), and audience.
    """
    cfg = settings or get_settings()
    if not token:
        raise AuthenticationError("Missing bearer token")

    try:
        header = jwt.get_unverified_header(token)
    except InvalidTokenError as exc:
        raise AuthenticationError("Invalid authentication token") from exc

    alg = header.get("alg", "HS256")
    decode_options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_aud": bool(cfg.SUPABASE_JWT_AUDIENCE),
        "verify_iss": bool(cfg.supabase_issuer),
    }

    kwargs: Dict[str, Any] = {
        "algorithms": [alg],
        "options": decode_options,
    }
    if cfg.SUPABASE_JWT_AUDIENCE:
        kwargs["audience"] = cfg.SUPABASE_JWT_AUDIENCE
    if cfg.supabase_issuer:
        kwargs["issuer"] = cfg.supabase_issuer

    try:
        if alg.startswith("HS"):
            if not cfg.SUPABASE_JWT_SECRET:
                raise AuthenticationError("Token verification is not configured")
            payload = jwt.decode(token, cfg.SUPABASE_JWT_SECRET, **kwargs)
        else:
            if not cfg.SUPABASE_URL:
                raise AuthenticationError("Token issuer is not configured")
            jwks_url = f"{cfg.SUPABASE_URL.rstrip('/')}/auth/v1/.well-known/jwks.json"
            jwk_client = PyJWKClient(jwks_url)
            signing_key = jwk_client.get_signing_key_from_jwt(token)
            payload = jwt.decode(token, signing_key.key, **kwargs)
    except InvalidTokenError as exc:
        raise AuthenticationError("Invalid or expired authentication token") from exc

    if not payload.get("sub"):
        raise AuthenticationError("Token subject missing")
    return payload
