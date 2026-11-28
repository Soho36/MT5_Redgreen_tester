"""Hold the M30 entry fixed and tighten the stop to a constituent M15 low."""
import numpy as np
import pandas as pd

import compare_m30_m15_split as study
from compare_m15_fallback import parent_slots

OUT = study.OUT / "higher_m15_low"


def stop_overrides(parent, child):
    wide = parent[parent.high - parent.low >= study.LIMIT]
    qualified = []
    for half in (0, 1):
        bar = child.reindex(2 * wide.index + half).set_axis(wide.index)
        qualified.append(bar.low.where(bar.minutes.eq(15) & bar.low.gt(wide.low) & bar.low.lt(wide.high)))
    return pd.concat(qualified, axis=1).max(axis=1).dropna().to_dict()


def annotate(trades, parent, child, adjusted, color):
    keys = parent_slots(trades, parent)
    signal = parent.loc[keys]
    assert ((signal.close < signal.open) if color == "red" else (signal.close > signal.open)).all()
    entry = signal.high.to_numpy()
    low = signal.low.to_numpy()
    np.testing.assert_array_equal(entry, trades.requested)
    np.testing.assert_array_equal(entry, trades.fill)
    trades["parent_range"] = entry - low
    expected = low.copy()
    if adjusted:
        for half in (0, 1):
            bar = child.reindex(2 * keys + half)
            candidate = bar.low.to_numpy()
            use = ((entry - low >= study.LIMIT) & (bar.minutes.to_numpy() == 15) &
                   (candidate < entry) & (candidate > expected))
            expected[use] = candidate[use]
    np.testing.assert_array_equal(expected, trades.sl)
    trades["used_m15"] = expected > low
    trades["risk_points"] = entry - expected
    trades["target_level"] = entry + trades.risk_points
    trades["net"] = (trades.exit_price - trades.fill) * study.engine.POINT_VALUE - study.COST
    targets = trades[trades.reason == "target"]
    closing_slot = targets.exit_time.to_numpy(dtype="datetime64[s]").astype("int64") // 1800
    pos = parent.index.get_indexer(closing_slot)
    assert (pos > 0).all()
    assert (parent.close.iloc[pos - 1].to_numpy() >= targets.target_level).all()
    np.testing.assert_array_equal(parent.open.iloc[pos], targets.exit_price)
    stopped = trades[trades.reason == "sl"]
    np.testing.assert_array_equal(stopped.exit_price, stopped.sl)


def main():
    bars = study.engine.load_minutes(source=study.SOURCE)
    parent, child = study.candles(bars, 30), study.candles(bars, 15)
    stops = stop_overrides(parent, child)
    cutoffs = study.engine.load_cutoffs()
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    for strategy, color in [("rtl", "red"), ("gg", "green")]:
        for policy in ("baseline", "higher_low"):
            adjusted = policy == "higher_low"
            if adjusted:
                trades, _ = study.engine.simulate_m30_ea(bars, cutoffs=cutoffs, signal=color, signal_stops=stops)
            else:
                trades = pd.read_csv(study.OUT / f"{strategy}_baseline_trades.csv",
                                     parse_dates=["submitted", "entry_time", "exit_time"])
                study.verify_native(trades, strategy)
            annotate(trades, parent, child, adjusted, color)
            if adjusted:
                trades.to_csv(OUT / f"{strategy}_trades.csv", index=False)
            for period, (lo, hi) in study.PERIODS.items():
                window = trades[trades.submitted.between(lo, hi, inclusive="left")]
                large = window[window.parent_range >= study.LIMIT]
                results.append(dict(strategy=strategy, policy=policy, period=period,
                                    wide_fills=len(large), equal_100=int(large.parent_range.eq(100).sum()),
                                    median_wide_parent=large.parent_range.median(),
                                    median_wide_risk=large.risk_points.median(),
                                    wide_risk_over_100=int(large.risk_points.gt(100).sum()),
                                    **study.metrics(window)))
            print(strategy, policy, len(trades), flush=True)
    pd.DataFrame(results).to_csv(OUT / "comparison.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
