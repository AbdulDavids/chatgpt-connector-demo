# HN MCP-like API (search + fetch only)

A minimal FastAPI server that wraps the Hacker News Algolia API, exposing only two endpoints mirroring MCP tool shapes: `search` and `fetch`. This is designed to be extended into a full MCP server later.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload
```

Docs: http://127.0.0.1:8000/docs

OpenAPI (MCP-optimized): see `hn-mcp.yaml`.

### Configuration

Environment variables:

- `HN_BASE_URL` (default `https://hn.algolia.com/api/v1`)
- `REQUEST_TIMEOUT` (default `10.0` seconds)
- `USER_AGENT` (default `hn-mcp-api/0.1`)

## Endpoints
- GET /v1/search?query=your+keywords
  - Returns MCP envelope: `{ "content": [{ "type": "text", "text": "{\\"results\\":[...]" }] }`
- GET /v1/fetch/{id}
  - Returns MCP envelope: `{ "content": [{ "type": "text", "text": "{...document json...}" }] }`

## Examples
```bash
curl 'http://127.0.0.1:8000/v1/search?query=fastapi'

curl 'http://127.0.0.1:8000/v1/fetch/37570037'
```

## Notes
- `id` is always returned as a string for consistency with MCP.
- `text` for external story links is often empty (Algolia does not include article bodies). Comments/Ask posts include text.
- This API intentionally implements only `search` and `fetch` to mirror MCP integration requirements.

## Run programmatically (ASGI)

You can mount and call the app in-process for tests:

```python
import asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app

async def main():
    transport = ASGITransport(app=app, lifespan='on')
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.get("/v1/search", params={"query": "fastapi"})

asyncio.run(main())
```

## FastMCP server (SSE)

Run a standalone MCP server using SSE transport. This service reuses the same search/fetch logic but runs independently of the REST API.

### Quickstart (MCP server)

```bash
uv pip install -e .
uv run python -m mcp_server.main
# or, if you enabled the console script
uv run mcp-hn
```

- **SSE URL**: `http://127.0.0.1:8100/sse/`

### Environment

- **MCP_HOST**: default `0.0.0.0`
- **MCP_PORT**: default `8100`
- **HN_BASE_URL**, **REQUEST_TIMEOUT**, **USER_AGENT**: already supported via `app.core.config`

### Connect in ChatGPT connectors

- Add MCP server with label `hn`
- **Allowed tools**: `["search", "fetch"]`
- **Require approval**: `never`
- **Server URL**: your `/sse/` endpoint, e.g., `http://localhost:8100/sse/` (use a public URL via ngrok when needed)
