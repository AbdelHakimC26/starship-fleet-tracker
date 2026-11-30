"""Shared test fixtures: a fresh in-memory database with the dev seed, and an API client."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from app.db import get_session, init_db, make_engine
from app.main import create_app
from app.seed.loader import load_seed, read_seed


@pytest.fixture
def engine() -> Engine:
    engine = make_engine("sqlite://")  # in memory: gone after each test
    init_db(engine)
    with Session(engine) as session:
        load_seed(session, read_seed())
    return engine


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with sessionmaker(bind=engine, expire_on_commit=False)() as session:
        yield session


@pytest.fixture
def client(engine: Engine) -> Iterator[TestClient]:
    app = create_app(init_database=False)
    make_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def _session() -> Iterator[Session]:
        with make_session() as session:
            yield session

    app.dependency_overrides[get_session] = _session
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def admin() -> dict[str, str]:
    return {"X-Admin-Token": settings.admin_token}
