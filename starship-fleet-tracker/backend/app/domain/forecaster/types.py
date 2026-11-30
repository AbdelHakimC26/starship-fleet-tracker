"""The forecaster's inputs and outputs: what it may know, and what it must answer."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Protocol

from ..records import SignalRecord


class Milestone(StrEnum):
    """Checkpoints in a launch campaign: the forecaster's main evidence."""

    BOOSTER_CRYO = "booster_cryo"
    BOOSTER_STATIC_FIRE = "booster_static_fire"
    SHIP_CRYO = "ship_cryo"
    SHIP_STATIC_FIRE = "ship_static_fire"
    FULL_STACK = "full_stack"


@dataclass(frozen=True)
class PastCampaign:
    """A flight that already happened: when it reached each milestone, and when it flew."""

    flight_number: int
    liftoff: datetime
    milestones: dict[Milestone, datetime]


@dataclass(frozen=True)
class CampaignSnapshot:
    """Everything the forecaster may know about one upcoming flight at `as_of`.

    Nothing in here happened, or was published, at or after `as_of`. That rule makes
    backtesting honest: replaying an old campaign, the model sees exactly what we
    could have seen back then. snapshot.py enforces it.
    """

    flight_number: int
    as_of: datetime
    milestones: dict[Milestone, datetime]  # reached so far in this campaign
    past_campaigns: tuple[PastCampaign, ...]  # flights that lifted off before as_of
    signals: tuple[SignalRecord, ...] = ()  # notices published before as_of


@dataclass(frozen=True)
class ForecastResult:
    window_start: datetime  # early edge of the likely window (about the 10th percentile)
    most_likely: datetime  # the single best guess (the median)
    window_end: datetime  # late edge (about the 90th percentile)
    confidence: float  # 0..1; ideally how often past windows really held the launch
    blockers: tuple[str, ...] = ()  # milestones still missing, e.g. "ship_static_fire"
    features: dict[str, float | str] = field(default_factory=dict)  # what the model used


class NotEnoughHistory(Exception):
    """Raised by a forecaster that has too little data to say anything useful."""


class Forecaster(Protocol):
    """Any forecasting model. Models can be swapped without touching the rest of the app."""

    name: str
    version: str

    def predict(self, snapshot: CampaignSnapshot) -> ForecastResult: ...
