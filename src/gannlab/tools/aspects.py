"""Exact angles between moving bodies, and between moving bodies and a birth chart."""

from __future__ import annotations

from itertools import combinations

from ..events import table
from ..sky import BODIES, DAY, Sky, ascendant, crossings, midheaven

HARD = (0, 45, 90, 135, 180)
MAJOR = (0, 60, 90, 120, 180)
NAMES = {0: "Conjunction", 30: "Semi-sextile", 45: "Semi-square", 60: "Sextile", 90: "Square",
         120: "Trine", 135: "Sesquiquadrate", 150: "Quincunx", 180: "Opposition"}


def both_sides(angles) -> list[int]:
    """90 degrees can be reached from either side, so scan for 90 and for 270."""
    return sorted({x for a in angles for x in (a % 360, -a % 360)})


def folded(angle: float) -> float:
    return min(angle % 360, -angle % 360)


def _step(*bodies) -> float:
    return DAY / 8 if "Moon" in bodies else DAY


def aspects(start, end, bodies=None, angles=HARD, sky=None, **_):
    """Every exact aspect between two moving bodies."""
    sky = sky or Sky(start, end)
    # The South Node is always opposite the North Node, so it would only repeat each event.
    bodies = [b for b in (bodies or BODIES) if b != "South Node"]
    rows = []
    for a, b in combinations(bodies, 2):
        for angle in both_sides(angles):
            f = lambda t: sky.longitude(a, t) - sky.longitude(b, t) - angle
            rows += [dict(time=t, event=NAMES[folded(angle)], body=a, other=b, angle=folded(angle))
                     for t in crossings(f, start, end, _step(a, b))]
    return table(rows)


def birth_positions(birth: float, lat: float, lon: float) -> dict[str, float]:
    """Longitudes of everything at the moment of birth."""
    sky = Sky(birth - DAY, birth + DAY)
    chart = {b: float(sky.longitude(b, birth) % 360) for b in BODIES}
    return chart | {"Ascendant": float(ascendant(birth, lat, lon)), "Midheaven": float(midheaven(birth, lon))}


def birth_chart(start, end, birth, birth_lat=40.7128, birth_lon=-74.0060, bodies=None, angles=HARD,
                sky=None, **_):
    """Moving bodies against the fixed positions of a birth chart."""
    sky = sky or Sky(start, end)
    chart, rows = birth_positions(birth, birth_lat, birth_lon), []
    for a in bodies or [b for b in BODIES if b != "South Node"]:
        for fixed, place in chart.items():
            for angle in both_sides(angles):
                f = lambda t: sky.longitude(a, t) - place - angle
                rows += [dict(time=t, event=NAMES[folded(angle)], body=a, other=f"birth {fixed}", angle=folded(angle))
                         for t in crossings(f, start, end, _step(a))]
    return table(rows)


def nodes(start, end, sky=None, **_):
    """The Moon at 0, 90 and 180 degrees to its own node."""
    sky, rows = sky or Sky(start, end), []
    for angle in (0, 90, 180, 270):
        f = lambda t: sky.longitude("Moon", t) - sky.longitude("North Node", t) - angle
        rows += [dict(time=t, event=NAMES[folded(angle)], body="Moon", other="North Node", angle=folded(angle))
                 for t in crossings(f, start, end, DAY / 8)]
    return table(rows)


