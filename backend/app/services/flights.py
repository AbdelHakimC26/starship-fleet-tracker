"""Flights, with their liftoff taken from their LAUNCH event."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..domain.enums import EventType
from ..models import Event, Flight
from .errors import NotFoundError

_LOAD = (
    selectinload(Flight.booster),
    selectinload(Flight.ship),
    selectinload(Flight.pad),
    selectinload(Flight.events),
)


def launch_event(flight: Flight) -> Event | None:
    launches = [e for e in flight.events if e.type is EventType.LAUNCH]
    return min(launches, key=lambda e: (e.occurred_at, e.id)) if launches else None


def list_flights(session: Session) -> list[tuple[Flight, Event | None]]:
    flights = session.scalars(select(Flight).options(*_LOAD).order_by(Flight.number))
    return [(flight, launch_event(flight)) for flight in flights]


def get_flight(session: Session, number: int) -> tuple[Flight, Event | None]:
    flight = session.scalar(select(Flight).where(Flight.number == number).options(*_LOAD))
    if flight is None:
        raise NotFoundError(f"No flight {number}")
    return flight, launch_event(flight)
