"""Starship Fleet Tracker backend.

Layers, from the outside in (each one only imports the ones below it):

    api/       HTTP routes: parse the request, call a service, shape the response
    schemas/   the API's contracts (Pydantic models): what goes in and out as JSON
    services/  use cases: load from the database, call the domain, save results
    models/    database tables (SQLAlchemy)
    domain/    pure logic with no database and no HTTP: lifecycle, forecaster

    ingest/    background jobs that collect outside signals (closures, notices)
    seed/      development data
"""

__version__ = "0.1.0"
