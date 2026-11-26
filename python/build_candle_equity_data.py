"""Write the every-red trade ledger, tagged by signal candle, for the candle equity page.

Each record is [seconds since the previous exit, candle slot, net cents], sorted by exit
time. Slot 0 is the 01:00 chart-time candle and slot 45 the 23:30 one. The page
recomputes equity and closed-trade drawdown from these rows, so this script first
checks that the same calculation reproduces the verified period summary.
"""
import json

import numpy as np
import pandas as pd

from analyze_rtl_regression_slope import PERIODS
from run_rtl_every_red import RUN

OUT = RUN / "candle_equity_trades.json"


def closed_dd(t):
    # Same-second exits share one balance observation, as in analyze_rtl_every_red.drawdown.
    eq = t.groupby("exit_time").net_cents.sum().cumsum().to_numpy()
    return (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max() / 100


def main():
    t = pd.read_csv(RUN / "verified_trades.csv")
    signal = pd.to_datetime(t.signal, unit="s")
    t["slot"] = (signal.dt.hour * 60 + signal.dt.minute - 60) // 30
    assert t.slot.between(0, 45).all() and signal.dt.minute.isin([0, 30]).all()
    t = t.sort_values(["exit_time", "signal"]).reset_index(drop=True)
    exit_day = pd.to_datetime(t.exit_time, unit="s")
    summary = pd.read_csv(RUN / "comparison.csv").set_index("period")
    for era, (begin, end) in PERIODS.items():
        # Every trade exits in the session it was submitted, so exit date selects the same rows.
        p = t[(exit_day >= begin) & (exit_day < end)]
        assert len(p) == summary.at[era, "trades"], era
        assert p.net_cents.sum() / 100 == summary.at[era, "net"], era
        assert abs(closed_dd(p) - summary.at[era, "dd"]) < 0.005, era
        print(f"{era:12s} {len(p):6d} trades  net {p.net_cents.sum()/100:10.2f}  dd {closed_dd(p):9.2f}")
    gaps = np.diff(np.r_[t.exit_time.iat[0], t.exit_time.to_numpy()])
    rows = np.c_[gaps, t.slot, t.net_cents].astype(int).tolist()
    rows[0][0] = int(t.exit_time.iat[0])
    with open(OUT, "w") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n")
    print(f"wrote {len(rows)} rows to {OUT} ({OUT.stat().st_size/1e3:.0f} KB)")


if __name__ == "__main__":
    main()
