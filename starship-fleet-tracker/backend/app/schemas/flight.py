from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from ..domain.enums import FlightStatus, TimePrecision
from ..models import Event, Flight


class FlightOut(BaseModel):
    number: int
    status: FlightStatus
    booster: str | None
    ship: str | None
    pad: str | None
    net: datetime | None
    liftoff_at: datetime | None
    liftoff_precision: TimePrecision | None
    notes: str | None

    @classmethod
    def build(cls, flight: Flight, launch: Event | None) -> FlightOut:
        return cls(
            number=flight.number,
            status=FlightStatus.FLOWN if launch else FlightStatus.PLANNED,
            booster=flight.booster.serial if flight.booster else None,
            ship=flight.ship.serial if flight.ship else None,
            pad=flight.pad.code if flight.pad else None,
            net=flight.net,
            liftoff_at=launch.occurred_at if launch else None,
            liftoff_precision=launch.precision if launch else None,
            notes=flight.notes,
        )
