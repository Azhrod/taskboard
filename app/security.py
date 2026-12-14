"""API key authentication for TaskBoard (requirement SR-1)."""
import os
import secrets

from fastapi import Header, HTTPException

API_KEY_ENV = "TASKBOARD_API_KEY"

def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """FastAPI dependency: reject the request unless it carries the right key."""
    expected = os.environ.get(API_KEY_ENV)
    # TODO 1 (fail closed): if `expected` is missing or empty,
    # raise HTTPException with status 503 and detail "Server misconfigured".
    if not expected:
        raise HTTPException(status_code=503, detail="Server misconfigured")
    # TODO 2: if `x_api_key` is None, or is different from `expected`,
    # raise HTTPException with status 401, detail "Invalid or missing API key"
    # and headers={"WWW-Authenticate": "ApiKey"}.
    # Compare with secrets.compare_digest(a.encode(), b.encode()), not with ==.
    if x_api_key is None or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
