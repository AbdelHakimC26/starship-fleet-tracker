"""Raw vehicle events -> campaign milestones.                         TODO(you)"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from ..records import EventRecord
from .types import Milestone


def extract_milestones(
    booster_events: Sequence[EventRecord],
    ship_events: Sequence[EventRecord],
    as_of: datetime,
) -> dict[Milestone, datetime]:
    """When did this campaign reach each milestone, as known just before `as_of`?

    TODO(you): implement this. The rules:

    1. Only use events that happened strictly before `as_of`.
    2. A campaign starts after the vehicle's most recent LAUNCH before `as_of`.
       A reflown booster still has the tests of its previous campaign in its
       history: ignore those. (Apply this to the booster and the ship separately.)
    3. Skip events whose outcome is ABORTED: an aborted static fire didn't happen.
    4. For each milestone take the most recent matching event:
           BOOSTER_CRYO          latest booster CRYO_TEST
           BOOSTER_STATIC_FIRE   latest booster STATIC_FIRE
           SHIP_CRYO             latest ship CRYO_TEST
           SHIP_STATIC_FIRE      latest ship STATIC_FIRE
           FULL_STACK            latest STACKED, in either list
    5. Leave out any milestone that hasn't happened yet.

    tests/test_forecaster_kata.py has tests for these rules. They report "xfail"
    while this raises NotImplementedError; delete a test's @todo marker once it passes.
    """
    raise NotImplementedError("extract_milestones is yours to write: see its docstring")
