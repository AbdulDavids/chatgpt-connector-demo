"""Service layer exposing only MCP-aligned tools: search and fetch."""

from typing import Any, Dict, List
from app.clients.hn_algolia import HNAlgoliaClient
from app.models.mcp import Document, SearchResult, SearchResults

HN_DISCUSS_URL = "https://news.ycombinator.com/item?id={id}"

async def search(query: str) -> SearchResults:
    """Search Hacker News via Algolia and return MCP-shaped results."""
    client = HNAlgoliaClient()
    payload = await client.search(query=query, hits_per_page=20)
    hits: List[Dict[str, Any]] = payload.get("hits", [])

    results: List[SearchResult] = []
    for h in hits:
        oid = str(h.get("objectID"))
        title = h.get("title") or h.get("story_title") or h.get("url") or "Untitled"
        url = h.get("url") or HN_DISCUSS_URL.format(id=oid)
        results.append(SearchResult(id=oid, title=title, url=url))

    return SearchResults(results=results)

async def fetch(id: str) -> Document:
    """Fetch a single HN item by id and normalize to MCP `Document`."""
    # Algolia item IDs are numeric; allow string input
    try:
        item_id = int(id)
    except Exception as exc:
        raise ValueError("Invalid id; must be a numeric HN item id") from exc

    client = HNAlgoliaClient()
    item = await client.item(item_id=item_id)

    title = item.get("title") or "Untitled"
    text = item.get("text") or ""  # stories often have empty text
    url = item.get("url") or HN_DISCUSS_URL.format(id=id)

    metadata: Dict[str, Any] = {
        "author": item.get("author"),
        "points": item.get("points"),
        "num_comments": len(item.get("children", []) or []),
        "created_at": item.get("created_at"),
        "type": item.get("type"),
    }

    return Document(id=str(item.get("id", id)), title=title, text=text, url=url, metadata=metadata)
