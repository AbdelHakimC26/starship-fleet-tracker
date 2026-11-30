"""HTTP layer: thin routes that parse requests, call services and shape responses."""

from fastapi import APIRouter

from .routes import events, flights, health, signals, sites, vehicles

api_router = APIRouter()
for module in (health, vehicles, flights, events, sites, signals):
    api_router.include_router(module.router)
