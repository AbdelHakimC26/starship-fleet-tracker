"""Kata: the forecaster's core, written down as tests. Yours to make pass.

Every test here is marked @todo. While the code under test raises NotImplementedError,
the test shows as "xfail" (expected failure). Write the code; when a test reports
XPASS, delete its @todo line so it becomes a normal test that guards your work.

A wrong implementation (a failing assert, or any other error) shows up as a normal
FAILED, so "not built yet" and "built wrong" never look the same.
"""

from datetime import UTC, datetime, timedelta

import pytest

from app.domain.enums import EventType, Outcome
from app.domain.forecaster import (
    BaselineGapForecaster,
    CampaignSnapshot,
    FlightHistory,
    ForecastResult,
    Milestone,
    NotEnoughHistory,
    PastCampaign,
    backtest,
    extract_milestones,
)
from app.domain.records import EventRecord

todo = pytest.mark.xfail(raises=NotImplementedError, strict=False, reason="TODO(you)")

DAY = timedelta(days=1)
T0 = datetime(2026, 1, 1, tzinfo=UTC)


def ev(id_: int, kind: EventType, day: float, outcome: Outcome = Outcome.SUCCESS) -> EventRecord:
    return EventRecord(id=id_, type=kind, occurred_at=T0 + day * DAY, outcome=outcome)


# --- extract_milestones ------------------------------------------------------------


@todo
def test_milestones_take_the_latest_matching_event_before_as_of():
    booster = [
        ev(1, EventType.CRYO_TEST, 0),
        ev(2, EventType.STATIC_FIRE, 5),
        ev(3, EventType.STATIC_FIRE, 9),
    ]
    ship = [ev(4, EventType.STATIC_FIRE, 7), ev(5, EventType.STACKED, 12)]
    found = extract_milestones(booster, ship, as_of=T0 + 10 * DAY)
    assert found == {
        Milestone.BOOSTER_CRYO: T0,
        Milestone.BOOSTER_STATIC_FIRE: T0 + 9 * DAY,
        Milestone.SHIP_STATIC_FIRE: T0 + 7 * DAY,
    }  # the STACKED on day 12 comes after as_of, so it is invisible


@todo
def test_milestones_ignore_the_previous_campaign_of_a_reflown_booster():
    booster = [
        ev(1, EventType.STATIC_FIRE, 0),  # first campaign
        ev(2, EventType.LAUNCH, 10),
        ev(3, EventType.CRYO_TEST, 20),  # the second campaign starts after that launch
    ]
    assert extract_milestones(booster, [], as_of=T0 + 30 * DAY) == {
        Milestone.BOOSTER_CRYO: T0 + 20 * DAY
    }


@todo
def test_aborted_events_do_not_count():
    ship = [ev(1, EventType.STATIC_FIRE, 3, Outcome.ABORTED)]
    assert extract_milestones([], ship, as_of=T0 + 10 * DAY) == {}


# --- BaselineGapForecaster ---------------------------------------------------------

M = T0  # in these tests, this campaign's ship static fire happened at T0


def past(number: int, gap_days: float, milestones=(Milestone.SHIP_STATIC_FIRE,)) -> PastCampaign:
    """A past flight whose milestones all happened `gap_days` before its liftoff."""
    liftoff = T0 - 100 * DAY + number * DAY
    return PastCampaign(number, liftoff, {m: liftoff - gap_days * DAY for m in milestones})


def snapshot(as_of, milestones=None, history=()) -> CampaignSnapshot:
    return CampaignSnapshot(
        flight_number=16,
        as_of=as_of,
        milestones={Milestone.SHIP_STATIC_FIRE: M} if milestones is None else milestones,
        past_campaigns=tuple(history),
    )


@todo
def test_baseline_predicts_the_median_gap():
    history = [past(1, 10), past(2, 20), past(3, 30)]
    result = BaselineGapForecaster().predict(snapshot(M + DAY, history=history))
    assert result.most_likely == M + 20 * DAY
    assert result.window_start <= result.most_likely <= result.window_end
    assert result.window_start < result.window_end


@todo
def test_baseline_never_predicts_the_past():
    history = [past(1, 10), past(2, 20), past(3, 30)]
    as_of = M + 25 * DAY  # later than the median gap: the launch is overdue
    result = BaselineGapForecaster().predict(snapshot(as_of, history=history))
    assert as_of <= result.window_start <= result.most_likely <= result.window_end


@todo
def test_baseline_names_the_missing_milestones():
    everything = (Milestone.BOOSTER_STATIC_FIRE, Milestone.SHIP_STATIC_FIRE, Milestone.FULL_STACK)
    history = [past(1, 10, everything), past(2, 20, everything)]
    snap = snapshot(M + DAY, milestones={Milestone.BOOSTER_STATIC_FIRE: M}, history=history)
    result = BaselineGapForecaster().predict(snap)
    assert {str(b) for b in result.blockers} == {"ship_static_fire", "full_stack"}


@todo
def test_baseline_refuses_without_enough_history():
    with pytest.raises(NotEnoughHistory):  # only one past gap to learn from
        BaselineGapForecaster().predict(snapshot(M + DAY, history=[past(1, 10)]))
    with pytest.raises(NotEnoughHistory):  # this campaign has no milestone yet
        BaselineGapForecaster().predict(
            snapshot(M + DAY, milestones={}, history=[past(1, 10), past(2, 20)])
        )


# --- backtest ----------------------------------------------------------------------


class FixedLead:
    """A stand-in model: always says "launch in 5 days, give or take 3"."""

    name = "fixed-lead"
    version = "test"

    def predict(self, snap: CampaignSnapshot) -> ForecastResult:
        guess = snap.as_of + 5 * DAY
        return ForecastResult(guess - 3 * DAY, guess, guess + 3 * DAY, confidence=0.5)


class Refuses:
    name = "refuses"
    version = "test"

    def predict(self, snap: CampaignSnapshot) -> ForecastResult:
        raise NotEnoughHistory("no data")


@todo
def test_backtest_scores_errors_and_coverage():
    liftoff = T0 + 50 * DAY
    flights = [FlightHistory(1, liftoff=liftoff), FlightHistory(2)]  # flight 2 never flew
    report = backtest(FixedLead(), flights, days_before=(5, 10))
    rows = {row.days_before: row for row in report.rows}
    assert rows[5].error_days == 0 and rows[5].inside_window
    assert rows[10].error_days == -5 and not rows[10].inside_window
    assert report.mean_abs_error_days == 2.5
    assert report.coverage == 0.5
    assert report.skipped == 0


@todo
def test_backtest_counts_refusals_as_skipped():
    report = backtest(Refuses(), [FlightHistory(1, liftoff=T0)], days_before=(1, 2, 3))
    assert report.skipped == 3 and not report.rows
    assert report.mean_abs_error_days is None and report.coverage is None
