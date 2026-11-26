"""Write the every-red (RTL) and every-green (GG) ledgers, tagged by signal candle, for the candle equity page.

Each record is [seconds since the previous exit, candle slot, net cents], sorted by exit
time. Slot 0 is the 01:00 chart-time candle and slot 45 the 23:30 one. The page
recomputes equity and closed-trade drawdown from these rows, so this script first
checks that the same calculation reproduces each run's verified period summary, and
that the two ledgers together reproduce the one-account totals.
"""
import json

import numpy as np
import pandas as pd

from analyze_rtl_regression_slope import PERIODS
from run_gg_every_green import RUN as GG_RUN
from run_rtl_every_red import RUN as RTL_RUN

RUNS = {"RTL every red": RTL_RUN, "GG every green": GG_RUN}
# Both ledgers in one account, from the account comparison of 2026-11-26.
BOTH = {"2016-19": (25907, 1713365, 4942.75), "2020-Sep26": (45519, 12275605, 19941.85)}


def closed_dd(t):
    # Same-second exits share one balance observation, as in analyze_rtl_every_red.drawdown.
    eq = t.groupby("exit_time").net_cents.sum().cumsum().to_numpy()
    return (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max() / 100


def ledger(run):
    t = pd.read_csv(run / "verified_trades.csv")
    signal = pd.to_datetime(t.signal, unit="s")
    t["slot"] = (signal.dt.hour * 60 + signal.dt.minute - 60) // 30
    assert t.slot.between(0, 45).all() and signal.dt.minute.isin([0, 30]).all()
    t = t.sort_values(["exit_time", "signal"]).reset_index(drop=True)
    t["exit_day"] = pd.to_datetime(t.exit_time, unit="s")
    return t


def period(t, era):
    # Every trade exits in the session it was submitted, so exit date selects the same rows.
    begin, end = PERIODS[era]
    return t[(t.exit_day >= begin) & (t.exit_day < end)]


def main():
    ledgers = {}
    for name, run in RUNS.items():
        t = ledgers[name] = ledger(run)
        summary = pd.read_csv(run / "comparison.csv").set_index("period")
        for era in PERIODS:
            p = period(t, era)
            assert len(p) == summary.at[era, "trades"], (name, era)
            assert p.net_cents.sum() / 100 == summary.at[era, "net"], (name, era)
            assert abs(closed_dd(p) - summary.at[era, "dd"]) < 0.005, (name, era)
            print(f"{name:15s} {era:12s} {len(p):6d} trades  net {p.net_cents.sum()/100:10.2f}  dd {closed_dd(p):9.2f}")
        out = run / "candle_equity_trades.json"
        gaps = np.diff(np.r_[t.exit_time.iat[0], t.exit_time.to_numpy()])
        rows = np.c_[gaps, t.slot, t.net_cents].astype(int).tolist()
        rows[0][0] = int(t.exit_time.iat[0])
        with open(out, "w") as fh:
            fh.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n")
        print(f"wrote {len(rows)} rows to {out} ({out.stat().st_size/1e3:.0f} KB)")
    both = pd.concat(ledgers.values())
    for era, (trades, cents, dd) in BOTH.items():
        p = period(both, era)
        assert (len(p), p.net_cents.sum()) == (trades, cents), era
        assert abs(closed_dd(p) - dd) < 0.005, era
        print(f"{'Both':15s} {era:12s} {len(p):6d} trades  net {cents/100:10.2f}  dd {closed_dd(p):9.2f}")


if __name__ == "__main__":
    main()
