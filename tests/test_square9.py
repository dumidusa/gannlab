import math

import pytest

from gannlab import square9


def test_full_turn_adds_two_to_the_root():
    assert square9.level(4500, 360) == pytest.approx((math.sqrt(4500) + 2) ** 2)
    assert square9.level(4500, 360) - 4500 == pytest.approx(272.33, abs=0.01)


def test_levels_spread_out_as_the_price_grows():
    # An earlier version gave the same distance at every price.
    assert square9.level(4500, 90) - 4500 > square9.level(2000, 90) - 2000


def test_up_then_down_returns_to_the_start():
    assert square9.level(square9.level(1.1052, 135, 10_000), -135, 10_000) == pytest.approx(1.1052)


def test_degrees_between():
    assert square9.degrees_between(4500, square9.level(4500, 225)) == pytest.approx(225)


def test_no_level_below_zero():
    assert math.isnan(square9.levels(1).set_index("degrees").loc[360, "down"])
    with pytest.raises(ValueError):
        square9.level(-5, 90)
