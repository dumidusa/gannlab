"""When the Ascendant reaches the 45 degree points, a new sign, or a body."""

from __future__ import annotations

from ..events import table
from ..sky import Sky, crossings
from ..sky import ascendant as asc
from .moon import SIGNS

STEP = 300.0  # the Ascendant can move a degree in under two minutes


def ascendant_points(start, end, lat=40.7128, lon=-74.0060, **_):
    """The Ascendant at 0, 45, 90 ... 315 degrees."""
    rows = []
    for degree in range(0, 360, 45):
        rows += [dict(time=t, event="Ascendant point", body="Ascendant", angle=degree)
                 for t in crossings(lambda t: asc(t, lat, lon) - degree, start, end, STEP)]
    return table(rows)


def ascendant_signs(start, end, lat=40.7128, lon=-74.0060, **_):
    rows = []
    for i, sign in enumerate(SIGNS):
        rows += [dict(time=t, event="Ascendant sign change", body="Ascendant", angle=i * 30, note=f"enters {sign}")
                 for t in crossings(lambda t: asc(t, lat, lon) - i * 30, start, end, STEP)]
    return table(rows)


def ascendant_moon(start, end, lat=40.7128, lon=-74.0060, sky=None, **_):
    """The Ascendant together with the Moon and opposite it."""
    sky, rows = sky or Sky(start, end), []
    for angle, name in ((0, "Conjunction"), (180, "Opposition")):
        f = lambda t: asc(t, lat, lon) - sky.longitude("Moon", t) - angle
        rows += [dict(time=t, event=name, body="Ascendant", other="Moon", angle=angle)
                 for t in crossings(f, start, end, STEP)]
    return table(rows)
