"""Compare the original M30 signals with a strict 10-index-point minimum on NQ."""
import numpy as np
import pandas as pd

import compare_m30_m15_split as study

DOCS = study.OUT.parents[1] / "docs/baseline/m30-m15-split"
YEARS = {str(y): (f"{y}-01-01", f"{y + 1}-01-01") for y in range(2010, 2027)}
PERIODS = {**study.PERIODS, "2010-16 inclusive": ("2010-06-07", "2017-01-01"),
           "2020 onward": ("2020-01-01", "2026-11-14"), **YEARS}


def closed_dd(t):
    balance = np.r_[0, t.net.cumsum()]
    return (np.maximum.accumulate(balance) - balance).max()


def main():
    bars = study.engine.load_minutes(source=study.SOURCE)
    parent = study.candles(bars, 30)
    small = (parent.high - parent.low) < 10
    skips = set(parent.index[small])
    signal_time = pd.to_datetime(parent.index.to_numpy() * 1800, unit="s")
    cutoffs = study.engine.load_cutoffs()
    results = []
    for st, color in [("rtl", "red"), ("gg", "green")]:
        base = pd.read_csv(study.OUT / f"{st}_baseline_trades.csv", parse_dates=["submitted", "entry_time", "exit_time"])
        study.verify_native(base, st)
        filtered, _ = study.engine.simulate_m30_ea(bars, cutoffs=cutoffs, signal=color, signal_skips=skips)
        prior = parent.index.get_indexer(filtered.submitted.to_numpy(dtype="datetime64[s]").astype("int64") // 1800) - 1
        assert (prior >= 0).all()
        np.testing.assert_array_equal(parent.high.iloc[prior], filtered.requested)
        np.testing.assert_array_equal(parent.low.iloc[prior], filtered.sl)
        filtered["parent_range"] = filtered.requested - filtered.sl
        assert filtered.parent_range.ge(10).all() and filtered.parent_range.eq(10).any()
        filtered["net"] = (filtered.exit_price - filtered.fill) * study.engine.POINT_VALUE - study.COST
        for label, (lo, hi) in PERIODS.items():
            dates = (signal_time >= lo) & (signal_time < hi)
            b = base[base.submitted.between(lo, hi, inclusive="left")]
            f = filtered[filtered.submitted.between(lo, hi, inclusive="left")]
            tiny = b[b.parent_range < 10]
            rest = b[b.parent_range >= 10]
            assert np.isclose(tiny.net.sum() + rest.net.sum(), b.net.sum())
            cols = ["submitted","requested","sl","entry_time","fill","exit_time","exit_price","reason"]
            same = b[cols].reset_index(drop=True).equals(f[cols].astype(b[cols].dtypes).reset_index(drop=True))
            results.append(dict(strategy=st, period=label, all_m30_bars=dates.sum(), sub10_bars=(dates & small).sum(),
                                baseline_trades=len(b), sub10_fills=len(tiny), sub10_gross=tiny.net.sum()+len(tiny)*study.COST,
                                sub10_net=tiny.net.sum(), other_baseline_net=rest.net.sum(), baseline_net=b.net.sum(),
                                filtered_trades=len(f), filtered_net=f.net.sum(), net_change=f.net.sum()-b.net.sum(),
                                baseline_dd=closed_dd(b), filtered_dd=closed_dd(f), identical_trades=same))
    summary = pd.DataFrame(results)
    summary.to_csv(DOCS / "sub10_comparison.csv", index=False, float_format="%.2f")
    print(summary[summary.period.isin(["2010-16 inclusive", "2020 onward", "2025", "2026", "Nov 2-13 2026","2010-15","2016-19","Full history"])].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
