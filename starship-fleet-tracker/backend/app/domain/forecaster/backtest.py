"""Backtesting: replay old campaigns to measure how good a forecaster really is.  TODO(you)

This is what makes a forecast worth trusting. The app can say "median error 4 days
over the last 8 flights" only because this code measured it, with the no-peeking
rule from snapshot.py.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from ..records import SignalRecord
from .snapshot import FlightHistory, snapshot_for  # noqa: F401  (you'll need these)
from .types import Forecaster, NotEnoughHistory  # noqa: F401


@dataclass(frozen=True)
class BacktestRow:
    flight_number: int
    days_before: int  # how long before the real liftoff the forecast was made
    most_likely: datetime
    liftoff: datetime
    error_days: float  # most_likely - liftoff in days (negative = predicted too early)
    inside_window: bool  # window_start <= liftoff <= window_end


@dataclass(frozen=True)
class BacktestReport:
    rows: tuple[BacktestRow, ...]
    skipped: int  # forecasts the model declined to make (NotEnoughHistory)
    mean_abs_error_days: float | None  # None when there are no rows
    coverage: float | None  # share of rows whose window contained the real liftoff


def backtest(
    forecaster: Forecaster,
    flights: Sequence[FlightHistory],
    signals: Sequence[SignalRecord] = (),
    days_before: Sequence[int] = (30, 14, 7, 3, 1),
) -> BacktestReport:
    """TODO(you): implement this.

    For every flight that has a liftoff, and for every d in days_before:
      1. as_of = liftoff - d days
      2. snapshot = snapshot_for(flight, flights, signals, as_of)
      3. ask the forecaster; if it raises NotEnoughHistory, add 1 to `skipped`
      4. otherwise record a BacktestRow
    Then fill in mean_abs_error_days and coverage.
    """
    raise NotImplementedError("backtest is yours to write: see its docstring")
