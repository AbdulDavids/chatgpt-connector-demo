import asyncio
import logging
import os

from fastmcp import FastMCP

from app.core.http import startup as http_startup, shutdown as http_shutdown
from app.services import tools_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SERVER_NAME = os.getenv("MCP_SERVER_NAME", "HN MCP Server")
INSTRUCTIONS = (
    "This MCP server provides search and document retrieval from Hacker News. "
    "Use the `search` tool to find relevant items, then `fetch` to retrieve the full document."
)

HOST = os.getenv("MCP_HOST", "0.0.0.0")
PORT = int(os.getenv("MCP_PORT", "8100"))  # avoid collision with REST app on 8000


def create_server() -> FastMCP:
    mcp = FastMCP(name=SERVER_NAME, instructions=INSTRUCTIONS)

    @mcp.tool()
    async def search(query: str) -> str:
        """
        Return a JSON-encoded string of {"results": [{"id","title","url"}, ...]}.
        The library will wrap this text as an MCP Text content item.
        """
        results_model = await tools_service.search(query=query)
        return results_model.model_dump_json()

    @mcp.tool()
    async def fetch(id: str) -> str:
        """
        Return a JSON-encoded string of a single document object with keys:
        id, title, text, url, metadata (optional).
        """
        doc_model = await tools_service.fetch(id=id)
        return doc_model.model_dump_json()

    return mcp


def main() -> None:
    # Ensure shared HTTP client is available outside FastAPI lifespan
    loop = asyncio.get_event_loop()
    loop.run_until_complete(http_startup())

    server = create_server()

    try:
        logger.info("Starting MCP server (SSE) at %s:%d", HOST, PORT)
        server.run(transport="sse", host=HOST, port=PORT)
    finally:
        loop.run_until_complete(http_shutdown())


if __name__ == "__main__":
    main()
