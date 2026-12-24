"""Every timing tool, by the name used in the app and on the command line."""

from .ascendant import ascendant_moon, ascendant_points, ascendant_signs
from .aspects import aspects, birth_chart, nodes
from .moon import cycles, declination, parallels, signs, void_moon
from .stations import stations

TOOLS = {
    "declination": (declination, "Moon extremes and zero crosses"),
    "parallels": (parallels, "Moon at a planet's declination"),
    "void-moon": (void_moon, "Void of course Moon"),
    "moon-cycles": (cycles, "Moon cycle with each planet"),
    "moon-signs": (signs, "Moon enters a new sign"),
    "nodes": (nodes, "Moon and its node"),
    "stations": (stations, "Planets that stop and turn"),
    "aspects": (aspects, "Angles between moving planets"),
    "birth-chart": (birth_chart, "Moving planets to a birth chart"),
    "asc-points": (ascendant_points, "Ascendant at 45 degree points"),
    "asc-signs": (ascendant_signs, "Ascendant enters a new sign"),
    "asc-moon": (ascendant_moon, "Ascendant with or opposite the Moon"),
}


def run(name: str, start: float, end: float, **options):
    """Run one tool and return its table of events."""
    if name not in TOOLS:
        raise ValueError(f"Unknown tool '{name}'. Choose one of: {', '.join(TOOLS)}.")
    if name == "birth-chart" and options.get("birth") is None:
        raise ValueError("The birth chart tool needs a birth date.")
    return TOOLS[name][0](start, end, **options)
