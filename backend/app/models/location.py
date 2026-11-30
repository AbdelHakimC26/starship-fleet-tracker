from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from ..domain.enums import LocationKind
from ._types import enum_column


class Location(Base):
    """A named place: a production bay, a test site, a launch pad."""

    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)  # "MASSEYS", "PAD2"
    name: Mapped[str] = mapped_column(String(120))
    site: Mapped[str] = mapped_column(String(32), index=True)  # "starbase", "florida"
    kind: Mapped[LocationKind] = mapped_column(enum_column(LocationKind))
    # Position on our own schematic site map (0-1000 wide, 0-600 tall). Not GPS.
    map_x: Mapped[float | None]
    map_y: Mapped[float | None]
