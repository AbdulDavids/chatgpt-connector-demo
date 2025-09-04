"""FastAPI application exposing only MCP-aligned endpoints.

This keeps a clean boundary for later MCP server integration.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.http import startup as http_startup, shutdown as http_shutdown
from app.api.routes.tools import router as tools_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await http_startup()
    yield
    await http_shutdown()

app = FastAPI(title="HN MCP-like API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tools_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
