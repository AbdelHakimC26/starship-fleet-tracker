"""Announced "no earlier than" dates from Launch Library 2.               TODO(you)

Launch Library 2 (The Space Devs) is a free launch database with a JSON API; many
launch apps use it. Its free tier is rate-limited, and while developing you can use
the development server (lldev.thespacedevs.com), which has older data and looser
limits. Check thespacedevs.com for the current API version and terms.

Careful: a date there can be a placeholder (e.g. the last day of the year) rather
than a real target. Store it as a NET_DATE signal and keep its status/precision in
`raw`, so the forecaster can ignore placeholders.
"""

from __future__ import annotations

from ..base import USER_AGENT, RawSignal  # noqa: F401

BASE_URL = "https://ll.thespacedevs.com/2.3.0"  # TODO(you): confirm the current version


class LaunchLibraryCollector:
    name = "launch_library"

    def collect(self) -> list[RawSignal]:
        """TODO(you): fetch upcoming Starship launches, one NET_DATE signal per launch."""
        raise NotImplementedError("LaunchLibraryCollector.collect is yours to write")
