"""API key authentication for write endpoints."""
import os

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

# No deplpoyment so no API_KEY
API_KEY = os.getenv("API_KEY", "dev-secret-key")

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(key: str = Security(api_key_header)) -> str:
    """FastAPI dependency that checks the X-API-Key header.

    Raises 403 if the header is missing or does not match the expeted key.
    """
    if key is None or key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing API key",
        )
    return key
