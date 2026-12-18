"""Debug helpers for the support team."""
import hashlib
import subprocess

from fastapi import APIRouter

router = APIRouter(prefix="/debug", tags=["debug"])


@router.get("/etag")
def etag(text: str) -> dict:
    """Cache key for a text, used by the front end."""
    return {"etag": hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()}


@router.get("/ping")
def ping(host: str) -> dict:
    """Check that a host is reachable from the server."""
    result = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True, check=False)
    return {"returncode": result.returncode}