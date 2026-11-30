"""Settings, read once from environment variables.

Every setting has a safe default for local development, so the app starts with no
setup at all. When you deploy, set real values as environment variables.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


def _csv(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(",") if part.strip())


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("SFT_DATABASE_URL", "sqlite:///./fleet.db")
    # Write endpoints (recording events, running the forecaster) need this value in the
    # X-Admin-Token header. Change it before the app is reachable by anyone else.
    admin_token: str = os.getenv("SFT_ADMIN_TOKEN", "dev-admin-token")
    # Web origins allowed to call the API from a browser (the Vite dev server by default).
    cors_origins: tuple[str, ...] = _csv(os.getenv("SFT_CORS_ORIGINS", "http://localhost:5173"))


settings = Settings()
