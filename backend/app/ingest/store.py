"""Store collected signals without duplicates: new ones are added, changed ones updated."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Signal
from .base import RawSignal

_UPDATABLE = ("kind", "title", "published_at", "starts_at", "ends_at", "status", "url", "raw")


@dataclass(frozen=True)
class StoreResult:
    added: int
    updated: int
    unchanged: int


def store_signals(session: Session, collector: str, signals: Iterable[RawSignal]) -> StoreResult:
    added = updated = unchanged = 0
    for raw in signals:
        existing = session.scalar(
            select(Signal).where(
                Signal.collector == collector, Signal.external_id == raw.external_id
            )
        )
        if existing is None:
            session.add(
                Signal(
                    collector=collector,
                    external_id=raw.external_id,
                    **{name: getattr(raw, name) for name in _UPDATABLE},
                )
            )
            added += 1
            continue
        changes = {
            name: getattr(raw, name)
            for name in _UPDATABLE
            if getattr(existing, name) != getattr(raw, name)
        }
        if changes:  # e.g. a closure that got canceled
            for name, value in changes.items():
                setattr(existing, name, value)
            updated += 1
        else:
            unchanged += 1
    session.commit()
    return StoreResult(added=added, updated=updated, unchanged=unchanged)
