"""Pydantic models shaped to match MCP tool outputs.

All identifiers are strings for MCP compatibility.
"""

from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel

class SearchResult(BaseModel):
    id: str
    title: str
    url: str

class SearchResults(BaseModel):
    results: List[SearchResult]

class Document(BaseModel):
    id: str
    title: str
    text: str
    url: str
    metadata: Optional[Dict[str, Any]] = None

class MCPContentText(BaseModel):
    """MCP content item conveying JSON-encoded text payloads.

    ChatGPT connectors expect tool results to be returned as a content array
    with a single item of type "text", whose `text` field contains a
    JSON-encoded string representing the result object.
    """
    type: Literal["text"] = "text"
    text: str

class MCPToolResponse(BaseModel):
    """MCP tool response envelope used by ChatGPT connectors and Gram."""
    content: List[MCPContentText]
