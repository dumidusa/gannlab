"""Reference values come from the Swiss Ephemeris library (Moshier mode) and from published almanac times."""

import numpy as np
import pytest

from gannlab.places import to_unix
from gannlab.sky import Sky, ascendant, crossings, houses, midheaven, wrap
from gannlab.tools import TOOLS, run

FEB = to_unix("2026-02-01"), to_unix("2026-03-01")
T = to_unix("2026-02-12 13:00")
REFERENCE = {
    "Moon": (266.6201, -28.4072),
    "Sun": (323.8173, -13.5813),
    "Mercury": (339.4883, -8.4354),
    "Venus": (332.6455, -11.8958),
    "Mars": (315.7830, -17.1306),
    "Jupiter": (106.2267, 22.7737),
    "Saturn": (359.8395, -2.0375),
    "Uranus": (57.4914, 19.4192),
    "Neptune": (0.4834, -1.0103),
    "Pluto": (304.0571, -22.9555),
    "North Node": (339.0783, None),
}
ASCENDANT, MIDHEAVEN = 348.9042, 264.1129


def near(event_time, text, minutes):
    return abs(event_time.timestamp() - to_unix(text)) < minutes * 60


@pytest.mark.parametrize("body", REFERENCE)
def test_positions(body):
    sky = Sky(*FEB)
    lon, dec = REFERENCE[body]
    assert abs(wrap(sky.longitude(body, T) - lon)) < 0.02
    if dec is not None:
        assert sky.declination(body, T) == pytest.approx(dec, abs=0.005)


def test_angles_of_the_chart():
    assert abs(wrap(ascendant(T, 40.7128, -74.0060) - ASCENDANT)) < 0.02
    assert abs(wrap(midheaven(T, -74.0060) - MIDHEAVEN)) < 0.02


def test_placidus_houses():
    expected = [348.90, 33.18, 61.96, 84.11, 105.30, 130.59, 168.90, 213.18, 241.96, 264.11, 285.30, 310.59]
    assert np.abs(wrap(np.array(houses(T, 40.7128, -74.0060)) - expected)).max() < 0.03


def test_crossings_ignore_the_jump_at_180():
    found = crossings(lambda t: t * 1.0, 1, 719, 7)
    assert np.allclose(found, [360], atol=0.5)


def test_new_and_full_moon_2026():
    d = run("moon-cycles", *FEB, bodies=["Sun"]).set_index("angle").time
    assert near(d[180], "2026-02-01 22:09", 2)
    assert near(d[0], "2026-02-17 12:01", 2)


def test_moon_extreme():
    d = run("declination", *FEB)
    south = d[d.note == "south"].iloc[0]
    assert near(south.time, "2026-02-12 13:00", 60) and south.angle == pytest.approx(-28.41, abs=0.01)


def test_mercury_turns_backward():
    d = run("stations", *FEB, bodies=["Mercury"])
    assert len(d) == 1 and d.note[0] == "turns backward" and near(d.time[0], "2026-02-26 06:48", 30)


def test_scan_does_not_miss_fast_aspects():
    """The Moon meets each of the 8 points once a month. A 12-hour scan lost most of them."""
    d = run("aspects", FEB[0], FEB[0] + 27.5 * 86400, bodies=["Moon", "Pluto"])
    assert len(d) >= 8


def test_void_moon_ends_at_a_sign_change():
    void, signs = run("void-moon", *FEB), run("moon-signs", FEB[0], FEB[1] + 4 * 86400)
    assert (void.end >= void.time).all() and set(void.end) <= set(signs.time)
    assert (void.end - void.time).max().days < 3


@pytest.mark.parametrize("tool", TOOLS)
def test_every_tool_stays_inside_the_dates(tool):
    d = run(tool, *FEB, birth=to_unix("1974-12-31 15:00"))
    assert len(d) and d.time.is_monotonic_increasing
    assert d.time.iloc[0].timestamp() >= FEB[0] - 1 and d.time.iloc[-1].timestamp() <= FEB[1] + 1


def test_bad_input():
    with pytest.raises(ValueError):
        Sky(FEB[1], FEB[0])
    with pytest.raises(ValueError):
        ascendant(T, 80, 0)
    with pytest.raises(ValueError):
        run("birth-chart", *FEB)
