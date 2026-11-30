from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from ._types import UTCDateTime

if TYPE_CHECKING:
    from .event import Event
    from .location import Location
    from .vehicle import Vehicle


class Flight(Base):
    """A numbered flight test.

    Liftoff time and status are not stored: they come from the flight's LAUNCH event,
    for the same reason a vehicle's status comes from its events.
    """

    __tablename__ = "flights"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(unique=True, index=True)  # Flight 16 -> 16
    booster_id: Mapped[int | None] = mapped_column(ForeignKey("vehicles.id"))
    ship_id: Mapped[int | None] = mapped_column(ForeignKey("vehicles.id"))
    pad_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"))
    net: Mapped[datetime | None] = mapped_column(UTCDateTime)  # announced "no earlier than"
    notes: Mapped[str | None] = mapped_column(Text)

    booster: Mapped[Vehicle | None] = relationship(foreign_keys="Flight.booster_id")
    ship: Mapped[Vehicle | None] = relationship(foreign_keys="Flight.ship_id")
    pad: Mapped[Location | None] = relationship()
    events: Mapped[list[Event]] = relationship(back_populates="flight")
