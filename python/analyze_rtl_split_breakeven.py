"""Replay the breakeven runner and reconcile the other exits with the manual MT5 runs."""
import numpy as np
import pandas as pd

from analyze_rtl_split_exit import check_native, load_control, split_exits
from compare_small_targets import CACHE, CAP, PERIODS, POINT, SOURCE
from project_paths import PROJECT_ROOT
from rtl_weekly_engine import load_cutoffs, load_minutes, simulate_m30_ea

RUN = PROJECT_ROOT / "Reports/rtl_split_breakeven_20261210"
MANUAL = {  # 2020 onward: two-contract entries, gross dollars, maximal balance drawdown
    "both 0.1R": (14324, 83320, 6221), "split": (10764, 69949.5, 10111.5),
    "both 1R": (10764, 81966, 13340),
}


def exit_legs(p):
    early = p["first_price"].fillna(p.exit_price) if "first_price" in p else p.exit_price
    time = p["first_time"].fillna(p.exit_time) if "first_time" in p else p.exit_time
    return pd.concat([pd.DataFrame({"time": t, "gross": (price - p.fill) * POINT})
                      for t, price in ((time, early), (p.exit_time, p.exit_price))])


def metrics(p, cost):
    legs = exit_legs(p)
    realized = (legs.gross - cost).groupby(legs.time).sum()
    balance = np.r_[0, realized.cumsum()]
    dd = (np.maximum.accumulate(balance) - balance).max()
    return dict(entries=len(p), gross=legs.gross.sum(), rt_cost=cost, net=balance[-1],
                realized_dd=dd, profit_dd=balance[-1] / dd)


def main():
    bars = load_minutes(cache=CACHE, source=SOURCE)
    base = load_control(1.0)
    original = split_exits(base, bars)
    be, _ = simulate_m30_ea(bars, rr=1, cutoffs=load_cutoffs(), candle_range=CAP, breakeven_partial_rr=0.1)
    be = be.loc[be.reason.ne("end_of_data")].copy()
    be["session"] = be.submitted.dt.normalize()
    rows = []
    for label, frame in (("both 0.1R", load_control(0.1)), ("split", original),
                         ("split BE", be), ("both 1R", base)):
        for era, (start, end) in PERIODS.items():
            p = frame[frame.session.ge(start) & frame.session.lt(end)]
            for cost in (0, 0.50, 1.0, 1.05):
                row = metrics(p, cost)
                if label in MANUAL and start == "2020-01-01" and cost == 0:
                    np.testing.assert_allclose([row["entries"], row["gross"], row["realized_dd"]],
                                               MANUAL[label], atol=0.01, rtol=0)
                rows.append(dict(period=era, strategy=label, **row))
    out = pd.DataFrame(rows)
    RUN.mkdir(parents=True, exist_ok=True)
    out.to_csv(RUN / "comparison.csv", index=False, float_format="%.4f")
    be.to_csv(RUN / "breakeven_trades.csv", index=False)
    print(out[out.rt_cost.isin([0.5, 1.0])].round(2).to_string(index=False))
    recent = be[be.session.ge("2020-01-01")]
    verified = check_native(recent.assign(first_time=recent.first_time.fillna(recent.exit_time),
                                          first_price=recent.first_price.fillna(recent.exit_price)),
                            RUN / "rtl_split_be_verified_20261210_deals.tsv")
    assert len(verified) == len(recent)
    partial = recent[recent.first_price.notna()]
    stopped = partial[partial.reason.isin(["breakeven", "breakeven_at_partial"])]
    print("Recent entries, partials, runner stops, already at/below entry on partial:",
          len(recent), len(partial), len(stopped), stopped.reason.eq("breakeven_at_partial").sum())
    matched = stopped.merge(base, on=["submitted", "entry_time", "fill", "sl"], validate="one_to_one",
                            suffixes=("_be", "_original"))
    print("Original outcomes for the stopped runners with matching entries:")
    print(matched.groupby("reason_original").size())


if __name__ == "__main__":
    main()
