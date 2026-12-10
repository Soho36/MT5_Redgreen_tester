"""RR 1 trades marked at the same clock time after the fill, RTL against GG (2026-12-11).

Follow-up to compare_small_targets.py. Its edge profile marks trades at M30 closes, but RTL fills
later in its bar than GG (a median 21 minutes before the bar closes, against 28), so at the
fill-bar close an RTL trade has been open for less time. Here every RR 1 trade is marked at the
close of the minute 1, 5, 10, 15, 30, 60, 120 and 240 minutes after its fill minute: open trades
at that minute's close, finished trades at their gross R. The RTL-minus-GG gap gets a 95% interval
from resampling whole sessions, because trades on the same day move together. Reads the trade
files and the minute cache that compare_small_targets.py wrote and writes equal_time.csv next to
them.
"""
import numpy as np
import pandas as pd

from compare_small_targets import CACHE, MAIN, RUN, period

OFFSETS = (0, 4, 9, 14, 29, 59, 119, 239)   # minutes after the fill minute; 0 = its own close
EPOCH = pd.Timestamp("1970-01-01")
N_BOOT = 2000


def minute_of(stamps):
    """Minutes since 1970 of each timestamp's minute."""
    return ((pd.to_datetime(stamps).dt.floor("min") - EPOCH) // pd.Timedelta(minutes=1)).to_numpy()


def marks(trades, t, close, k):
    """Each trade's R at the close of minute k after its fill minute (k=None: its final R).

    t holds the minute bars' minutes since 1970, sorted, and close their closes. A trade that
    exits before that close counts at its result; a missing minute takes the last close before it.
    """
    r = trades["r"].to_numpy()
    if k is None:
        return r
    fill_min, exit_min = minute_of(trades["entry_time"]), minute_of(trades["exit_time"])
    i = np.searchsorted(t, fill_min + k, side="right") - 1
    open_r = (close[i] - trades["fill"].to_numpy()) / trades["risk"].to_numpy()
    return np.where(exit_min > fill_min + k, open_r, r)


def stopped_by(trades, k):
    """Share of trades stopped out by the close of minute k after the fill minute (None: at all)."""
    sl = trades["reason"].eq("sl").to_numpy()
    if k is None:
        return sl.mean()
    return (sl & (minute_of(trades["exit_time"]) <= minute_of(trades["entry_time"]) + k)).mean()


def gap_interval(rtl, gg, k, t, close, n_boot=N_BOOT, seed=1):
    """RTL minus GG mean R at mark k, with a 95% interval from resampling whole sessions."""
    sums = [pd.Series(marks(x, t, close, k), index=x["session"].to_numpy())
            .groupby(level=0).agg(["sum", "count"]) for x in (rtl, gg)]
    a = sums[0].join(sums[1], how="outer", lsuffix="_rtl", rsuffix="_gg").fillna(0.0).to_numpy()
    w = np.random.default_rng(seed).multinomial(len(a), np.full(len(a), 1 / len(a)), size=n_boot)
    s = w @ a
    lo, hi = np.percentile(s[:, 0] / s[:, 1] - s[:, 2] / s[:, 3], [2.5, 97.5])
    return a[:, 0].sum() / a[:, 1].sum() - a[:, 2].sum() / a[:, 3].sum(), lo, hi


def main():
    z = np.load(CACHE)
    t, close = z["day"] * 1440 + z["minute"], z["c"]
    assert np.all(np.diff(t) > 0)
    trades = {s: pd.read_csv(RUN / f"trades_{s.lower()}_1.0.csv") for s in ("RTL", "GG")}
    rows = []
    for name in MAIN:
        p = {s: period(x, name) for s, x in trades.items()}
        for s, x in p.items():
            left = 30 - minute_of(x["entry_time"]) % 30
            print(f"{name} {s}: {len(x)} trades, median {np.median(left):.0f} minutes left in the fill bar")
        for k in OFFSETS + (None,):
            row = {"period": name, "minutes": "final" if k is None else k + 1}
            for s, x in p.items():
                v = marks(x, t, close, k)
                row[f"{s}_r"] = v.mean()
                row[f"{s}_in_profit"] = (v > 0).mean()
                row[f"{s}_stopped"] = stopped_by(x, k)
            row["gap"], row["gap_lo"], row["gap_hi"] = gap_interval(p["RTL"], p["GG"], k, t, close)
            rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(RUN / "equal_time.csv", index=False)
    print(out.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
