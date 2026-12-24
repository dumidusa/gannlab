"""When a planet stops and turns around, seen from the Earth."""

from __future__ import annotations

from ..events import table
from ..sky import DAY, Sky, crossings

TURNING = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"]


def stations(start, end, bodies=None, sky=None, **_):
    sky, rows = sky or Sky(start, end), []
    for b in bodies or TURNING:
        if b not in TURNING:   # the Sun and Moon never turn; the node wobbles all the time
            continue
        for t in crossings(lambda t: sky.speed(b, t), start, end, DAY, period=None):
            backward = sky.speed(b, t + DAY / 2) < 0
            rows.append(dict(time=t, event="Station", body=b, angle=round(float(sky.longitude(b, t) % 360), 3),
                             note="turns backward" if backward else "turns forward"))
    return table(rows)
