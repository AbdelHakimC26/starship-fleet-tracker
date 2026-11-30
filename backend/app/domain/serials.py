"""Vehicle serial numbers: one canonical spelling, whatever people type.

"Booster 22", "b22", "B-22" and "B22" all mean the same vehicle; we store "B22".
A flight-specific suffix such as "B14-2" (B14 on its second flight) is the same
vehicle too, so it becomes "B14".

Pre-2021 prototypes (SN8, BN1, ...) don't fit this pattern. Add a rule of their own
if you decide to track them.
"""

from __future__ import annotations

import re

_SERIAL = re.compile(
    r"^\s*(booster|ship|b|s)\s*-?\s*(\d+)\s*(?:-\s*\d+)?\s*$",
    re.IGNORECASE,
)


def normalize_serial(text: str) -> str:
    """Return the canonical serial ("B22", "S42") or raise ValueError."""
    match = _SERIAL.match(text)
    if match is None:
        raise ValueError(f"Not a vehicle serial: {text!r} (expected something like B22 or S42)")
    prefix = "B" if match.group(1).lower().startswith("b") else "S"
    return f"{prefix}{int(match.group(2))}"


def serial_sort_key(serial: str) -> tuple[str, int]:
    """Sort key that puts B9 before B10 (plain string sorting would not)."""
    canonical = normalize_serial(serial)
    return canonical[0], int(canonical[1:])
