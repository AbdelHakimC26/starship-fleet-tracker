from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel

from ..domain.enums import EventType, VehicleKind, VehicleStatus
from ..domain.lifecycle import VehicleState
from ..models import Vehicle


class LastEventOut(BaseModel):
    type: EventType
    occurred_at: datetime
    summary: str


class VehicleOut(BaseModel):
    """One card on the fleet board."""

    serial: str
    kind: VehicleKind
    version: str | None
    status: VehicleStatus
    location: str | None  # location code, e.g. "MASSEYS"
    first_seen_at: datetime | None
    flights: int
    static_fires: int
    cryo_tests: int
    last_event: LastEventOut | None
    warnings: list[str]

    @classmethod
    def build(cls, vehicle: Vehicle, state: VehicleState) -> VehicleOut:
        return cls(**_fields(vehicle, state))


class VehicleDetailOut(VehicleOut):
    """The header of a vehicle's page."""

    aliases: list[str]
    notes: str | None

    @classmethod
    def build(cls, vehicle: Vehicle, state: VehicleState) -> VehicleDetailOut:
        return cls(**_fields(vehicle, state), aliases=vehicle.aliases or [], notes=vehicle.notes)


def _fields(vehicle: Vehicle, state: VehicleState) -> dict[str, Any]:
    last = state.last_event
    return {
        "serial": vehicle.serial,
        "kind": vehicle.kind,
        "version": vehicle.version,
        "status": state.status,
        "location": state.location_code,
        "first_seen_at": state.first_seen_at,
        "flights": state.flights,
        "static_fires": state.static_fires,
        "cryo_tests": state.cryo_tests,
        "last_event": (
            LastEventOut(type=last.type, occurred_at=last.occurred_at, summary=last.summary)
            if last
            else None
        ),
        "warnings": list(state.warnings),
    }
