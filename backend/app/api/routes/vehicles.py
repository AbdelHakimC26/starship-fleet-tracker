from fastapi import APIRouter

from ...domain.enums import VehicleKind, VehicleStatus
from ...schemas import EventOut, VehicleDetailOut, VehicleOut
from ...services import vehicles
from ..deps import SessionDep

router = APIRouter(prefix="/vehicles", tags=["vehicles"])


@router.get("", response_model=list[VehicleOut])
def list_vehicles(
    session: SessionDep,
    kind: VehicleKind | None = None,
    status: VehicleStatus | None = None,
) -> list[VehicleOut]:
    """The fleet board: every vehicle and its current (derived) state."""
    return [VehicleOut.build(v, s) for v, s in vehicles.list_vehicles(session, kind, status)]


@router.get("/{serial}", response_model=VehicleDetailOut)
def get_vehicle(serial: str, session: SessionDep) -> VehicleDetailOut:
    """One vehicle. `serial` can be written loosely: B23, b23 and "Booster 23" all work."""
    vehicle, state = vehicles.get_vehicle(session, serial)
    return VehicleDetailOut.build(vehicle, state)


@router.get("/{serial}/timeline", response_model=list[EventOut])
def get_timeline(serial: str, session: SessionDep) -> list[EventOut]:
    """A vehicle's life story, oldest event first, every event with its sources."""
    return [EventOut.build(e) for e in vehicles.timeline(session, serial)]
