"""The only module that talks to the astronomy library.

Positions are sampled on a coarse grid and interpolated with a four-point
Lagrange polynomial. That is accurate to far less than an arcsecond and makes a
twenty-year scan take seconds instead of hours.

All times are Unix seconds (UTC). All angles are degrees.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import numpy as np
from skyfield.api import Loader
from skyfield.framelib import ecliptic_frame

DAY = 86400.0
UNIX_EPOCH_JD = 2440587.5
FIRST, LAST = (datetime(y, 1, 1, tzinfo=timezone.utc).timestamp() for y in (1901, 2050))

TARGETS = {
    "Moon": "moon", "Sun": "sun", "Mercury": "mercury", "Venus": "venus", "Mars": "mars",
    "Jupiter": "jupiter barycenter", "Saturn": "saturn barycenter", "Uranus": "uranus barycenter",
    "Neptune": "neptune barycenter", "Pluto": "pluto barycenter",
}
PLANETS = list(TARGETS)
NODES = ["North Node", "South Node"]
BODIES = PLANETS + NODES
STEP = {"Moon": DAY / 4, "North Node": DAY / 4}  # everything else is sampled once a day


def wrap(angle):
    """Put an angle in the range -180 to 180."""
    return (np.asarray(angle) + 180.0) % 360.0 - 180.0


def data_dir() -> Path:
    """Folder with de421.bsp: $GANNLAB_DATA, then ./data, then the user's cache."""
    if os.environ.get("GANNLAB_DATA"):
        return Path(os.environ["GANNLAB_DATA"])
    local = Path("data")
    return local if (local / "de421.bsp").exists() else Path.home() / ".cache" / "gannlab"


@lru_cache(maxsize=1)
def _kernel():
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    load = Loader(str(folder), verbose=False)
    return load.timescale(builtin=True), load("de421.bsp")  # about 17 MB, downloaded once


