"""One table format shared by every tool."""

from __future__ import annotations

import pandas as pd

COLUMNS = ["time", "end", "event", "body", "other", "angle", "note"]


def table(rows: list[dict]) -> pd.DataFrame:
    """Build a sorted table. `time` and `end` go in as Unix seconds and come out as UTC."""
    df = pd.DataFrame(rows, columns=COLUMNS)
    for col in ("time", "end"):
        df[col] = pd.to_datetime(df[col].astype(float).round(), unit="s", utc=True)
    df["angle"] = df["angle"].astype(float)
    for col in ("event", "body", "other", "note"):
        df[col] = df[col].astype(object).where(df[col].notna(), "").astype(str)
    return df.sort_values("time", kind="stable", ignore_index=True)
