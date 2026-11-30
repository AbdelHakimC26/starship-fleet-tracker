"""Storing signals: collecting twice must never create duplicates."""

from dataclasses import replace
from datetime import UTC, datetime

from app.domain.enums import SignalKind, SignalStatus
from app.ingest.base import RawSignal
from app.ingest.store import store_signals

CLOSURE = RawSignal(
    kind=SignalKind.ROAD_DELAY,
    external_id="road_delay:2026-12-08T05:59",
    title="Road delay, Highway 4",
    published_at=datetime(2026, 12, 6, 15, 0, tzinfo=UTC),
    starts_at=datetime(2026, 12, 8, 5, 59, tzinfo=UTC),
    ends_at=datetime(2026, 12, 8, 10, 0, tzinfo=UTC),
)


def test_new_signals_are_added_and_repeats_are_left_alone(session):
    first = store_signals(session, "starbase_access", [CLOSURE])
    second = store_signals(session, "starbase_access", [CLOSURE])
    assert (first.added, second.added, second.unchanged) == (1, 0, 1)


def test_a_changed_signal_is_updated_in_place(session):
    store_signals(session, "starbase_access", [CLOSURE])
    canceled = replace(CLOSURE, status=SignalStatus.CANCELED)
    result = store_signals(session, "starbase_access", [canceled])
    assert (result.added, result.updated) == (0, 1)
