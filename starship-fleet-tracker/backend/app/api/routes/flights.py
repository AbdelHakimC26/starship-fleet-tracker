from fastapi import APIRouter

from ...schemas import FlightOut, ForecastOut, ForecastRunIn
from ...services import flights, forecasts
from ..deps import AdminOnly, SessionDep

router = APIRouter(prefix="/flights", tags=["flights"])


@router.get("", response_model=list[FlightOut])
def list_flights(session: SessionDep) -> list[FlightOut]:
    return [FlightOut.build(f, launch) for f, launch in flights.list_flights(session)]


@router.get("/{number}", response_model=FlightOut)
def get_flight(number: int, session: SessionDep) -> FlightOut:
    return FlightOut.build(*flights.get_flight(session, number))


@router.get("/{number}/forecast", response_model=ForecastOut)
def get_forecast(number: int, session: SessionDep) -> ForecastOut:
    """The most recent forecast for this flight."""
    return ForecastOut.build(forecasts.latest_forecast(session, number))


@router.post(
    "/{number}/forecast",
    response_model=ForecastOut,
    status_code=201,
    dependencies=[AdminOnly],
)
def run_forecast(
    number: int, session: SessionDep, body: ForecastRunIn | None = None
) -> ForecastOut:
    """Run the forecaster now and store the result. Answers 501 until you've built it."""
    as_of = body.as_of if body else None
    return ForecastOut.build(forecasts.run_forecast(session, number, as_of))
