"""Site maps: which vehicles are where right now."""

from __future__ import annotations

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Location
from .errors import NotFoundError
from .vehicles import list_vehicles


def site_map(session: Session, site: str) -> list[tuple[Location, list[str]]]:
    locations = list(
        session.scalars(select(Location).where(Location.site == site).order_by(Location.code))
    )
    if not locations:
        raise NotFoundError(f"No site {site!r}")
    here: dict[str, list[str]] = defaultdict(list)
    for vehicle, state in list_vehicles(session):
        if state.location_code:
            here[state.location_code].append(vehicle.serial)
    return [(location, here[location.code]) for location in locations]
