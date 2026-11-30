"""Maritime hazard notices and Coast Guard safety zones.                 TODO(you)

Launches close areas at sea (where boosters and ships come down) and the Coast Guard
publishes safety zones and notices to mariners for them. Like airspace notices,
their windows match the planned launch time.
"""

from __future__ import annotations

from ..base import USER_AGENT, RawSignal  # noqa: F401


class MaritimeCollector:
    name = "maritime"

    def collect(self) -> list[RawSignal]:
        """TODO(you): one MARITIME signal per hazard area tied to a Starship launch."""
        raise NotImplementedError("MaritimeCollector.collect is yours to write")
