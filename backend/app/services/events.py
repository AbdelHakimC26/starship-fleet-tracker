"""Recording events: the only way facts enter the system."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..domain.serials import normalize_serial
from ..models import Event, EventSource, Flight, Location, Source, Vehicle
from ..schemas import EventCreate
from .errors import InvalidRequestError, NotFoundError


def create_event(session: Session, data: EventCreate) -> Event:
    """Validate an event against what exists, link its sources, and save it."""
    try:
        serials = sorted({normalize_serial(s) for s in data.vehicles})
    except ValueError as exc:
        raise InvalidRequestError(str(exc)) from exc

    vehicles = list(session.scalars(select(Vehicle).where(Vehicle.serial.in_(serials))))
    missing = set(serials) - {v.serial for v in vehicles}
    if missing:
        raise NotFoundError(f"Unknown vehicle(s): {', '.join(sorted(missing))}")

    location = None
    if data.location:
        location = session.scalar(select(Location).where(Location.code == data.location.upper()))
        if location is None:
            raise InvalidRequestError(f"Unknown location code {data.location!r}")

    flight = None
    if data.flight is not None:
        flight = session.scalar(select(Flight).where(Flight.number == data.flight))
        if flight is None:
            raise InvalidRequestError(f"Unknown flight {data.flight}")

    event = Event(
        type=data.type,
        occurred_at=data.occurred_at,
        precision=data.precision,
        outcome=data.outcome,
        summary=data.summary,
        details=data.details,
        location=location,
        flight=flight,
        vehicles=vehicles,
    )

    linked: set[str] = set()
    for item in data.sources:
        url = str(item.url)
        if url in linked:  # the same link twice in one request
            continue
        linked.add(url)
        source = session.scalar(select(Source).where(Source.url == url))
        if source is None:
            source = Source(url=url, kind=item.kind, publisher=item.publisher, title=item.title)
            session.add(source)
        event.source_links.append(
            EventSource(source=source, media_offset_s=item.media_offset_s, note=item.note)
        )

    session.add(event)
    session.commit()
    return event
