"""The lifecycle state machine: status is derived from events, never stored."""

from datetime import UTC, datetime, timedelta

import pytest

from app.domain.enums import EventType, VehicleStatus
from app.domain.lifecycle import derive_state
from app.domain.records import EventRecord
from app.domain.serials import normalize_serial, serial_sort_key

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def events(*steps: tuple[EventType, str | None]) -> list[EventRecord]:
    """Build one event per day from (type, location) pairs."""
    return [
        EventRecord(id=i, type=kind, occurred_at=T0 + timedelta(days=i), location_code=where)
        for i, (kind, where) in enumerate(steps, start=1)
    ]


def test_no_events_means_unknown():
    state = derive_state([])
    assert state.status is VehicleStatus.UNKNOWN
    assert state.last_event is None and state.first_seen_at is None


def test_a_typical_booster_life():
    history = events(
        (EventType.SPOTTED, "MB1"),
        (EventType.ROLLOUT, "MASSEYS"),
        (EventType.CRYO_TEST, "MASSEYS"),
        (EventType.ROLLBACK, "MB1"),
        (EventType.ROLLOUT, "PAD2"),
        (EventType.STATIC_FIRE, "PAD2"),
        (EventType.STACKED, "PAD2"),
    )
    state = derive_state(history)
    assert state.status is VehicleStatus.ON_PAD
    assert state.location_code == "PAD2"
    assert (state.cryo_tests, state.static_fires, state.flights) == (1, 1, 0)
    assert state.first_seen_at == T0 + timedelta(days=1)


def test_launch_takes_the_vehicle_off_site_and_a_catch_brings_it_back():
    state = derive_state(events((EventType.LAUNCH, "PAD2")))
    assert state.status is VehicleStatus.FLOWN and state.location_code is None

    state = derive_state(events((EventType.LAUNCH, "PAD2"), (EventType.CATCH, "PAD2")))
    assert state.status is VehicleStatus.RECOVERED and state.location_code == "PAD2"


def test_a_recovered_booster_can_go_round_again():
    history = events(
        (EventType.LAUNCH, "PAD1"),
        (EventType.CATCH, "PAD1"),
        (EventType.STATIC_FIRE, "PAD1"),
        (EventType.LAUNCH, "PAD1"),
    )
    state = derive_state(history)
    assert state.status is VehicleStatus.FLOWN
    assert state.flights == 2


def test_events_are_replayed_in_time_order_not_list_order():
    history = events((EventType.LAUNCH, "PAD1"), (EventType.SPLASHDOWN, None))
    assert derive_state(reversed(history)).status is VehicleStatus.EXPENDED


def test_anything_after_a_final_status_is_flagged_and_ignored():
    history = events(
        (EventType.LAUNCH, "PAD1"),
        (EventType.LOST, None),
        (EventType.STATIC_FIRE, "PAD1"),  # impossible: a data-entry mistake
        (EventType.NOTE, None),  # notes are always fine
    )
    state = derive_state(history)
    assert state.status is VehicleStatus.LOST
    assert state.static_fires == 0
    assert len(state.warnings) == 1 and "static_fire" in state.warnings[0]


@pytest.mark.parametrize(
    ("typed", "canonical"),
    [
        ("B22", "B22"),
        ("b22", "B22"),
        ("Booster 22", "B22"),
        ("B-07", "B7"),
        ("ship 43", "S43"),
        ("S42", "S42"),
        ("B14-2", "B14"),
    ],
)
def test_serials_are_normalised(typed, canonical):
    assert normalize_serial(typed) == canonical


def test_serials_sort_numerically():
    assert sorted(["B10", "S3", "B9", "B100"], key=serial_sort_key) == ["B9", "B10", "B100", "S3"]


def test_nonsense_serial_is_rejected():
    with pytest.raises(ValueError):
        normalize_serial("Falcon 9")
