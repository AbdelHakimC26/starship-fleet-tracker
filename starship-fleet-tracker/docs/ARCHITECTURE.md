# Architecture

## The four rules everything follows

1. **Events are the truth.** The app stores *what happened* (a static fire, a rollout, a
   catch). A vehicle's status, location and counts are worked out from its events every
   time, never typed in. Fix a wrong event and everything built on it fixes itself.
2. **No source, no event.** Every event links to at least one source (a stream with the
   exact second, a notice, an article). The API refuses an event without one. This is what
   makes the data citable, and what sets it apart from trackers you have to take on trust.
3. **Show only what we know.** Each timestamp is a best estimate (it decides order) plus a
   precision (it decides display). A launch known to the minute shows the minute; a catch
   known to the day shows the day.
4. **The forecaster never peeks.** A forecast "as of" a moment may only use events from
   before that moment and notices *published* before it. One function, `snapshot_for`,
   enforces this for both live forecasts and backtests, so the accuracy we publish is honest.

## System

```mermaid
flowchart LR
    subgraph Clients
        W["Web app<br/>React + Vite, installable PWA"]
        M["Native mobile app<br/>(later: Expo)"]
        A["Admin form<br/>(you, phase 1)"]
    end
    subgraph Backend["FastAPI backend"]
        R["api/<br/>routes"] --> S["services/<br/>use cases"]
        S --> D["domain/<br/>lifecycle, forecaster<br/>(pure Python)"]
        S --> O["models/<br/>SQLAlchemy"]
    end
    O --> DB[("SQLite<br/>(Postgres later)")]
    subgraph Ingest["ingest/ collectors"]
        C1["Starbase road + beach access"]
        C2["Launch Library 2 NET dates"]
        C3["FAA airspace"]
        C4["Maritime notices"]
    end
    W -->|"GET /api/..."| R
    M -.-> R
    A -->|"POST /api/events + sources"| R
    Ingest -->|signals| DB
```

## Layers (backend)

Each layer only imports the layers below it.

| Layer | Folder | Job | Knows about |
|---|---|---|---|
| HTTP | `app/api/` | parse requests, call a service, shape the response | schemas, services |
| Contracts | `app/schemas/` | exactly what goes in and out as JSON (Pydantic) | models, domain |
| Use cases | `app/services/` | load from the database, call the domain, save results | models, domain |
| Storage | `app/models/` | database tables (SQLAlchemy 2) | domain enums |
| Logic | `app/domain/` | lifecycle, forecaster: plain records in, plain results out | nothing else |

The domain has no database and no HTTP, so its tests are a few hand-made records and a
function call. That's where the interesting code (and your TODOs) live.

## One request, end to end

```mermaid
sequenceDiagram
    participant UI as Web app
    participant API as routes/vehicles.py
    participant SV as services/vehicles.py
    participant DB as SQLite
    participant LC as domain/lifecycle.py
    UI->>API: GET /api/vehicles/S43
    API->>SV: get_vehicle(session, "S43")
    SV->>DB: the vehicle and all its events
    SV->>LC: derive_state(event records)
    LC-->>SV: status, location, counts, warnings
    SV-->>API: (vehicle, state)
    API-->>UI: VehicleDetailOut as JSON
```

## The forecaster

```mermaid
flowchart LR
    E["Events before as_of"] --> X["extract_milestones<br/>TODO(you)"]
    P["Flights that flew before as_of"] --> X
    G["Signals published before as_of"] --> N
    X --> N["CampaignSnapshot<br/>(snapshot_for)"]
    N --> F["Forecaster.predict<br/>baseline: TODO(you)"]
    F --> R["Window, most likely date,<br/>confidence, blockers"]
    R --> T[("forecasts table<br/>kept forever")]
    T --> B["backtest<br/>TODO(you)"]
    B --> Acc["Published accuracy:<br/>error in days, coverage"]
```

Any model that has `name`, `version` and `predict(snapshot)` is a `Forecaster`, so models
can be swapped and compared without touching anything else. Start with the baseline
(typical milestone-to-liftoff gaps), backtest it, then try to beat it.

## Ingest

Collectors are small classes with one method, `collect() -> list[RawSignal]`.
`store_signals` de-duplicates them on `(collector, external_id)` and updates changed ones
(a closure that got cancelled). Run one by hand with `python -m app.ingest.run <name>`;
later, put them on a schedule.

## Web app

```
web/src/
  app/         router, the shell (top bar on desktop, tab bar on phones)
  api/         types mirroring the backend schemas, a fetch client, one hook per read
  domain/      labels, lanes, the stack meter rules, date formatting
  design/      tokens.css (every colour, font and size) and global styles
  components/  StatusPill, StackMeter, VehicleCard, Timeline, ForecastBand, ...
  features/    one folder per page: fleet, vehicle, flights, starbase, admin
```

Data fetching goes through TanStack Query (caching, loading and error states). Styling
is plain CSS modules on top of the design tokens, so there's no styling framework to learn.

## Decisions, and when to revisit them

| Now | Why | Revisit when |
|---|---|---|
| SQLite | zero setup, one file | more than one writer, or you deploy: move to Postgres |
| `create_all` + reseed | the schema still changes weekly | real data you can't throw away: add Alembic migrations |
| Derive state on every read | always correct, simple | thousands of vehicles: store a projection table, refresh on each new event |
| One admin token | you are the only editor | anyone else edits: real accounts |
| Web first, as an installable PWA | one codebase, works on Android today | you need native push or widgets: add an Expo app on the same API |
| Hand-written TypeScript types | small API, easy to read | the API grows: generate them from `/openapi.json` |
