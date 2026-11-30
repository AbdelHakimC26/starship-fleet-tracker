"""The readiness forecaster: when will a flight most likely launch?

types.py       inputs and outputs (CampaignSnapshot -> ForecastResult)
snapshot.py    the no-peeking rule: what the model may know at a moment in time
milestones.py  raw events -> campaign milestones            TODO(you)
baseline.py    the first model: typical milestone-to-liftoff gaps  TODO(you)
backtest.py    replay old campaigns to measure accuracy     TODO(you)
"""

from .backtest import BacktestReport, BacktestRow, backtest
from .baseline import BaselineGapForecaster
from .milestones import extract_milestones
from .snapshot import FlightHistory, snapshot_for
from .types import (
    CampaignSnapshot,
    Forecaster,
    ForecastResult,
    Milestone,
    NotEnoughHistory,
    PastCampaign,
)

__all__ = [
    "BacktestReport",
    "BacktestRow",
    "BaselineGapForecaster",
    "CampaignSnapshot",
    "FlightHistory",
    "ForecastResult",
    "Forecaster",
    "Milestone",
    "NotEnoughHistory",
    "PastCampaign",
    "backtest",
    "extract_milestones",
    "snapshot_for",
]
