from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from ..domain.enums import SignalKind, SignalStatus
from ._types import UTCDateTime, enum_column, utcnow

if TYPE_CHECKING:
    from .flight import Flight


class Signal(Base):
    """An outside hint (closure, airspace notice, NET date) found by an ingest job."""

    __tablename__ = "signals"
    # Collecting the same notice twice updates it instead of duplicating it.
    __table_args__ = (UniqueConstraint("collector", "external_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[SignalKind] = mapped_column(enum_column(SignalKind), index=True)
    collector: Mapped[str] = mapped_column(String(40))  # which job found it
    external_id: Mapped[str] = mapped_column(String(200))  # the source's own id for it
    title: Mapped[str] = mapped_column(String(300))
    # When it was posted. The forecaster may only use signals published before its as_of.
    published_at: Mapped[datetime] = mapped_column(UTCDateTime, index=True)
    starts_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    ends_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    status: Mapped[SignalStatus] = mapped_column(
        enum_column(SignalStatus), default=SignalStatus.ACTIVE
    )
    url: Mapped[str | None] = mapped_column(String(500))
    flight_id: Mapped[int | None] = mapped_column(ForeignKey("flights.id"))
    raw: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)  # what the source said
    collected_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)

    flight: Mapped[Flight | None] = relationship()
