"""The no-peeking rule: build exactly what the forecaster may know at one moment."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from ..records import EventRecord, SignalRecord
from .milestones import extract_milestones
from .types import CampaignSnapshot, PastCampaign


@dataclass(frozen=True)
class FlightHistory:
    """Every recorded event of one flight's booster and ship, plus its liftoff if it flew."""

    flight_number: int
    booster_events: tuple[EventRecord, ...] = ()
    ship_events: tuple[EventRecord, ...] = ()
    liftoff: datetime | None = None


def snapshot_for(
    target: FlightHistory,
    flights: Sequence[FlightHistory],
    signals: Sequence[SignalRecord],
    as_of: datetime,
) -> CampaignSnapshot:
    """What could we have known about `target` at `as_of`?

    - the target's milestones, from events before `as_of`
    - every *other* flight that lifted off before `as_of`, with its milestones as
      they stood just before its own liftoff
    - signals *published* before `as_of`. A closure posted later is invisible, even
      if the closure itself starts earlier.

    The live app calls this with as_of = now; the backtest with dates in the past.
    Because both go through this one function, a backtest can't accidentally peek.
    """
    past = tuple(
        PastCampaign(
            flight_number=flight.flight_number,
            liftoff=flight.liftoff,
            milestones=extract_milestones(
                flight.booster_events, flight.ship_events, flight.liftoff
            ),
        )
        for flight in sorted(flights, key=lambda f: f.flight_number)
        if flight.flight_number != target.flight_number
        and flight.liftoff is not None
        and flight.liftoff < as_of
    )
    return CampaignSnapshot(
        flight_number=target.flight_number,
        as_of=as_of,
        milestones=extract_milestones(target.booster_events, target.ship_events, as_of),
        past_campaigns=past,
        signals=tuple(s for s in signals if s.published_at < as_of),
    )
