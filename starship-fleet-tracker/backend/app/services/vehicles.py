"""Vehicles and their derived state."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..domain.enums import VehicleKind, VehicleStatus
from ..domain.lifecycle import VehicleState, derive_state
from ..domain.serials import normalize_serial, serial_sort_key
from ..models import Event, EventSource, Vehicle
from .errors import NotFoundError
from .records import event_record

# Load each vehicle's events together with what derive_state needs, in a few queries
# instead of one per vehicle.
_WITH_EVENTS = selectinload(Vehicle.events).options(
    selectinload(Event.location), selectinload(Event.flight)
)


def list_vehicles(
    session: Session,
    kind: VehicleKind | None = None,
    status: VehicleStatus | None = None,
) -> list[tuple[Vehicle, VehicleState]]:
    """Every vehicle with its current state, sorted B9 before B10.

    Status is derived, so it is filtered here in Python rather than in SQL. That is
    fine for a fleet of dozens. With thousands you would store the derived state in
    its own table (a "projection") and refresh it whenever an event is added.
    """
    stmt = select(Vehicle).options(_WITH_EVENTS)
    if kind is not None:
        stmt = stmt.where(Vehicle.kind == kind)
    rows = []
    for vehicle in session.scalars(stmt):
        state = derive_state(event_record(e) for e in vehicle.events)
        if status is None or state.status == status:
            rows.append((vehicle, state))
    rows.sort(key=lambda row: serial_sort_key(row[0].serial))
    return rows


def get_vehicle(session: Session, serial: str) -> tuple[Vehicle, VehicleState]:
    vehicle = _find(session, serial)
    return vehicle, derive_state(event_record(e) for e in vehicle.events)


def timeline(session: Session, serial: str) -> list[Event]:
    """A vehicle's events, oldest first, with their sources."""
    vehicle = _find(session, serial)
    stmt = (
        select(Event)
        .where(Event.vehicles.any(Vehicle.id == vehicle.id))
        .options(
            selectinload(Event.vehicles),
            selectinload(Event.location),
            selectinload(Event.flight),
            selectinload(Event.source_links).selectinload(EventSource.source),
        )
        .order_by(Event.occurred_at, Event.id)
    )
    return list(session.scalars(stmt))


def _find(session: Session, serial: str) -> Vehicle:
    try:
        canonical = normalize_serial(serial)
    except ValueError as exc:
        raise NotFoundError(str(exc)) from exc
    vehicle = session.scalar(
        select(Vehicle).where(Vehicle.serial == canonical).options(_WITH_EVENTS)
    )
    if vehicle is None:
        raise NotFoundError(f"No vehicle {canonical}")
    return vehicle
