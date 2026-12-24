"""The `gannlab` command."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from . import __version__, prices, square9
from .places import GOLD_CHARTS, PLACES, to_unix
from .study import run_study, verdict
from .tools import TOOLS, run


def _birth(args) -> dict:
    if args.birth in GOLD_CHARTS:
        when, place = GOLD_CHARTS[args.birth]
    else:
        when, place = args.birth, args.birth_place
    lat, lon, zone = PLACES[place]
    return dict(birth=to_unix(when, zone), birth_lat=lat, birth_lon=lon)


def _options(args) -> dict:
    lat, lon, _ = PLACES[args.place]
    return dict(lat=lat, lon=lon) | (_birth(args) if args.birth else {})


def _save(df: pd.DataFrame, path: str):
    if Path(path).suffix == ".xlsx":
        df = df.copy()
        for c in df.select_dtypes("datetimetz"):
            df[c] = df[c].dt.tz_localize(None)   # Excel cannot store a time zone
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False)
    print(f"Saved {len(df):,} rows to {path}")


def cmd_events(args):
    zone = args.zone or PLACES[args.place][2]
    df = run(args.tool, to_unix(args.start, zone), to_unix(args.end, zone), **_options(args))
    for c in ("time", "end"):
        df[c] = df[c].dt.tz_convert(zone)
    if args.out:
        return _save(df, args.out)
    show = df.dropna(axis=1, how="all").copy()
    for c in show.select_dtypes("datetimetz"):
        show[c] = show[c].dt.strftime("%Y-%m-%d %H:%M").fillna("")
    print(show.to_string(index=False) if len(show) else "No events in these dates.")
    print(f"\n{len(df):,} events. Times are in {zone}.")


def cmd_square(args):
    df = square9.levels(args.price, scale=args.scale)
    print(df.to_string(index=False, float_format=lambda x: f"{x:,.{args.digits}f}"))


def cmd_study(args):
    names = args.tools or [t for t in TOOLS if t != "birth-chart" or args.birth]
    data = prices.load(args.file, args.file_zone)
    print(f"{len(data):,} candles, {data.index[0]:%Y-%m-%d} to {data.index[-1]:%Y-%m-%d}\n")
    df = run_study(data, names, args.shuffles, **_options(args))
    if args.out:
        _save(df, args.out)
    show = pd.DataFrame({"tool": df["tool"], "events": df["events"]})
    for m, f in (("turn", "{:.1%}"), ("size", "{:.2f}"), ("reversed", "{:.1%}")):
        if m in df:
            show[m] = [f"{f.format(a)} / {f.format(b)}  p {p:.2f}" if pd.notna(a) else "too few"
                       for a, b, p in zip(df[m], df[f"{m}_random"], df[f"{m}_p"])]
    print(show.to_string(index=False))
    print("\nEach cell is: real times / random times, and p.\n" + verdict(df))


def cmd_label(args):
    data = prices.load(args.file, args.file_zone)
    a, b = data.index[0].timestamp() - 86400, data.index[-1].timestamp() + 86400
    parts = [run(t, a, b, **_options(args)) for t in args.tools]
    _save(prices.label(data, pd.concat(parts), args.minutes).reset_index(), args.out)


def cmd_app(args):
    try:
        import uvicorn

        from .web import app
    except ImportError:
        sys.exit("The app needs two more packages. Run: pip install 'gannlab[app]'")
    import threading
    import webbrowser
    url = f"http://127.0.0.1:{args.port}"
    if not args.no_browser:
        threading.Timer(1.0, webbrowser.open, [url]).start()
    print(f"gannlab is running at {url}. Press Ctrl+C to stop.")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="gannlab", description="Planetary timing and Square of Nine tools.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(required=True, metavar="command")

    place = argparse.ArgumentParser(add_help=False)
    place.add_argument("--place", choices=PLACES, default="New York", help="used for the Ascendant")
    place.add_argument("--birth", help="'1974-12-31 10:00', or a gold chart: " + "; ".join(GOLD_CHARTS))
    place.add_argument("--birth-place", choices=PLACES, default="New York")
    file = argparse.ArgumentParser(add_help=False)
    file.add_argument("file", help="CSV from MetaTrader or TradingView")
    file.add_argument("--file-zone", default="UTC", help="clock used in the file, such as Europe/Athens")

    e = sub.add_parser("events", parents=[place], help="list the exact times of one tool")
    e.add_argument("tool", choices=TOOLS, metavar="tool", help=", ".join(TOOLS))
    e.add_argument("--from", dest="start", required=True)
    e.add_argument("--to", dest="end", required=True)
    e.add_argument("--zone", help="time zone to read and show times in")
    e.add_argument("--out", help="save as .csv or .xlsx")
    e.set_defaults(go=cmd_events)

    s = sub.add_parser("square", help="Square of Nine levels around a price")
    s.add_argument("price", type=float)
    s.add_argument("--scale", type=float, default=1, help="100 for JPY pairs, 10000 for other forex pairs")
    s.add_argument("--digits", type=int, default=2)
    s.set_defaults(go=cmd_square)

    t = sub.add_parser("study", parents=[file, place], help="test the tools on real prices")
    t.add_argument("--tools", nargs="+", choices=TOOLS, metavar="tool")
    t.add_argument("--shuffles", type=int, default=400)
    t.add_argument("--out", help="save as .csv or .xlsx")
    t.set_defaults(go=cmd_study)

    b = sub.add_parser("label", parents=[file, place], help="add the events to a price file")
    b.add_argument("--tools", nargs="+", choices=TOOLS, metavar="tool", required=True)
    b.add_argument("--minutes", type=float, default=15)
    b.add_argument("--out", required=True)
    b.set_defaults(go=cmd_label)

    a = sub.add_parser("app", help="open the app in your browser")
    a.add_argument("--port", type=int, default=8009)
    a.add_argument("--no-browser", action="store_true")
    a.set_defaults(go=cmd_app)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        args.go(args)
    except (ValueError, OSError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
