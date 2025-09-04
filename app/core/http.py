"""Shared httpx AsyncClient lifecycle for outbound requests.

This module centralizes the HTTP client so connection pooling and timeouts
are consistently applied across services.
"""

import logging
import httpx
from .config import settings

_client: httpx.AsyncClient | None = None
logger = logging.getLogger(__name__)

async def startup() -> None:
    global _client
    if _client is None:
        common_kwargs: dict = {
            "base_url": settings.hn_base_url,
            "timeout": settings.request_timeout,
            "headers": {"User-Agent": settings.user_agent},
        }
        try:
            _client = httpx.AsyncClient(http2=True, **common_kwargs)
        except ImportError:
            # Fallback gracefully to HTTP/1.1 when the optional h2 dependency
            # is not installed. This avoids forcing an extra dependency.
            logger.warning("httpx HTTP/2 unavailable (missing 'h2'); falling back to HTTP/1.1")
            _client = httpx.AsyncClient(**common_kwargs)

async def shutdown() -> None:
    global _client
    if _client is not None:
        await _client.aclose()
        _client = None

def get_client() -> httpx.AsyncClient:
    if _client is None:
        raise RuntimeError("HTTP client not initialized. Start FastAPI app to init client.")
    return _client
