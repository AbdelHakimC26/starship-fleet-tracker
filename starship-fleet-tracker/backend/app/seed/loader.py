"""Load seed data (JSON) into an empty database."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from ..domain.enums import (
    EventType,
    LocationKind,
    Outcome,
    SourceKind,
    TimePrecision,
    VehicleKind,
)
from ..models import Event, EventSource, Flight, Location, Source, Vehicle

DEV_SEED = Path(__file__).with_name("dev_seed.json")


def read_seed(path: Path = DEV_SEED) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_seed(session: Session, data: dict[str, Any]) -> dict[str, int]:
    """Insert everything in `data` into empty tables. Returns how many of each it added."""
    locations = {
        item["code"]: Location(
            code=item["code"],
            name=item["name"],
            site=item["site"],
            kind=LocationKind(item["kind"]),
            map_x=item.get("map_x"),
            map_y=item.get("map_y"),
        )
        for item in data["locations"]
    }
    sources = {
        key: Source(
            url=item["url"],
            kind=SourceKind(item["kind"]),
            publisher=item.get("publisher"),
            title=item.get("title"),
        )
        for key, item in data["sources"].items()
    }
    vehicles = {
        item["serial"]: Vehicle(
            serial=item["serial"],
            kind=VehicleKind(item["kind"]),
            version=item.get("version"),
            aliases=item.get("aliases", []),
            notes=item.get("notes"),
        )
        for item in data["vehicles"]
    }
    flights = {
        item["number"]: Flight(
            number=item["number"],
            booster=_ref(vehicles, item.get("booster"), "vehicle"),
            ship=_ref(vehicles, item.get("ship"), "vehicle"),
            pad=_ref(locations, item.get("pad"), "location"),
            net=_datetime(item.get("net")),
            notes=item.get("notes"),
        )
        for item in data["flights"]
    }
    events = []
    for item in data["events"]:
        event = Event(
            type=EventType(item["type"]),
            occurred_at=_datetime(item["occurred_at"]),
            precision=TimePrecision(item.get("precision", "day")),
            outcome=Outcome(item.get("outcome", "unknown")),
            summary=item["summary"],
            details=item.get("details", {}),
            location=_ref(locations, item.get("location"), "location"),
            flight=_ref(flights, item.get("flight"), "flight"),
            vehicles=[_ref(vehicles, serial, "vehicle") for serial in item["vehicles"]],
        )
        for key in item["sources"]:
            event.source_links.append(EventSource(source=_ref(sources, key, "source")))
        events.append(event)

    for group in (locations.values(), sources.values(), vehicles.values(), flights.values()):
        session.add_all(group)
    session.add_all(events)  # in file order, so ids follow the file
    session.commit()
    return {
        "locations": len(locations),
        "sources": len(sources),
        "vehicles": len(vehicles),
        "flights": len(flights),
        "events": len(events),
    }


def _ref[T](table: dict[Any, T], key: Any, what: str) -> T | None:
    if key is None:
        return None
    if key not in table:
        raise ValueError(f"Seed refers to an unknown {what}: {key!r}")
    return table[key]


def _datetime(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None
