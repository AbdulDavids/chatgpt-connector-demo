"""HTTP route layer exposing MCP-aligned tool endpoints.

Endpoints (ChatGPT MCP-compatible envelopes):
- GET /v1/search -> MCP content array with JSON-encoded `SearchResults`
- GET /v1/fetch/{id} -> MCP content array with JSON-encoded `Document`
"""

from fastapi import APIRouter, HTTPException, Query
from app.models.mcp import (
    Document,
    SearchResults,
    MCPContentText,
    MCPToolResponse,
)
from app.services import tools_service

router = APIRouter(prefix="/v1", tags=["mcp-tools"])

@router.get(
    "/search",
    response_model=MCPToolResponse,
    summary="Search Hacker News (Algolia)",
    description="Search titles and content; returns MCP-shaped results list.",
    operation_id="search",
)
async def search(query: str = Query(..., min_length=1, description="Keywords to search for")):
    try:
        results: SearchResults = await tools_service.search(query=query)
        payload = results.model_dump_json()
        return MCPToolResponse(content=[MCPContentText(text=payload)])
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

@router.get(
    "/fetch/{id}",
    response_model=MCPToolResponse,
    summary="Fetch a single HN item by id",
    description="Returns a normalized MCP Document for the given item id.",
    operation_id="fetch",
)
async def fetch(id: str):
    try:
        doc: Document = await tools_service.fetch(id=id)
        payload = doc.model_dump_json()
        return MCPToolResponse(content=[MCPContentText(text=payload)])
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        # Propagate 404/5xx from upstream as bad gateway for now
        raise HTTPException(status_code=502, detail=str(e))
