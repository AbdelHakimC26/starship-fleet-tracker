"""The FastAPI application. Run it with:  uvicorn app.main:app --reload

Interactive API docs are then at http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import __version__
from .api import api_router
from .config import settings
from .db import init_db
from .services.errors import InvalidRequestError, NotFoundError


def create_app(*, init_database: bool = True) -> FastAPI:
    """Build the app. Tests pass init_database=False and bring their own database."""

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        if init_database:
            init_db()
        yield

    app = FastAPI(
        title="Starship Fleet Tracker API",
        version=__version__,
        summary="Every booster and ship by serial: status, history, and launch readiness.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router, prefix="/api")

    @app.exception_handler(NotFoundError)
    async def _not_found(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidRequestError)
    async def _invalid(_request: Request, exc: InvalidRequestError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(NotImplementedError)
    async def _not_built_yet(_request: Request, exc: NotImplementedError) -> JSONResponse:
        # The TODO(you) parts of the domain raise this until they're written.
        return JSONResponse(status_code=501, content={"detail": f"Not built yet: {exc}"})

    return app


app = create_app()
