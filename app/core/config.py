from dataclasses import dataclass
import os

@dataclass
class Settings:
    hn_base_url: str = os.getenv("HN_BASE_URL", "https://hn.algolia.com/api/v1")
    request_timeout: float = float(os.getenv("REQUEST_TIMEOUT", "10.0"))
    user_agent: str = os.getenv("USER_AGENT", "hn-mcp-api/0.1")

settings = Settings()
