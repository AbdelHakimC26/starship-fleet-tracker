"""Every fixed list of values the app knows about, in one place.

They are StrEnums, so each member *is* a string ("static_fire"): it goes into JSON,
the database and URLs unchanged.
"""

from enum import StrEnum


class VehicleKind(StrEnum):
    BOOSTER = "booster"  # Super Heavy
    SHIP = "ship"  # Starship upper stage


class VehicleStatus(StrEnum):
    """Where a vehicle is in its life. Always derived from its events, never typed in."""

    UNKNOWN = "unknown"  # no events recorded yet
    IN_PRODUCTION = "in_production"  # sections being built and stacked in a bay
    TESTING = "testing"  # cryo tests, static fires, moves between test sites
    ON_PAD = "on_pad"  # stacked on the launch mount for its flight
    FLOWN = "flown"  # launched; how it ended hasn't been recorded yet
    RECOVERED = "recovered"  # flew and came back (caught): could fly again
    EXPENDED = "expended"  # flew and was not recovered (splashdown)
    LOST = "lost"  # destroyed unexpectedly, in flight or on the ground
    RETIRED = "retired"  # intact, but will not fly again (display, test article)
    SCRAPPED = "scrapped"


class EventType(StrEnum):
    """Things that happen to a vehicle. A timeline is a list of these."""

    # production
    SPOTTED = "spotted"  # first sighting of the vehicle or one of its sections
    STACKING_COMPLETE = "stacking_complete"  # all sections stacked in the bay
    # testing
    ROLLOUT = "rollout"  # leaves the bay, to a test site or a pad
    ROLLBACK = "rollback"  # returns to the bay
    CRYO_TEST = "cryo_test"  # tanks proof-tested with cryogenic liquid
    SPIN_PRIME = "spin_prime"  # engines spun up without ignition
    STATIC_FIRE = "static_fire"  # engines lit while held down
    # flight
    STACKED = "stacked"  # ship lifted onto the booster on the launch mount
    DESTACKED = "destacked"
    LAUNCH = "launch"
    CATCH = "catch"  # caught by the tower
    SPLASHDOWN = "splashdown"  # came down in water (planned or not)
    LOST = "lost"  # destroyed, in flight or during a test
    # end of life
    RETIRED = "retired"
    SCRAPPED = "scrapped"
    # anything else worth keeping on the timeline
    NOTE = "note"


class TimePrecision(StrEnum):
    """How exactly we know when an event happened. A UI never shows more than this.

    The stored timestamp is our best estimate (it decides the order of events);
    the precision is what we can honestly claim (it decides how the time is shown).
    """

    SECOND = "second"
    MINUTE = "minute"
    HOUR = "hour"
    DAY = "day"
    MONTH = "month"


class Outcome(StrEnum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILURE = "failure"
    ABORTED = "aborted"  # started but called off (e.g. a static fire aborted at T-0)
    UNKNOWN = "unknown"


class FlightStatus(StrEnum):
    PLANNED = "planned"
    FLOWN = "flown"


class LocationKind(StrEnum):
    PRODUCTION = "production"
    TEST = "test"
    LAUNCH = "launch"
    STORAGE = "storage"
    OTHER = "other"


class SourceKind(StrEnum):
    """Where a fact comes from. Every event needs at least one source."""

    OFFICIAL = "official"  # SpaceX, the FAA, a government page
    NOTICE = "notice"  # road/beach closure, airspace or maritime notice
    STREAM = "stream"  # a livestream (media_offset_s marks the moment)
    PHOTO = "photo"
    ARTICLE = "article"
    DATABASE = "database"  # another tracker or dataset
    SOCIAL = "social"


class SignalKind(StrEnum):
    """Outside hints that a launch (or a big test) is coming: forecaster input."""

    ROAD_DELAY = "road_delay"
    BEACH_CLOSURE = "beach_closure"
    AIRSPACE = "airspace"  # FAA temporary flight restrictions, hazard areas
    MARITIME = "maritime"  # Coast Guard safety zones, notices to mariners
    LICENSE = "license"  # FAA launch licence issued or modified
    NET_DATE = "net_date"  # an announced "no earlier than" date
    OTHER = "other"


class SignalStatus(StrEnum):
    ACTIVE = "active"
    CANCELED = "canceled"
    EXPIRED = "expired"
