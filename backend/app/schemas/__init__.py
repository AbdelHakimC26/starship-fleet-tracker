"""The API's contracts: exactly what goes in and comes out as JSON.

These are deliberately separate from the database models. The database can change
shape without breaking the web app, as long as these stay the same.
"""

from .event import EventCreate, EventOut, SourceIn, SourceOut
from .flight import FlightOut
from .forecast import ForecastOut, ForecastRunIn
from .signal import SignalOut
from .site import MapLocationOut, SiteMapOut
from .vehicle import LastEventOut, VehicleDetailOut, VehicleOut

__all__ = [
    "EventCreate",
    "EventOut",
    "FlightOut",
    "ForecastOut",
    "ForecastRunIn",
    "LastEventOut",
    "MapLocationOut",
    "SignalOut",
    "SiteMapOut",
    "SourceIn",
    "SourceOut",
    "VehicleDetailOut",
    "VehicleOut",
]
