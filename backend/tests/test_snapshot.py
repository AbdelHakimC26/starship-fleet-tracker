"""The no-peeking rule in snapshot_for (already built, so these tests run today).

extract_milestones isn't written yet, so these tests swap in a stand-in for it: they
check what snapshot_for passes along, not how milestones are worked out.
"""

from datetime import UTC, datetime, timedelta

import pytest

from app.domain.enums import EventType, SignalKind
from app.domain.forecaster import snapshot as snapshot_module
from app.domain.forecaster.snapshot import FlightHistory, snapshot_for
from app.domain.records import EventRecord, SignalRecord

NOW = datetime(2026, 12, 1, tzinfo=UTC)


@pytest.fixture(autouse=True)
def stand_in_milestones(monkeypatch):
    def fake(booster_events, ship_events, as_of):
        seen = [e for e in (*booster_events, *ship_events) if e.occurred_at < as_of]
        return {"events_seen": len(seen)}

    monkeypatch.setattr(snapshot_module, "extract_milestones", fake)


def flight(number: int, liftoff: datetime | None, *event_times: datetime) -> FlightHistory:
    booster = tuple(
        EventRecord(id=i, type=EventType.STATIC_FIRE, occurred_at=t)
        for i, t in enumerate(event_times)
    )
    return FlightHistory(flight_number=number, booster_events=booster, liftoff=liftoff)


def test_only_flights_that_flew_before_as_of_count_as_history():
    flown = flight(14, NOW - timedelta(days=60))
    later = flight(15, NOW + timedelta(days=1))  # in the future at as_of: invisible
    target = flight(16, None)
    snap = snapshot_for(target, [flown, later, target], [], NOW)
    assert [p.flight_number for p in snap.past_campaigns] == [14]


def test_the_target_never_sees_events_from_after_as_of():
    target = flight(16, None, NOW - timedelta(days=2), NOW + timedelta(days=2))
    snap = snapshot_for(target, [target], [], NOW)
    assert snap.milestones == {"events_seen": 1}


def test_signals_count_from_when_they_were_published_not_when_they_start():
    posted_early = SignalRecord(
        SignalKind.ROAD_DELAY,
        "posted early",
        published_at=NOW - timedelta(days=1),
        starts_at=NOW + timedelta(days=3),
    )
    posted_late = SignalRecord(
        SignalKind.ROAD_DELAY,
        "posted later",
        published_at=NOW + timedelta(hours=1),
        starts_at=NOW - timedelta(days=1),
    )
    snap = snapshot_for(flight(16, None), [], [posted_early, posted_late], NOW)
    assert [s.title for s in snap.signals] == ["posted early"]
