import numpy as np
import pandas as pd
import pytest

from gannlab import prices
from gannlab.events import table
from gannlab.study import Study, verdict

ROW = "2000,2002,1999,2001"


@pytest.mark.parametrize("text", [
    "time,open,high,low,close\n1770897600,2000,2002,1999,2001\n1770897900,2000,2002,1999,2001",
    "time,open,high,low,close,Volume\n2026-02-12T12:00:00Z,2000,2002,1999,2001,5\n2026-02-12T12:05:00Z,2000,2002,1999,2001,5",
    "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\n2026.02.12\t12:00:00\t2000\t2002\t1999\t2001\t9\n2026.02.12\t12:05:00\t2000\t2002\t1999\t2001\t9",
    "2026.02.12,12:00,2000,2002,1999,2001,9\n2026.02.12,12:05,2000,2002,1999,2001,9",
])
@pytest.mark.parametrize("encoding", ["utf-8", "utf-16"])
def test_file_formats(text, encoding):
    df = prices.load(text.encode(encoding))
    assert df.index[0] == pd.Timestamp("2026-02-12 12:00", tz="UTC")
    assert list(df.iloc[0]) == [2000, 2002, 1999, 2001] and len(df) == 2


def test_broker_clock():
    text = "2026.02.12,14:00,1,1,1,1\n2026.02.12,14:05,1,1,1,1"
    assert prices.load(text.encode(), "Europe/Athens").index[0] == pd.Timestamp("2026-02-12 12:00", tz="UTC")


def test_wrong_file():
    with pytest.raises(ValueError):
        prices.load(b"name,age\nA,1\nB,2")


def market(days=500, seed=3):
    n = days * 96
    close = 2000 * np.exp(np.cumsum(np.random.default_rng(seed).normal(0, 0.0008, n)))
    index = pd.date_range("2024-01-01", periods=n, freq="15min", tz="UTC")
    opened = np.r_[close[0], close[:-1]]
    return pd.DataFrame(dict(open=opened, high=np.maximum(opened, close), low=np.minimum(opened, close), close=close), index)


def events_at(index):
    return table([dict(time=t.timestamp(), event="x") for t in index])


def test_random_times_find_nothing():
    df = market()
    pick = np.random.default_rng(5).choice(len(df), 500, replace=False)
    r = Study(df, shuffles=200).test(events_at(df.index[np.sort(pick)]))
    assert all(r[f"{m}_p"] > 0.01 for m in ("turn", "size", "reversed"))


def test_a_real_effect_is_found():
    """Put a spike at known times. The study must see it, or it proves nothing."""
    df = market()
    at = np.random.default_rng(6).choice(np.arange(200, len(df) - 200), 150, replace=False)
    df.iloc[at, df.columns.get_loc("high")] *= 1.03
    r = Study(df, shuffles=200).test(events_at(df.index[np.sort(at)]))
    assert r["turn"] > 0.9 and r["turn_p"] < 0.01 and r["size_p"] < 0.01


def test_verdict_and_label():
    assert "no evidence" in verdict(pd.DataFrame([dict(turn_p=0.4, size_p=0.03, reversed_p=0.9)]))
    assert "more than luck" in verdict(pd.DataFrame([dict(turn_p=0.01, size_p=0.03, reversed_p=0.9)]))
    df = market(3)
    out = prices.label(df, events_at(df.index[[10]]), minutes=15)
    assert (out.events != "").sum() == 3
