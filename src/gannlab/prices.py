"""Read price files exported from MetaTrader or TradingView."""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

WANTED = ["open", "high", "low", "close"]


def load(source, zone: str = "UTC") -> pd.DataFrame:
    """Return open, high, low, close indexed by UTC time.

    `zone` is the clock used inside the file. Files with Unix times or with an
    offset in each row do not need it.
    """
    text = Path(source).read_bytes() if isinstance(source, (str, Path)) else source
    text = text.decode("utf-16" if text[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    first = text.lstrip().split("\n", 1)[0]
    sep = max("\t;,", key=first.count)
    has_header = any(c.isalpha() for c in first.replace("T", "").replace("Z", ""))
    df = pd.read_csv(io.StringIO(text), sep=sep, header=0 if has_header else None)
    if has_header:
        df.columns = [str(c).strip(" <>").lower() for c in df.columns]
        clock = next((c for c in ("datetime", "timestamp", "date", "time") if c in df), df.columns[0])
        when = df[clock].astype(str)
        if clock == "date" and "time" in df:
            when = when + " " + df["time"].astype(str)
    else:
        two = ":" in str(df.iloc[0, 1])   # MetaTrader 4 writes the date and the time in two columns
        when = df[0].astype(str) + (" " + df[1].astype(str) if two else "")
        df = df.iloc[:, 2 if two else 1:].iloc[:, :4].set_axis(WANTED, axis=1)
    if any(c not in df for c in WANTED):
        raise ValueError("This file needs the columns time, open, high, low and close.")

    numbers = pd.to_numeric(when, errors="coerce")
    if numbers.notna().all() and numbers.iloc[0] > 1e8:
        index = pd.to_datetime(numbers, unit="ms" if numbers.iloc[0] > 1e11 else "s", utc=True)
    else:
        index = pd.to_datetime(when.str.replace(".", "-", n=2, regex=False), format="ISO8601",
                               utc=bool(when.iloc[0][10:].count("+") or when.iloc[0].endswith("Z")))
        if index.dt.tz is None:
            index = index.dt.tz_localize(zone, ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    out = df[WANTED].astype(float).set_axis(pd.DatetimeIndex(index), axis=0)
    out = out[out.index.notna()].dropna().sort_index()
    out = out[~out.index.duplicated()]
    if len(out) < 2:
        raise ValueError("No prices were found in this file.")
    out.index.name = "time"
    return out


def label(prices: pd.DataFrame, events: pd.DataFrame, minutes: float = 15) -> pd.DataFrame:
    """Add an `events` column that names every event within `minutes` of each candle."""
    out, reach = prices.copy(), pd.Timedelta(minutes=minutes)
    names = [[] for _ in range(len(out))]
    text = (events["event"] + " " + events["body"] + " " + events["other"]).str.split().str.join(" ")
    ends = events["end"].fillna(events["time"])
    first = out.index.searchsorted(events["time"] - reach)
    last = out.index.searchsorted(ends + reach, side="right")
    for a, b, name in zip(first, last, text):
        for i in range(a, b):
            names[i].append(name)
    out["events"] = ["; ".join(dict.fromkeys(n)) for n in names]
    return out
