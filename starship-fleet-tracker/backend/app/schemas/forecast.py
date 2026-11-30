from __future__ import annotations

from datetime import datetime

from pydantic import AwareDatetime, BaseModel, Field

from ..models import Forecast


class ForecastRunIn(BaseModel):
    as_of: AwareDatetime | None = Field(
        None, description="Pretend it's this moment (for testing). Default: now."
    )


class ForecastOut(BaseModel):
    flight: int
    model: str
    model_version: str
    as_of: datetime
    generated_at: datetime
    window_start: datetime
    most_likely: datetime
    window_end: datetime
    confidence: float
    blockers: list[str]

    @classmethod
    def build(cls, row: Forecast) -> ForecastOut:
        return cls(
            flight=row.flight.number,
            model=row.model,
            model_version=row.model_version,
            as_of=row.as_of,
            generated_at=row.generated_at,
            window_start=row.window_start,
            most_likely=row.most_likely,
            window_end=row.window_end,
            confidence=row.confidence,
            blockers=list(row.blockers or []),
        )
