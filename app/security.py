
import hashlib
import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from app.config import settings
from app.services.rate_limit import rate_limiter


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
    description="API key required to access AutoTracker endpoints.",
)


def verify_api_key(
    api_key: str | None = Depends(api_key_header),
) -> str:
    expected_key = settings.api_key.get_secret_value()

    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"),
        expected_key.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key",
        )

    key_hash = hashlib.sha256(
        api_key.encode("utf-8")
    ).hexdigest()

    rate_limiter.check(key_hash)

    return api_key
