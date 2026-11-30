"""TODO(you): score a launch-date call.

A Call is a fan's guess of the launch date. After liftoff, each guess is scored by how
many days it missed the real date by. The design mockups fix two points:

    1 day off  -> 180 points
    8 days off ->  20 points

Everything else is your design. Decide these before you write code, and write your
answers in this docstring:

- How many points does a perfect call (0 days off) earn?
- Does the score fall in a straight line or along a curve? Where does it reach 0?
- Can it ever go negative? (It shouldn't feel like a punishment to play.)
- A call 1.5 days off: between the 1-day and 2-day scores, or rounded to whole days?
- What happens when someone passes a negative number of days?

Write the tests first in tests/test_scoring_kata.py, then make them pass.
"""

from __future__ import annotations


def score(days_missed: float) -> int:
    """Return the points for a call that missed the launch date by ``days_missed`` days."""
    raise NotImplementedError("TODO(you): see the module docstring")
