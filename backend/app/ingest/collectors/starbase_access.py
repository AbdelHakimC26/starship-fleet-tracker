"""Road delays and beach closures around Starbase.                     TODO(you)

Where to look (check both, they change):
  - the City of Starbase website, "Beach & Road Access" page (starbase.texas.gov):
    beach closure status and "Road Delay" windows with dates and times
  - Cameron County, which has also posted closure orders for State Highway 4 and
    Boca Chica Beach

Why it matters: closures are posted a day or two ahead and usually come with backup
dates, so they're one of the strongest short-range hints that a launch, or a big
test like a static fire, is near.
"""

from __future__ import annotations

from ...domain.enums import SignalKind  # noqa: F401  (you'll use these)
from ..base import USER_AGENT, RawSignal  # noqa: F401

PAGE_URL = "https://www.starbase.texas.gov/"  # TODO(you): the exact Beach & Road Access URL


class StarbaseAccessCollector:
    name = "starbase_access"

    def collect(self) -> list[RawSignal]:
        """TODO(you):
        1. Fetch PAGE_URL with httpx, sending USER_AGENT.
        2. Parse each listed window into a RawSignal: ROAD_DELAY or BEACH_CLOSURE,
           starts_at / ends_at in UTC (the page shows local Texas time!).
        3. external_id: something stable, e.g. f"{kind}:{starts_at.isoformat()}".
        4. Save fixtures of the real HTML under tests/fixtures/ and test the parser
           against them, so a layout change breaks a test, not your data.
        """
        raise NotImplementedError("StarbaseAccessCollector.collect is yours to write")
