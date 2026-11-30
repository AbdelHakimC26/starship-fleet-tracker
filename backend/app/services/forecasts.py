"""Running the forecaster against the database, and keeping every forecast it makes."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..domain.forecaster import BaselineGapForecaster, FlightHistory, Forecaster, snapshot_for
from ..models import Event, Flight, Forecast, Signal, Vehicle
from .errors import NotFoundError
from .flights import get_flight, launch_event
from .records import event_record, signal_record

DEFAULT_FORECASTER: Forecaster = BaselineGapForecaster()


def latest_forecast(session: Session, number: int) -> Forecast:
    flight, _ = get_flight(session, number)
    row = session.scalar(
        select(Forecast)
        .where(Forecast.flight_id == flight.id)
        .order_by(Forecast.generated_at.desc())
        .limit(1)
    )
    if row is None:
        raise NotFoundError(f"No forecast for flight {number} yet")
    return row


def run_forecast(
    session: Session,
    number: int,
    as_of: datetime | None = None,
    forecaster: Forecaster = DEFAULT_FORECASTER,
) -> Forecast:
    """Forecast one flight as of `as_of` (default: now) and store the result."""
    flight, _ = get_flight(session, number)
    as_of = as_of or datetime.now(UTC)
    histories = flight_histories(session)
    target = next(h for h in histories if h.flight_number == number)
    signals = [signal_record(s) for s in session.scalars(select(Signal))]

    result = forecaster.predict(snapshot_for(target, histories, signals, as_of))

    row = Forecast(
        flight=flight,
        model=forecaster.name,
        model_version=forecaster.version,
        as_of=as_of,
        window_start=result.window_start,
        most_likely=result.most_likely,
        window_end=result.window_end,
        confidence=result.confidence,
        blockers=list(result.blockers),
        features=dict(result.features),
    )
    session.add(row)
    session.commit()
    return row


def flight_histories(session: Session) -> list[FlightHistory]:
    """Every flight with all events of its booster and ship. Input for snapshot_for."""
    vehicle_events = selectinload(Vehicle.events).options(
        selectinload(Event.location), selectinload(Event.flight)
    )
    flights = session.scalars(
        select(Flight).options(
            selectinload(Flight.booster).options(vehicle_events),
            selectinload(Flight.ship).options(vehicle_events),
            selectinload(Flight.events),
        )
    )
    histories = []
    for flight in flights:
        launch = launch_event(flight)
        histories.append(
            FlightHistory(
                flight_number=flight.number,
                booster_events=_records(flight.booster),
                ship_events=_records(flight.ship),
                liftoff=launch.occurred_at if launch else None,
            )
        )
    return histories


def _records(vehicle: Vehicle | None) -> tuple:
    if vehicle is None:
        return ()
    return tuple(event_record(e) for e in vehicle.events)
