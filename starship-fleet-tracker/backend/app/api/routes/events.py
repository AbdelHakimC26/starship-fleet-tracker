from fastapi import APIRouter

from ...schemas import EventCreate, EventOut
from ...services import events
from ..deps import AdminOnly, SessionDep

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventOut, status_code=201, dependencies=[AdminOnly])
def create_event(data: EventCreate, session: SessionDep) -> EventOut:
    """Record something that happened. Needs at least one source, always."""
    return EventOut.build(events.create_event(session, data))
