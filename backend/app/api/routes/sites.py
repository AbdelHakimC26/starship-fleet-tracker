from fastapi import APIRouter

from ...schemas import MapLocationOut, SiteMapOut
from ...services import sites
from ..deps import SessionDep

router = APIRouter(prefix="/sites", tags=["sites"])


@router.get("/{site}/map", response_model=SiteMapOut)
def site_map(site: str, session: SessionDep) -> SiteMapOut:
    """Every location of a site (e.g. "starbase") and which vehicles are there now."""
    return SiteMapOut(
        site=site,
        locations=[
            MapLocationOut(
                code=loc.code,
                name=loc.name,
                kind=loc.kind,
                map_x=loc.map_x,
                map_y=loc.map_y,
                vehicles=serials,
            )
            for loc, serials in sites.site_map(session, site)
        ],
    )
