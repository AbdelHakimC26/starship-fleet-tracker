from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import AnyHttpUrl, AwareDatetime, BaseModel, ConfigDict, Field

from ..domain.enums import EventType, Outcome, SourceKind, TimePrecision
from ..domain.serials import serial_sort_key
from ..models import Event


class SourceIn(BaseModel):
    url: AnyHttpUrl
    kind: SourceKind
    publisher: str | None = Field(None, max_length=120)
    title: str | None = Field(None, max_length=300)
    media_offset_s: int | None = Field(None, ge=0, description="Seconds into a video stream")
    note: str | None = Field(None, max_length=280)


class SourceOut(BaseModel):
    url: str
    kind: SourceKind
    publisher: str | None
    title: str | None
    media_offset_s: int | None
    note: str | None


class EventCreate(BaseModel):
    """What the admin form sends to record something that happened."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "type": "static_fire",
                    "occurred_at": "2026-12-02T21:14:00Z",
                    "precision": "minute",
                    "vehicles": ["S43"],
                    "location": "MASSEYS",
                    "outcome": "success",
                    "summary": "EXAMPLE ONLY: six-engine static fire",
                    "details": {"engines": 6},
                    "sources": [
                        {
                            "url": "https://example.com/stream",
                            "kind": "stream",
                            "publisher": "Example stream",
                            "media_offset_s": 5040,
                        }
                    ],
                }
            ]
        }
    )

    type: EventType
    occurred_at: AwareDatetime  # must include a time zone, e.g. "...Z"
    precision: TimePrecision = TimePrecision.DAY
    vehicles: list[str] = Field(min_length=1, description='Serials, e.g. ["B23"] or ["B23", "S43"]')
    location: str | None = Field(None, description="Location code, e.g. MASSEYS")
    flight: int | None = Field(None, description="Flight number, for flight events")
    outcome: Outcome = Outcome.UNKNOWN
    summary: str = Field(min_length=3, max_length=280)
    details: dict[str, Any] = Field(default_factory=dict)
    sources: list[SourceIn] = Field(min_length=1, description="At least one: no source, no event")


class EventOut(BaseModel):
    """One entry on a vehicle's timeline."""

    id: int
    type: EventType
    occurred_at: datetime
    precision: TimePrecision
    outcome: Outcome
    summary: str
    details: dict[str, Any]
    location: str | None
    flight: int | None
    vehicles: list[str]
    sources: list[SourceOut]

    @classmethod
    def build(cls, event: Event) -> EventOut:
        return cls(
            id=event.id,
            type=event.type,
            occurred_at=event.occurred_at,
            precision=event.precision,
            outcome=event.outcome,
            summary=event.summary,
            details=event.details or {},
            location=event.location.code if event.location else None,
            flight=event.flight.number if event.flight else None,
            vehicles=sorted((v.serial for v in event.vehicles), key=serial_sort_key),
            sources=[
                SourceOut(
                    url=link.source.url,
                    kind=link.source.kind,
                    publisher=link.source.publisher,
                    title=link.source.title,
                    media_offset_s=link.media_offset_s,
                    note=link.note,
                )
                for link in event.source_links
            ],
        )
