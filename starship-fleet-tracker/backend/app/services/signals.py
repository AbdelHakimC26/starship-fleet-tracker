"""Signals collected by the ingest jobs."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models import Signal


def recent_signals(session: Session, limit: int = 50) -> list[Signal]:
    stmt = (
        select(Signal)
        .options(selectinload(Signal.flight))
        .order_by(Signal.published_at.desc())
        .limit(limit)
    )
    return list(session.scalars(stmt))
