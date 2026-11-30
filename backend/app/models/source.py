from __future__ import annotations

from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from ..domain.enums import SourceKind
from ._types import UTCDateTime, enum_column, utcnow


class Source(Base):
    """Where a fact comes from. One source (a stream, a notice) can back many events."""

    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(500), unique=True)
    kind: Mapped[SourceKind] = mapped_column(enum_column(SourceKind))
    publisher: Mapped[str | None] = mapped_column(String(120))  # "NASASpaceflight"
    title: Mapped[str | None] = mapped_column(String(300))
    added_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
