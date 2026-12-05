# Architecture

This is how the app fits together. I'm rebuilding the backend step by step right now (see the [roadmap](ROADMAP.md)), so not everything in here is in the code yet, but this is what I'm building towards.

## The four rules everything follows

1. **Events are the truth.** The app stores what happened (a static fire, a rollout, a catch) and works out a vehicle's status, location and counts from those events every single time, nobody types them in. If a wrong event gets fixed, everything built on top of it fixes itself.
2. **No source, no event.** Every event links to at least one source, like a stream with the exact second, a notice or an article. The API refuses an event without one. That's what makes the data checkable, instead of a tracker you just have to trust.
3. **Only show what we know.** Every timestamp is a best estimate (that decides the order) plus a precision (that decides what gets shown). A launch known to the minute shows the minute, a catch that's only known to the day shows the day.
4. **The forecaster never peeks.** A forecast "as of" some moment can only use events from before that moment and notices that were *published* before it. One function, `snapshot_for`, takes care of that for both live forecasts and backtests, so the accuracy I publish is honest.

## System

```mermaid
flowchart LR
    subgraph Clients
        W["Web app<br/>React + Vite"]
        M["Android app<br/>Capacitor"]
        A["Admin form"]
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
    M -->|"GET /api/..."| R
    A -->|"POST /api/events + sources"| R
    Ingest -->|signals| DB
```

## Backend layers

Every layer only uses the layers below it.

| Layer | Folder | What it does | What it knows about |
|---|---|---|---|
| HTTP | `app/api/` | reads the request, calls a service, shapes the response | schemas, services |
| Contracts | `app/schemas/` | exactly what goes in and out as JSON (Pydantic) | models, domain |
| Use cases | `app/services/` | loads from the database, calls the domain, saves the results | models, domain |
| Storage | `app/models/` | the database tables (SQLAlchemy 2) | domain enums |
| Logic | `app/domain/` | lifecycle and forecaster, plain records in and plain results out | nothing else |

The domain doesn't touch the database or HTTP at all, so testing it is just a few records made by hand and a function call. That's also where the interesting logic lives.

## One request from start to end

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
    E["Events before as_of"] --> X["extract_milestones"]
    P["Flights that flew before as_of"] --> X
    G["Signals published before as_of"] --> N
    X --> N["CampaignSnapshot<br/>(snapshot_for)"]
    N --> F["Forecaster.predict<br/>(baseline first)"]
    F --> R["Window, most likely date,<br/>confidence, blockers"]
    R --> T[("forecasts table<br/>kept forever")]
    T --> B["backtest"]
    B --> Acc["Published accuracy:<br/>error in days, coverage"]
```

Any model with a `name`, a `version` and `predict(snapshot)` counts as a `Forecaster`, so models can be swapped and compared without touching anything else. The plan is to start with a baseline (the typical time from a milestone to liftoff), backtest it and then try to beat it.

## Collectors

Collectors are small classes with one method, `collect() -> list[RawSignal]`. `store_signals` filters out duplicates using `(collector, external_id)` and updates the ones that changed, like a closure that got canceled. You can run one by hand with `python -m app.ingest.run <name>`, later on they'll run on a schedule.

## The app

The screens follow the final (v3) design. The plan for `web/src/`:

```
web/src/
  app/       router and the app shell (tab bar: Fleet, Flights, Calls, Map, You)
  api/       types that match the backend, a fetch client, one hook per request
  domain/    labels, the stack meter rules, date formatting
```

Data fetching goes through TanStack Query, which handles caching and the loading and error states. Styling is plain CSS modules on top of design tokens, so no styling framework.

## Decisions, and when I'd change them

| Now | Why | Change it when |
|---|---|---|
| SQLite | no setup, just one file | there's more than one writer or it gets deployed, then it's Postgres |
| `create_all` and reseeding | the schema still changes every week | there's real data I can't throw away, then Alembic migrations |
| Deriving the state on every read | always correct and simple | there are thousands of vehicles, then a projection table that refreshes on every new event |
| One admin token | I'm the only one adding data | someone else edits too, then real accounts |
| Capacitor for Android | the React app runs as it is, no rewrite needed | I need something only native code can do, like home screen widgets |
| TypeScript types written by hand | the API is small and easy to read | the API grows, then they get generated from `/openapi.json` |
