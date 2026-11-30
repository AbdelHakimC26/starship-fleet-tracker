from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from ..domain.enums import VehicleKind
from ._types import enum_column

if TYPE_CHECKING:
    from .event import Event


class Vehicle(Base):
    """One booster or ship. Its status is NOT stored here: it comes from its events."""

    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(primary_key=True)
    serial: Mapped[str] = mapped_column(String(16), unique=True, index=True)  # "B22", "S42"
    kind: Mapped[VehicleKind] = mapped_column(enum_column(VehicleKind))
    version: Mapped[str | None] = mapped_column(String(16))  # "V1", "V2", "V3"
    aliases: Mapped[list[str]] = mapped_column(JSON, default=list)  # ["Booster 22"]
    notes: Mapped[str | None] = mapped_column(Text)

    events: Mapped[list[Event]] = relationship(
        secondary="event_vehicles", back_populates="vehicles"
    )
