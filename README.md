# Starship Fleet Tracker (working title)

Every Super Heavy booster and Starship tracked by its serial number, where it is, what it's done, how we know that and when the next flight is most likely going to launch.

**Status:** work in progress. Right now I'm rebuilding the backend from scratch, step by step, so there isn't much to run yet. After that comes the app itself, first on the web and then on Android. The plan is to have v1.0 on Google Play in summer 2027.

## Why I'm building this

Most launch trackers basically answer one question, what's launching next. I wanted something that follows the actual hardware instead, every vehicle from the moment it's first spotted, through its cryo tests, static fires and flight, all the way to what happened to it in the end. There are three things this app should do better than the rest:

1. **Every fact has a source.** Every event links to where it came from, for a livestream even down to the exact second. No source means no event.
2. **A launch forecast that shows how good it actually is.** Not a placeholder date but a window, like "most likely 14 Dec, somewhere between 6 Dec and 2 Jan", based on how long past campaigns took and on road closures and airspace notices, with its measured accuracy right next to it.
3. **Status is worked out, never typed in.** The app replays a vehicle's events to get its status, location and history, so the board can never disagree with the timeline.

How it all fits together: [architecture](docs/ARCHITECTURE.md), [data model](docs/DATA_MODEL.md) and the [roadmap](docs/ROADMAP.md).

## Stack

| Part | Tech |
|---|---|
| Backend | Python 3.12+, FastAPI, Pydantic 2, SQLAlchemy 2, SQLite for now and Postgres later |
| App | React, TypeScript, Vite, TanStack Query, React Router, Capacitor for Android |
| Checks | pytest, ruff, TypeScript, GitHub Actions |

## Running it

Nothing to run yet, I'm building the backend from the ground up first. As soon as there's something that runs I'll put the steps here.

## Data

The development data is a partial snapshot from late November 2026 and every event in it has a source. If you use it for anything, check the entries against their sources first. The app links to articles, streams and photos, it never copies them.

Launch data is going to come from [The Space Devs](https://thespacedevs.com) (Launch Library 2 and the Spaceflight News API) once the collectors are running, big thanks to them for that.

## Licence

The code is MIT, see [LICENSE](LICENSE). The name, logo, icon and artwork aren't covered by it, see [LICENSE-ASSETS](LICENSE-ASSETS).

Unofficial fan project, not affiliated with or endorsed by SpaceX.
