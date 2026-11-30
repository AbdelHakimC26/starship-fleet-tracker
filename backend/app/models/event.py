from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Column, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from ..domain.enums import EventType, Outcome, TimePrecision
from ._types import UTCDateTime, enum_column, utcnow

if TYPE_CHECKING:
    from .flight import Flight
    from .location import Location
    from .source import Source
    from .vehicle import Vehicle

# Which vehicles took part in which event: a launch involves a booster AND a ship.
event_vehicles = Table(
    "event_vehicles",
    Base.metadata,
    Column("event_id", ForeignKey("events.id", ondelete="CASCADE"), primary_key=True),
    Column("vehicle_id", ForeignKey("vehicles.id", ondelete="CASCADE"), primary_key=True),
)


class Event(Base):
    """Something that happened to one or more vehicles. Timelines are made of these."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[EventType] = mapped_column(enum_column(EventType), index=True)
    # Best estimate of the moment (decides ordering) + how exactly we know it (display).
    occurred_at: Mapped[datetime] = mapped_column(UTCDateTime, index=True)
    precision: Mapped[TimePrecision] = mapped_column(
        enum_column(TimePrecision), default=TimePrecision.DAY
    )
    outcome: Mapped[Outcome] = mapped_column(enum_column(Outcome), default=Outcome.UNKNOWN)
    summary: Mapped[str] = mapped_column(String(280))
    # Free-form extras, e.g. {"engines": 33, "duration_s": 8}
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"))
    flight_id: Mapped[int | None] = mapped_column(ForeignKey("flights.id"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)

    vehicles: Mapped[list[Vehicle]] = relationship(
        secondary=event_vehicles, back_populates="events"
    )
    location: Mapped[Location | None] = relationship()
    flight: Mapped[Flight | None] = relationship(back_populates="events")
    source_links: Mapped[list[EventSource]] = relationship(
        back_populates="event", cascade="all, delete-orphan"
    )


class EventSource(Base):
    """Links an event to a source that backs it up, with the exact moment in a stream."""

    __tablename__ = "event_sources"

    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE"), primary_key=True
    )
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id"), primary_key=True)
    media_offset_s: Mapped[int | None]  # seconds into a video where it happens
    note: Mapped[str | None] = mapped_column(String(280))

    event: Mapped[Event] = relationship(back_populates="source_links")
    source: Mapped[Source] = relationship()
