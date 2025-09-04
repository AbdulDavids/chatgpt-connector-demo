"""Algolia client wrapper limited to endpoints needed by MCP-like tools.

Only exposes `search` and `item` methods required by the API surface.
"""

from typing import Any, Dict
from httpx import AsyncClient
from app.core.http import get_client

class HNAlgoliaClient:
    """Minimal Hacker News Algolia API client.

    Parameters
    - http: Optional pre-initialized AsyncClient. Defaults to the shared client.
    """

    def __init__(self, http: AsyncClient | None = None):
        self.http = http or get_client()

    async def _get(self, path: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        """Perform a GET request and return parsed JSON.

        Raises httpx.HTTPStatusError on non-2xx responses.
        """
        resp = await self.http.get(path, params=params or {})
        resp.raise_for_status()
        return resp.json()

    async def search(self, *, query: str, hits_per_page: int = 20) -> Dict[str, Any]:
        """Search HN stories and comments.

        Mirrors Algolia `/search` with a default page size of 20.
        """
        return await self._get(
            "/search",
            params={"query": query, "hitsPerPage": hits_per_page},
        )

    async def item(self, *, item_id: int) -> Dict[str, Any]:
        """Fetch a single HN item by numeric ID."""
        return await self._get(f"/items/{item_id}")
