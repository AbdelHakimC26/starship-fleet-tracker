"""FAA airspace restrictions over the launch areas.                     TODO(you)

Before a launch the FAA publishes temporary flight restrictions (TFRs) and hazard
areas. Their times line up closely with the planned launch window, so they're a
strong signal a few days out. Start from the FAA's public TFR listings and filter
for the Starbase / Kennedy Space Center areas.
"""

from __future__ import annotations

from ..base import USER_AGENT, RawSignal  # noqa: F401


class AirspaceCollector:
    name = "airspace"

    def collect(self) -> list[RawSignal]:
        """TODO(you): one AIRSPACE signal per restriction near a Starship launch site."""
        raise NotImplementedError("AirspaceCollector.collect is yours to write")
