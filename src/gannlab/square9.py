"""Square of Nine price levels.

On the square, one full turn (360 degrees) adds 2 to the square root of the
price. So a level is (sqrt(price) + degrees / 180) squared, and the distance
between levels grows as the price grows.
"""

from __future__ import annotations

import math

import pandas as pd

ANGLES = (45, 90, 135, 180, 225, 270, 315, 360)

# The square needs numbers of a useful size. 1.1052 is read as 11052.
SCALES = {"Gold, indexes, crypto": 1, "Silver, JPY pairs": 100, "Other forex pairs": 10_000}


def level(price: float, degrees: float, scale: float = 1) -> float:
    """The price `degrees` around the square from `price`. Negative goes down."""
    if price <= 0 or scale <= 0:
        raise ValueError("The price must be more than zero.")
    root = math.sqrt(price * scale) + degrees / 180
    if root < 0:
        raise ValueError("That is too many degrees below this price.")
    return root**2 / scale


def degrees_between(a: float, b: float, scale: float = 1) -> float:
    """How far around the square it is from price a to price b."""
    return (math.sqrt(b * scale) - math.sqrt(a * scale)) * 180


def levels(price: float, angles=ANGLES, scale: float = 1) -> pd.DataFrame:
    rows = []
    for d in angles:
        up = level(price, d, scale)
        down = level(price, -d, scale) if math.sqrt(price * scale) >= d / 180 else math.nan
        rows.append(dict(degrees=d, up=up, up_distance=up - price, down=down, down_distance=price - down))
    return pd.DataFrame(rows)
