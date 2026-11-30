from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from ..domain.enums import SignalKind, SignalStatus
from ..models import Signal


class SignalOut(BaseModel):
    kind: SignalKind
    title: str
    published_at: datetime
    starts_at: datetime | None
    ends_at: datetime | None
    status: SignalStatus
    url: str | None
    flight: int | None

    @classmethod
    def build(cls, signal: Signal) -> SignalOut:
        return cls(
            kind=signal.kind,
            title=signal.title,
            published_at=signal.published_at,
            starts_at=signal.starts_at,
            ends_at=signal.ends_at,
            status=signal.status,
            url=signal.url,
            flight=signal.flight.number if signal.flight else None,
        )
