"""A vehicle's current state, worked out from its event history.

Design rule: we never store a vehicle's status. We store what happened (events) and
derive the status from it. The status can then never disagree with the timeline,
and correcting a wrong event automatically corrects the status.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from .enums import EventType, VehicleStatus
from .records import EventRecord

# What each event does to the status. Types not listed here (NOTE) change nothing.
STATUS_AFTER: dict[EventType, VehicleStatus] = {
    EventType.SPOTTED: VehicleStatus.IN_PRODUCTION,
    EventType.STACKING_COMPLETE: VehicleStatus.IN_PRODUCTION,
    EventType.ROLLOUT: VehicleStatus.TESTING,
    EventType.ROLLBACK: VehicleStatus.TESTING,
    EventType.CRYO_TEST: VehicleStatus.TESTING,
    EventType.SPIN_PRIME: VehicleStatus.TESTING,
    EventType.STATIC_FIRE: VehicleStatus.TESTING,
    EventType.STACKED: VehicleStatus.ON_PAD,
    EventType.DESTACKED: VehicleStatus.TESTING,
    EventType.LAUNCH: VehicleStatus.FLOWN,
    EventType.CATCH: VehicleStatus.RECOVERED,
    EventType.SPLASHDOWN: VehicleStatus.EXPENDED,
    EventType.LOST: VehicleStatus.LOST,
    EventType.RETIRED: VehicleStatus.RETIRED,
    EventType.SCRAPPED: VehicleStatus.SCRAPPED,
}

# Once a vehicle is in one of these, only a NOTE should ever be added to it.
FINAL: frozenset[VehicleStatus] = frozenset(
    {VehicleStatus.EXPENDED, VehicleStatus.LOST, VehicleStatus.SCRAPPED}
)

# After these the vehicle is no longer at any site, so it has no location.
LEAVES_SITE: frozenset[EventType] = frozenset(
    {EventType.LAUNCH, EventType.SPLASHDOWN, EventType.LOST, EventType.SCRAPPED}
)


@dataclass(frozen=True)
class VehicleState:
    status: VehicleStatus
    location_code: str | None
    first_seen_at: datetime | None
    last_event: EventRecord | None
    flights: int
    static_fires: int
    cryo_tests: int
    warnings: tuple[str, ...]


def derive_state(events: Iterable[EventRecord]) -> VehicleState:
    """Replay a vehicle's events in time order and return where it ended up.

    Events with the same timestamp keep the order they were recorded in (their id).
    """
    ordered = sorted(events, key=lambda e: (e.occurred_at, e.id))
    status = VehicleStatus.UNKNOWN
    location: str | None = None
    counts: Counter[EventType] = Counter()
    warnings: list[str] = []

    for event in ordered:
        if status in FINAL and event.type is not EventType.NOTE:
            warnings.append(
                f"{event.type} on {event.occurred_at:%Y-%m-%d} comes after the vehicle was "
                f"already {status}: check this event"
            )
            continue
        # TODO(you): more data-quality rules, each with a warning and a test. Ideas:
        #   - a CATCH or SPLASHDOWN with no LAUNCH before it
        #   - a RETIRED vehicle that suddenly static-fires
        #   - two LAUNCH events for the same flight
        counts[event.type] += 1
        status = STATUS_AFTER.get(event.type, status)
        if event.location_code:
            location = event.location_code
        if event.type in LEAVES_SITE:
            location = None

    return VehicleState(
        status=status,
        location_code=location,
        first_seen_at=ordered[0].occurred_at if ordered else None,
        last_event=ordered[-1] if ordered else None,
        flights=counts[EventType.LAUNCH],
        static_fires=counts[EventType.STATIC_FIRE],
        cryo_tests=counts[EventType.CRYO_TEST],
        warnings=tuple(warnings),
    )
