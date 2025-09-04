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
