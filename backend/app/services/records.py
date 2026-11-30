"""Turn database rows into the plain records the domain layer works on."""

from __future__ import annotations

from ..domain.records import EventRecord, SignalRecord
from ..models import Event, Signal


def event_record(event: Event) -> EventRecord:
    return EventRecord(
        id=event.id,
        type=event.type,
        occurred_at=event.occurred_at,
        summary=event.summary,
        location_code=event.location.code if event.location else None,
        outcome=event.outcome,
        flight_number=event.flight.number if event.flight else None,
    )


def signal_record(signal: Signal) -> SignalRecord:
    return SignalRecord(
        kind=signal.kind,
        title=signal.title,
        published_at=signal.published_at,
        starts_at=signal.starts_at,
        ends_at=signal.ends_at,
        status=signal.status,
        flight_number=signal.flight.number if signal.flight else None,
    )
