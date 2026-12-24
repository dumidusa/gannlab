"""The local app: a small JSON API and one page."""

from __future__ import annotations

from pathlib import Path
from zoneinfo import ZoneInfoNotFoundError

import pandas as pd
from fastapi import FastAPI, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from .. import prices, square9
from ..places import GOLD_CHARTS, PLACES, to_unix
from ..sky import BODIES, DAY, Sky, houses
from ..study import run_study, verdict
from ..tools import TOOLS, run

SHOWN = 1500
app = FastAPI(title="gannlab", docs_url="/api/docs", redoc_url=None)


@app.exception_handler(ValueError)
@app.exception_handler(ZoneInfoNotFoundError)
async def plain_error(_: Request, error: Exception):
    return JSONResponse({"detail": str(error)}, status_code=400)


def _place(name: str):
    if name not in PLACES:
        raise HTTPException(400, f"Unknown place '{name}'.")
    return PLACES[name]


def _records(df: pd.DataFrame) -> list[dict]:
    return df.astype(object).where(df.notna(), None).to_dict("records")


def _events(tool, start, end, place, birth, birth_place) -> pd.DataFrame:
    lat, lon, zone = _place(place)
    a, b = to_unix(start, zone), to_unix(end, zone) + DAY   # include the last day
    options = dict(lat=lat, lon=lon)
    if tool == "birth-chart" and birth:
        la, lo, z = _place(birth_place)
        options |= dict(birth=to_unix(birth, z), birth_lat=la, birth_lon=lo)
    return run(tool, a, b, **options)


@app.get("/api/setup")
def setup():
    return dict(tools={k: v[1] for k, v in TOOLS.items()}, places={k: v[2] for k, v in PLACES.items()},
                charts=GOLD_CHARTS, scales=square9.SCALES)


@app.get("/api/events")
def events(tool: str, start: str, end: str, place: str = "New York", birth: str = "", birth_place: str = "New York"):
    df = _events(tool, start, end, place, birth, birth_place)
    head = df.head(SHOWN).copy()
    for c in ("time", "end"):
        head[c] = head[c].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return dict(total=len(df), rows=_records(head))


@app.get("/api/events.csv")
def events_csv(tool: str, start: str, end: str, place: str = "New York", birth: str = "", birth_place: str = "New York"):
    df = _events(tool, start, end, place, birth, birth_place)
    for c in ("time", "end"):
        df[c] = df[c].dt.tz_convert(_place(place)[2])
    name = f"{tool}_{start}_{end}.csv"
    return Response(df.to_csv(index=False), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})


def _chart(t: float, lat: float, lon: float) -> dict:
    sky = Sky(t - DAY, t + DAY)
    bodies = {b: dict(lon=float(sky.longitude(b, t) % 360), back=bool(sky.speed(b, t) < 0)) for b in BODIES}
    return dict(bodies=bodies, houses=houses(t, lat, lon))


@app.get("/api/sky")
def sky(time: str, place: str = "New York", birth: str = "", birth_place: str = "New York"):
    """The chart of one moment, and the birth chart when there is one."""
    lat, lon, zone = _place(place)
    born = None
    if birth:
        la, lo, z = _place(birth_place)
        born = _chart(to_unix(birth, z), la, lo)
    return dict(now=_chart(to_unix(time, zone), lat, lon), birth=born)


@app.get("/api/square")
def square(price: float, scale: float = 1):
    return _records(square9.levels(price, scale=scale))


@app.post("/api/study")
def study(file: UploadFile, tools: str = Form(...), zone: str = Form("UTC"), place: str = Form("New York"),
          birth: str = Form(""), birth_place: str = Form("New York")):
    data = prices.load(file.file.read(), zone)
    lat, lon, _ = _place(place)
    options = dict(lat=lat, lon=lon)
    if birth:
        la, lo, z = _place(birth_place)
        options |= dict(birth=to_unix(birth, z), birth_lat=la, birth_lon=lo)
    df = run_study(data, tools.split(","), **options)
    return dict(candles=len(data), start=f"{data.index[0]:%Y-%m-%d}", end=f"{data.index[-1]:%Y-%m-%d}",
                rows=_records(df), verdict=verdict(df))


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))
