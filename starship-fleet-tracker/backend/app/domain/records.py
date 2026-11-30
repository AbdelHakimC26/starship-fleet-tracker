"""Plain, read-only records that the domain logic works on.

The domain layer never touches the database. The services layer turns database rows
into these records first, which keeps the interesting logic easy to test: build a
few records by hand and call a function.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .enums import EventType, Outcome, SignalKind, SignalStatus


@dataclass(frozen=True)
class EventRecord:
    id: int
    type: EventType
    occurred_at: datetime  # timezone-aware UTC, best estimate
    summary: str = ""
    location_code: str | None = None
    outcome: Outcome = Outcome.UNKNOWN
    flight_number: int | None = None


@dataclass(frozen=True)
class SignalRecord:
    kind: SignalKind
    title: str
    published_at: datetime  # when the notice appeared, NOT when it takes effect
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    status: SignalStatus = SignalStatus.ACTIVE
    flight_number: int | None = None
