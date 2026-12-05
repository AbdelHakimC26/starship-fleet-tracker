# Data model

This is the model I'm building towards. While rebuilding I go through it table by table, so things can still change.

```mermaid
erDiagram
    VEHICLE ||--o{ EVENT_VEHICLE : "takes part in"
    EVENT ||--|{ EVENT_VEHICLE : involves
    EVENT ||--|{ EVENT_SOURCE : "backed by"
    SOURCE ||--o{ EVENT_SOURCE : backs
    LOCATION |o--o{ EVENT : "happened at"
    FLIGHT |o--o{ EVENT : "part of"
    VEHICLE |o--o{ FLIGHT : "flies as booster or ship"
    LOCATION |o--o{ FLIGHT : "launch pad"
    FLIGHT |o--o{ SIGNAL : "hinted at by"
    FLIGHT ||--o{ FORECAST : "forecast for"

    VEHICLE {
        int id PK
        string serial UK "B23, S43"
        enum kind "booster or ship"
        string version "V1, V2, V3"
        json aliases "Booster 23"
        text notes
    }
    EVENT {
        int id PK
        enum type "static_fire, launch, catch..."
        datetime occurred_at "best estimate, UTC"
        enum precision "second to month"
        enum outcome "success, failure, aborted..."
        string summary
        json details "engines: 33"
        int location_id FK
        int flight_id FK
    }
    EVENT_VEHICLE {
        int event_id PK
        int vehicle_id PK
    }
    SOURCE {
        int id PK
        string url UK
        enum kind "stream, notice, article..."
        string publisher
        string title
    }
    EVENT_SOURCE {
        int event_id PK
        int source_id PK
        int media_offset_s "second in a stream"
        string note
    }
    LOCATION {
        int id PK
        string code UK "MASSEYS, PAD2"
        string name
        string site "starbase, florida"
        enum kind "production, test, launch..."
        float map_x "schematic map"
        float map_y
    }
    FLIGHT {
        int id PK
        int number UK "16"
        int booster_id FK
        int ship_id FK
        int pad_id FK
        datetime net "announced, if any"
        text notes
    }
    SIGNAL {
        int id PK
        enum kind "road_delay, airspace..."
        string collector
        string external_id "dedupe key"
        datetime published_at "when posted"
        datetime starts_at
        datetime ends_at
        enum status "active, canceled"
        json raw "what the source said"
    }
    FORECAST {
        int id PK
        int flight_id FK
        string model
        datetime as_of "saw nothing later"
        datetime window_start
        datetime most_likely
        datetime window_end
        float confidence
        json blockers
    }
```

What's *not* stored, on purpose: a vehicle's status, location and counts, and a flight's liftoff time and status. All of that comes from the events (see the rules in [ARCHITECTURE.md](ARCHITECTURE.md)).

## Vehicle lifecycle

The lifecycle code replays a vehicle's events in time order and every event type moves the status like below, a `note` doesn't change anything. Anything that comes after a final status (expended, lost, scrapped) gets ignored and flagged as a data warning.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> unknown
    unknown --> in_production: spotted
    in_production --> testing: rollout, cryo test
    testing --> testing: cryo test, static fire, rollback
    testing --> on_pad: stacked
    on_pad --> testing: destacked
    on_pad --> flown: launch
    flown --> recovered: catch
    flown --> expended: splashdown
    flown --> lost: lost
    testing --> lost: lost in a test
    recovered --> testing: tested again for reflight
    recovered --> retired: retired
    retired --> scrapped: scrapped
    expended --> [*]
    lost --> [*]
    scrapped --> [*]
```

## Notes on some fields

- **`occurred_at` + `precision`.** If only the day of a catch is known, I store a best estimate of the moment (so it still sorts after the launch) with `precision = "day"`, and the app only shows the day.
- **Signals: `published_at` vs `starts_at`.** A road closure posted on Monday for Thursday has published_at Monday and starts_at Thursday, the forecaster can use it from Monday on.
- **Serials** are stored one way only (`B23`, `S43`), but lookups also accept `b23`, `Booster 23` or `B14-2` (a booster's second flight is still `B14`).
- **Map coordinates** are for my own schematic site map (0–1000 × 0–600), not GPS.
