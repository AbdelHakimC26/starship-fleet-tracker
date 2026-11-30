"""Database plumbing: the engine, sessions, and the Base class every model inherits."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

from .config import settings


class Base(DeclarativeBase):
    """Parent of every ORM model. Base.metadata knows every table."""


def make_engine(url: str) -> Engine:
    """Create an engine. SQLite needs a few tweaks, all handled here."""
    if not url.startswith("sqlite"):
        return create_engine(url)

    kwargs: dict[str, Any] = {
        # FastAPI may use a session in a different thread from the one that opened it.
        "connect_args": {"check_same_thread": False},
    }
    if url in ("sqlite://", "sqlite:///:memory:"):
        # An in-memory database lives inside one connection, so everyone shares it.
        kwargs["poolclass"] = StaticPool
    engine = create_engine(url, **kwargs)

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _connection_record):
        # SQLite ignores foreign keys unless each connection switches them on.
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


engine = make_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: one session per request, always closed afterwards."""
    with SessionLocal() as session:
        yield session


def init_db(bind: Engine = engine) -> None:
    """Create any missing tables.

    Fine while the schema keeps changing: when it changes, reset and re-seed.
    Switch to Alembic migrations once there is data you can't throw away.
    """
    from . import models  # noqa: F401  (importing the models registers their tables)

    Base.metadata.create_all(bind)


def reset_db(bind: Engine = engine) -> None:
    """Drop and recreate every table. Development only: this deletes all data."""
    from . import models  # noqa: F401

    Base.metadata.drop_all(bind)
    Base.metadata.create_all(bind)
