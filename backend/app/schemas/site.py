from __future__ import annotations

from pydantic import BaseModel

from ..domain.enums import LocationKind


class MapLocationOut(BaseModel):
    code: str
    name: str
    kind: LocationKind
    map_x: float | None
    map_y: float | None
    vehicles: list[str]  # serials currently here


class SiteMapOut(BaseModel):
    site: str
    locations: list[MapLocationOut]
