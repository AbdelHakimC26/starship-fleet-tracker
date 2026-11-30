"""The HTTP API, end to end, against the dev seed."""

EXAMPLE_SOURCE = {"url": "https://example.com/stream", "kind": "stream", "media_offset_s": 120}


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_fleet_board_lists_every_vehicle_in_serial_order(client):
    vehicles = client.get("/api/vehicles").json()
    serials = [v["serial"] for v in vehicles]
    assert serials[:3] == ["B12", "B13", "B14"]
    assert len(serials) == 20


def test_fleet_board_filters(client):
    ships = client.get("/api/vehicles", params={"kind": "ship"}).json()
    assert ships and all(v["kind"] == "ship" for v in ships)
    lost = client.get("/api/vehicles", params={"status": "lost"}).json()
    assert {v["serial"] for v in lost} >= {"B22", "S33"}


def test_vehicle_status_is_derived_from_its_events(client):
    s42 = client.get("/api/vehicles/S42").json()
    assert s42["status"] == "recovered"
    assert s42["last_event"]["type"] == "catch"


def test_vehicle_lookup_accepts_loose_serials(client):
    assert client.get("/api/vehicles/booster%2023").json()["serial"] == "B23"


def test_unknown_vehicle_is_404(client):
    assert client.get("/api/vehicles/B999").status_code == 404


def test_timeline_is_oldest_first_and_every_event_has_a_source(client):
    timeline = client.get("/api/vehicles/B14/timeline").json()
    assert [e["type"] for e in timeline] == ["launch", "catch", "launch"]
    assert all(e["sources"] for e in timeline)


def test_flights_take_liftoff_from_their_launch_event(client):
    flight = client.get("/api/flights/15").json()
    assert flight["status"] == "flown"
    assert flight["liftoff_at"].startswith("2026-11-13T22:47")
    assert client.get("/api/flights/16").json()["status"] == "planned"


def test_recording_an_event_needs_the_admin_token(client):
    body = {
        "type": "cryo_test",
        "occurred_at": "2026-12-01T10:00:00Z",
        "vehicles": ["S43"],
        "summary": "Cryo test",
        "sources": [EXAMPLE_SOURCE],
    }
    assert client.post("/api/events", json=body).status_code == 401


def test_recording_an_event_updates_the_derived_status(client, admin):
    body = {
        "type": "static_fire",
        "occurred_at": "2026-12-01T21:14:00Z",
        "precision": "minute",
        "vehicles": ["S43"],
        "location": "MASSEYS",
        "outcome": "success",
        "summary": "Test event",
        "details": {"engines": 6},
        "sources": [EXAMPLE_SOURCE],
    }
    created = client.post("/api/events", json=body, headers=admin)
    assert created.status_code == 201, created.text
    assert created.json()["sources"][0]["media_offset_s"] == 120

    s43 = client.get("/api/vehicles/S43").json()
    assert (s43["status"], s43["location"], s43["static_fires"]) == ("testing", "MASSEYS", 1)


def test_an_event_without_a_source_is_refused(client, admin):
    body = {
        "type": "note",
        "occurred_at": "2026-12-01T10:00:00Z",
        "vehicles": ["S43"],
        "summary": "No source",
        "sources": [],
    }
    assert client.post("/api/events", json=body, headers=admin).status_code == 422


def test_an_event_with_an_unknown_location_is_refused(client, admin):
    body = {
        "type": "rollout",
        "occurred_at": "2026-12-01T10:00:00Z",
        "vehicles": ["S43"],
        "location": "MOON",
        "summary": "Rollout",
        "sources": [EXAMPLE_SOURCE],
    }
    response = client.post("/api/events", json=body, headers=admin)
    assert response.status_code == 422 and "MOON" in response.json()["detail"]


def test_site_map_places_vehicles_at_their_derived_location(client):
    site = client.get("/api/sites/starbase/map").json()
    where = {loc["code"]: loc["vehicles"] for loc in site["locations"]}
    assert "B12" in where["PAD1"]  # caught at Pad 1 on Flight 5 and never moved since


def test_forecast_endpoints_until_the_forecaster_is_built(client, admin):
    assert client.get("/api/flights/16/forecast").status_code == 404  # none stored yet
    response = client.post("/api/flights/16/forecast", headers=admin)
    assert response.status_code == 501  # NotImplementedError -> "not built yet"
