"""Database tables. Importing this package registers every table on Base.metadata."""

from .event import Event, EventSource, event_vehicles
from .flight import Flight
from .forecast import Forecast
from .location import Location
from .signal import Signal
from .source import Source
from .vehicle import Vehicle

__all__ = [
    "Event",
    "EventSource",
    "Flight",
    "Forecast",
    "Location",
    "Signal",
    "Source",
    "Vehicle",
    "event_vehicles",
]
