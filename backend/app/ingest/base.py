"""What every collector produces, and the shape every collector has."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol

from ..domain.enums import SignalKind, SignalStatus

USER_AGENT = "StarshipFleetTracker/0.1 (hobby project; contact: you@example.com)"  # TODO(you)


@dataclass(frozen=True)
class RawSignal:
    """One notice, as a collector found it, before it is stored."""

    kind: SignalKind
    external_id: str  # the source's own id for it, or a stable hash of its content
    title: str
    published_at: datetime
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    status: SignalStatus = SignalStatus.ACTIVE
    url: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


class Collector(Protocol):
    name: str  # stored with each signal, e.g. "starbase_access"

    def collect(self) -> list[RawSignal]: ...
