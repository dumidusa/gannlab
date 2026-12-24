"""Do prices really behave differently at these times?

Looking at a chart cannot answer that. Prices turn often, so any list of times
will sit near many turns. The study moves the whole list by a random number of
days, hundreds of times, and measures those lists the same way. A tool is only
interesting if its real times beat almost all of the moved ones.

Three things are measured at each event:

turn      the high or low of the 12 hours around it is within 30 minutes of it
size      the range from 30 minutes before to 30 minutes after, compared with
          the same time of day over the last weeks (1.0 is normal)
reversed  the next 3 hours went the other way from the last 3 hours
"""

from __future__ import annotations

from math import comb

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

MEASURES = ("turn", "size", "reversed")
HOUR = 3600


class Study:
    def __init__(self, prices: pd.DataFrame, shuffles: int = 400, seed: int = 1):
        self.t = prices.index.as_unit("s").asi8
        self.step = int(np.median(np.diff(self.t)))
        if self.step > HOUR / 2:
            raise ValueError("The study needs candles of 30 minutes or less.")
        side, near, three = 6 * HOUR // self.step, max(1, HOUR // 2 // self.step), 3 * HOUR // self.step
        high, low, close = (prices[c].to_numpy() for c in ("high", "low", "close"))
        n = len(close)
        if n < 40 * 24 * HOUR // self.step:
            raise ValueError("The study needs at least two months of prices.")

        top, bottom = np.full(n, 10**6), np.full(n, 10**6)
        highs, lows = sliding_window_view(high, 2 * side + 1), sliding_window_view(low, 2 * side + 1)
        for a in range(0, len(highs), 20_000):
            b = min(a + 20_000, len(highs))
            top[side + a:side + b] = highs[a:b].argmax(1) - side
            bottom[side + a:side + b] = lows[a:b].argmin(1) - side

        span = np.full(n, np.nan)
        span[near:n - near] = (sliding_window_view(high, 2 * near + 1).max(1)
                               - sliding_window_view(low, 2 * near + 1).min(1)) / close[near:n - near]
        slot, per_slot = self.t // 1800 % 48, max(1, 1800 // self.step)
        usual = pd.Series(span).groupby(slot).transform(
            lambda x: x.shift(2 * per_slot).rolling(20 * per_slot, min_periods=10 * per_slot).mean())

        before, after = np.zeros(n), np.zeros(n)
        before[three:] = close[three:] - close[:-three]
        after[:-three] = close[three:] - close[:-three]
        self.values = np.column_stack([
            (np.abs(top) <= near) | (np.abs(bottom) <= near), span / usual.to_numpy(), before * after < 0]).astype(float)

        # Skip events with a weekend or a hole in the data close to them.
        whole = np.zeros(n, bool)
        whole[side:n - side] = self.t[2 * side:] - self.t[:n - 2 * side] < 16 * HOUR
        self.usable = whole & np.isfinite(self.values[:, 1])
        # Under 35 days a daily or monthly event lands almost on itself again. So does a year.
        days = np.r_[-330:-34, 35:331]
        self.shifts = np.random.default_rng(seed).choice(days, min(shuffles, len(days)), replace=False) * 86400

    def _measure(self, times: np.ndarray):
        i = np.searchsorted(self.t, times, side="right") - 1
        i = i[(i >= 0) & (times - self.t[np.maximum(i, 0)] < max(900, self.step))]
        i = i[self.usable[i]]
        return len(i), self.values[i].mean(0) if len(i) else np.full(3, np.nan)

    def test(self, events: pd.DataFrame) -> dict:
        """Compare one table of events with moved copies of itself."""
        times = events["time"].dt.as_unit("s").astype("int64").to_numpy()
        count, real = self._measure(times)
        if count < 20:
            return dict(events=count)
        moved = np.array([self._measure(times + s)[1] for s in self.shifts])
        moved = moved[np.isfinite(moved).all(1)]
        out = dict(events=count)
        for k, name in enumerate(MEASURES):
            as_good = (moved[:, k] >= real[k]).sum()
            out |= {name: real[k], f"{name}_random": moved[:, k].mean(),
                    f"{name}_p": (as_good + 1) / (len(moved) + 1)}
        return out


def run_study(prices: pd.DataFrame, tools: list[str], shuffles: int = 400, **options) -> pd.DataFrame:
    """Test several tools. A `p` under 0.05 means luck alone rarely does as well."""
    from .tools import run

    study = Study(prices, shuffles)
    # Events outside the prices let the moved copies cover the whole file as well.
    start, end = study.t[0] - 330 * 86400, study.t[-1] + 330 * 86400
    return pd.DataFrame([dict(tool=name) | study.test(run(name, start, end, **options)) for name in tools])


def verdict(results: pd.DataFrame) -> str:
    """Say in plain words how many results stand out, and how many luck would give."""
    p = results.reindex(columns=[f"{m}_p" for m in MEASURES]).to_numpy(float)
    p = p[np.isfinite(p)]
    if not len(p):
        return "There were too few events to test."
    found, luck = int((p < 0.05).sum()), len(p) * 0.05
    text = f"{found} of {len(p)} checks look special. Luck alone gives about {luck:.0f}."
    chance = sum(comb(len(p), k) * 0.05**k * 0.95 ** (len(p) - k) for k in range(found, len(p) + 1))
    if chance > 0.05:
        return text + " So there is no evidence here that these times matter."
    return text + " That is more than luck usually gives. Test the same tools again on another market."
