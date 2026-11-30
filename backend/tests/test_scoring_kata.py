"""Kata: scoring a launch-date call. Yours to design, test and make pass.

The two tests below come from the design mockups. Add the rest yourself: the questions in
app/domain/calls/scoring.py tell you what a good scoring rule needs to guarantee (a perfect
call, where the score reaches zero, that missing by more never earns more, bad input).

Same rule as the forecaster kata: while score() raises NotImplementedError these show as
xfail. When one reports XPASS, delete its @todo line so it guards your work.
"""

import pytest

from app.domain.calls.scoring import score

todo = pytest.mark.xfail(raises=NotImplementedError, strict=False, reason="TODO(you)")


@todo
def test_one_day_off_earns_180():
    assert score(1) == 180


@todo
def test_eight_days_off_earns_20():
    assert score(8) == 20
