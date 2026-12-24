"""Moon tools: declination, sign changes, void of course and the monthly cycles."""

from __future__ import annotations

import numpy as np

from ..events import table
from ..sky import DAY, Sky, crossings

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
CLASSIC = ["Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
STEP = DAY / 8
STAGES = {0: "Impulse", 90: "Tension", 180: "Release", 270: "Exhaust"}
OUT_OF_BOUNDS = 23.44   # farther from the equator than the Sun can go
EXTREME, FAST, SLOW = 27.0, 14.0, 11.0


def declination(start, end, sky=None, **_):
    """Moon extremes (farthest north or south) and equator crossings."""
    sky, rows = sky or Sky(start, end), []
    slope = lambda t: sky.declination("Moon", t + 600) - sky.declination("Moon", t - 600)
    for t in crossings(slope, start, end, STEP, period=None):
        d = float(sky.declination("Moon", t))
        rows.append(dict(time=t, event="Moon extreme", body="Moon", angle=round(d, 3),
                         note="north" if d > 0 else "south"))
    for t in crossings(lambda t: sky.declination("Moon", t), start, end, STEP, period=None):
        rows.append(dict(time=t, event="Moon zero cross", body="Moon", angle=0,
                         note="going north" if slope(t) > 0 else "going south"))
    return table(rows)


def parallels(start, end, bodies=None, sky=None, **_):
    """Moon at the same declination as a planet, or at the mirror one."""
    sky, rows = sky or Sky(start, end), []
    for b in bodies or CLASSIC:
        if b == "Moon":
            continue
        for name, side in (("Parallel", 1), ("Contraparallel", -1)):
            f = lambda t: sky.declination("Moon", t) - side * sky.declination(b, t)
            for t in crossings(f, start, end, STEP / 2, period=None):
                d = float(sky.declination("Moon", t))
                rows.append(dict(time=t, event=name, body="Moon", other=b, angle=round(d, 3),
                                 note="out of bounds" if abs(d) > OUT_OF_BOUNDS else ""))
    return table(rows)


def _ingresses(sky, start, end):
    found = [(t, i) for i in range(12)
             for t in crossings(lambda t: sky.longitude("Moon", t) - i * 30, start, end, STEP)]
    return sorted(found)


def signs(start, end, sky=None, **_):
    sky = sky or Sky(start, end)
    return table([dict(time=t, event="Moon sign change", body="Moon", angle=i * 30, note=f"enters {SIGNS[i]}")
                  for t, i in _ingresses(sky, start, end)])


def void_moon(start, end, **_):
    """From the Moon's last major aspect in a sign until it enters the next sign."""
    a, b = start - 4 * DAY, end + 4 * DAY   # a period can begin before the range or end after it
    sky, last = Sky(a, b), []
    for body in CLASSIC:
        for angle in (0, 60, 90, 120, 180, 240, 270, 300):
            f = lambda t: sky.longitude("Moon", t) - sky.longitude(body, t) - angle
            last += [(t, body) for t in crossings(f, a, b, STEP)]
    last.sort()
    times, entered, rows = np.array([t for t, _ in last]), _ingresses(sky, a, b), []
    for (before, _), (leaves, sign) in zip(entered, entered[1:]):
        i = np.searchsorted(times, leaves) - 1
        # No aspect during this visit: the Moon is void from the moment it entered the sign.
        inside = i >= 0 and times[i] >= before
        begins, body = (times[i], last[i][1]) if inside else (before, "")
        if not start <= begins <= end:
            continue
        d, speed = float(sky.declination("Moon", begins)), float(sky.speed("Moon", begins))
        kind = "Exhaustion" if abs(d) >= EXTREME or speed < SLOW else "Trending" if speed > FAST else "Range"
        rows.append(dict(time=begins, end=leaves, event="Void of course", body="Moon", other=body,
                         note=f"{kind}, until {SIGNS[sign]}"))
    return table(rows)


def cycles(start, end, bodies=None, sky=None, **_):
    """The Moon moving 0, 90, 180 and 270 degrees ahead of each planet."""
    sky, rows = sky or Sky(start, end), []
    for b in bodies or CLASSIC:
        if b == "Moon":
            continue
        for angle, stage in STAGES.items():
            f = lambda t: sky.longitude("Moon", t) - sky.longitude(b, t) - angle
            rows += [dict(time=t, event="Moon cycle", body="Moon", other=b, angle=angle, note=f"{stage} begins")
                     for t in crossings(f, start, end, STEP)]
    return table(rows)