def _observe(body: str, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Ecliptic longitude and declination, both of date, seen from the Earth's centre."""
    ts, eph = _kernel()
    lon, dec = [], []
    for part in np.array_split(t, max(1, len(t) // 4000 + 1)):
        when = ts.ut1_jd(part / DAY + UNIX_EPOCH_JD)
        earth = eph["earth"].at(when)
        if body == "North Node":
            # The true node: where the plane of the Moon's motion right now crosses the ecliptic.
            r, v = (eph["moon"] - eph["earth"]).at(when).frame_xyz_and_velocity(ecliptic_frame)
            normal = np.cross(r.au, v.au_per_d, axis=0)
            lon.append(np.degrees(np.arctan2(normal[0], -normal[1])) % 360)
            dec.append(np.zeros(len(part)))
        else:
            seen = earth.observe(eph[TARGETS[body]]).apparent()
            lon.append(seen.frame_latlon(ecliptic_frame)[1].degrees)
            dec.append(seen.radec(epoch="date")[1].degrees)
    return np.concatenate(lon), np.concatenate(dec)


class Sky:
    """Positions of every body between two moments."""

    def __init__(self, start: float, end: float):
        if not FIRST <= start < end <= LAST:
            raise ValueError("Choose a start before the end, between the years 1901 and 2050.")
        self.start, self.end = float(start), float(end)
        self._tracks: dict[str, tuple] = {}

    def _track(self, body: str):
        if body not in self._tracks:
            step = STEP.get(body, DAY)
            first = np.floor(self.start / step) * step - 3 * step
            grid = np.arange(first, self.end + 4 * step, step)
            lon, dec = _observe(body, grid)
            self._tracks[body] = first, step, np.degrees(np.unwrap(np.radians(lon))), dec
        return self._tracks[body]

    def _read(self, body: str, t, which: int):
        first, step, *series = self._track(body)
        y = series[which]
        x = (np.asarray(t, float) - first) / step
        i = np.clip(np.floor(x).astype(int), 1, len(y) - 3)
        u = x - i
        return (
            -u * (u - 1) * (u - 2) / 6 * y[i - 1]
            + (u + 1) * (u - 1) * (u - 2) / 2 * y[i]
            - (u + 1) * u * (u - 2) / 2 * y[i + 1]
            + (u + 1) * u * (u - 1) / 6 * y[i + 2]
        )

    def longitude(self, body: str, t):
        """Ecliptic longitude. It is continuous, so take it modulo 360 to print it."""
        if body == "South Node":
            return self._read("North Node", t, 0) + 180.0
        return self._read(body, t, 0)

    def declination(self, body: str, t):
        return self._read(body, t, 1)

    def speed(self, body: str, t):
        """Longitude speed in degrees a day. Negative means retrograde."""
        t = np.asarray(t, float)
        return (self.longitude(body, t + 1800) - self.longitude(body, t - 1800)) * 24


def _ramc_and_tilt(t, lon: float):
    days = np.asarray(t, float) / DAY + UNIX_EPOCH_JD - 2451545.0
    c = days / 36525
    sidereal = 280.46061837 + 360.98564736629 * days + 0.000387933 * c**2
    return np.radians((sidereal + lon) % 360), np.radians(23.43929111 - 0.0130041667 * c)


def ascendant(t, lat: float, lon: float):
    """Degree of the ecliptic rising in the east."""
    if abs(lat) > 66:
        raise ValueError("The Ascendant is not defined every day above 66 degrees latitude.")
    ramc, tilt = _ramc_and_tilt(t, lon)
    y = np.cos(ramc)
    x = -np.sin(ramc) * np.cos(tilt) - np.tan(np.radians(lat)) * np.sin(tilt)
    return np.degrees(np.arctan2(y, x)) % 360


def midheaven(t, lon: float):
    """Degree of the ecliptic crossing the meridian."""
    ramc, tilt = _ramc_and_tilt(t, lon)
    return np.degrees(np.arctan2(np.sin(ramc), np.cos(ramc) * np.cos(tilt))) % 360


def houses(t: float, lat: float, lon: float) -> list[float]:
    """The twelve Placidus house cusps. The first is the Ascendant, the tenth the Midheaven."""
    ramc, tilt = _ramc_and_tilt(t, lon)
    slope = np.tan(np.radians(lat)) * np.tan(tilt)

    def cusp(part: float, below: bool) -> float:
        # A cusp splits the time a point needs from the horizon to the meridian into thirds.
        ra = ramc + np.radians(60)
        for _ in range(60):
            day = np.arccos(np.clip(-slope * np.sin(ra), -1, 1))
            ra = ramc + np.pi - part * (np.pi - day) if below else ramc + part * day
        return float(np.degrees(np.arctan2(np.sin(ra), np.cos(ra) * np.cos(tilt))) % 360)

    asc, mc = float(ascendant(t, lat, lon)), float(midheaven(t, lon))
    c11, c12, c2, c3 = cusp(1 / 3, False), cusp(2 / 3, False), cusp(2 / 3, True), cusp(1 / 3, True)
    half = [asc, c2, c3, (mc + 180) % 360, (c11 + 180) % 360, (c12 + 180) % 360]
    return half + [(x + 180) % 360 for x in half]


def crossings(f, start: float, end: float, step: float, period: float | None = 360.0) -> np.ndarray:
    """Every moment in [start, end] where f(t) passes through zero, to within a second.

    `f` must accept an array of times. With `period=360` f is an angle, so the
    jump from 359 to 0 counts as a crossing and the one from 180 to -180 does not.
    """
    value = (lambda t: wrap(f(t))) if period else f
    grid = np.append(np.arange(start, end, step), end)
    y = value(grid)
    limit = period / 2 if period else np.inf
    hit = np.where((y[:-1] * y[1:] <= 0) & (y[1:] != 0) & (np.abs(y[1:] - y[:-1]) < limit))[0]
    if not len(hit):
        return np.empty(0)
    lo, hi, sign = grid[hit], grid[hit + 1], np.sign(y[hit + 1])
    for _ in range(int(np.ceil(np.log2(max(step, 2)))) + 2):
        mid = (lo + hi) / 2
        after = value(mid) * sign >= 0
        lo, hi = np.where(after, lo, mid), np.where(after, mid, hi)
    return (lo + hi) / 2
