from fastapi import APIRouter, Query

from ...schemas import SignalOut
from ...services import signals
from ..deps import SessionDep

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("", response_model=list[SignalOut])
def recent_signals(session: SessionDep, limit: int = Query(50, ge=1, le=500)) -> list[SignalOut]:
    """Latest closures and notices found by the ingest jobs, newest first."""
    return [SignalOut.build(s) for s in signals.recent_signals(session, limit)]
