"""The first model: "how long did this step usually take before?"      TODO(you)"""

from __future__ import annotations

from .types import CampaignSnapshot, ForecastResult, Milestone, NotEnoughHistory  # noqa: F401


class BaselineGapForecaster:
    """Predicts liftoff from how long past campaigns took from a milestone to liftoff.

    In one sentence: if past ship static fires were followed by liftoff after 10, 20
    and 30 days, and this ship static-fired on 1 December, the launch most likely
    falls around 21 December.
    """

    name = "baseline-gap"
    version = "0.1.0"

    # Milestones from most to least advanced. The model uses the most advanced one
    # this campaign has reached.
    ORDER: tuple[Milestone, ...] = (
        Milestone.FULL_STACK,
        Milestone.SHIP_STATIC_FIRE,
        Milestone.BOOSTER_STATIC_FIRE,
        Milestone.SHIP_CRYO,
        Milestone.BOOSTER_CRYO,
    )

    def predict(self, snapshot: CampaignSnapshot) -> ForecastResult:
        """TODO(you): implement this. Suggested steps:

        1. Pick the most advanced milestone in snapshot.milestones (use ORDER).
           None at all? raise NotEnoughHistory.
        2. For every past campaign that also has that milestone, compute
           liftoff - milestone date, in days. Fewer than 2 gaps? raise NotEnoughHistory.
        3. most_likely  = milestone date + median gap
           window_start = milestone date + 10th-percentile gap
           window_end   = milestone date + 90th-percentile gap
           (statistics.median and statistics.quantiles do the maths.)
        4. Never predict the past: move any date earlier than snapshot.as_of to as_of,
           and keep window_start <= most_likely <= window_end.
        5. blockers: each milestone that *every* past campaign had but this one
           hasn't reached yet, e.g. "ship_static_fire".
        6. confidence: start simple (0.5) and later replace it with the coverage
           your backtest measures.
        7. Later: let snapshot.signals pull dates in. A road closure posted for
           12 December is strong evidence.

        tests/test_forecaster_kata.py checks steps 1-5.
        """
        raise NotImplementedError("BaselineGapForecaster.predict is yours to write")
