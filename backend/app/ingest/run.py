"""Run a collector from the command line.

python -m app.ingest.run starbase_access            collect and store
python -m app.ingest.run starbase_access --dry-run  collect and print only
"""

from __future__ import annotations

import argparse
from collections.abc import Callable

from ..db import SessionLocal, init_db
from .base import Collector
from .collectors.airspace import AirspaceCollector
from .collectors.launch_library import LaunchLibraryCollector
from .collectors.maritime import MaritimeCollector
from .collectors.starbase_access import StarbaseAccessCollector
from .store import store_signals

COLLECTORS: dict[str, Callable[[], Collector]] = {
    "starbase_access": StarbaseAccessCollector,
    "launch_library": LaunchLibraryCollector,
    "airspace": AirspaceCollector,
    "maritime": MaritimeCollector,
}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collector", choices=sorted(COLLECTORS))
    parser.add_argument("--dry-run", action="store_true", help="print, don't store")
    args = parser.parse_args(argv)

    collector = COLLECTORS[args.collector]()
    signals = collector.collect()
    if args.dry_run:
        for signal in signals:
            print(f"{signal.kind:<14} {signal.published_at:%Y-%m-%d %H:%M}  {signal.title}")
        print(f"{len(signals)} signal(s), nothing stored (dry run)")
        return

    init_db()
    with SessionLocal() as session:
        result = store_signals(session, collector.name, signals)
    print(
        f"{collector.name}: {result.added} added, {result.updated} updated, "
        f"{result.unchanged} unchanged"
    )


if __name__ == "__main__":
    main()
