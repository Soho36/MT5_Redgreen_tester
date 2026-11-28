"""Compare pure M15 and M30 RTL/GG on the same extended history and session clock."""
import numpy as np
import pandas as pd

import compare_m30_m15_split as study
from project_paths import PROJECT_ROOT

OUT = PROJECT_ROOT / "Reports/m15_timeframe_20261128"


def check_trades(t, candles, period, color):
    def previous(times):
        slot = times.to_numpy(dtype="datetime64[s]").astype("int64") // (60 * period)
        pos = candles.index.get_indexer(slot)
        assert (pos > 0).all()
        return candles.iloc[pos - 1]
    sig = previous(t.submitted)
    assert ((sig.close > sig.open) if color == "green" else (sig.close < sig.open)).all()
    np.testing.assert_array_equal(sig.high, t.fill)
    np.testing.assert_array_equal(sig.low, t.sl)
    stopped = t[t.reason == "sl"]
    np.testing.assert_array_equal(stopped.exit_price, stopped.sl)
    target = t[t.reason == "target"]
    assert (previous(target.exit_time).close.to_numpy() >= (2 * target.fill - target.sl)).all()
    assert (t.entry_time >= t.submitted).all() and (t.exit_time >= t.entry_time).all()


def main():
    bars = study.engine.load_minutes(source=study.SOURCE)
    OUT.mkdir(parents=True, exist_ok=True)
    result = []
    for period in (15, 30):
        candles = study.candles(bars, period)
        for strategy, color in [("RTL", "red"), ("GG", "green")]:
            t, _ = study.engine.simulate_m30_ea(bars, cutoffs=study.engine.load_cutoffs(),
                                                signal=color, bar_minutes=period)
            check_trades(t, candles, period, color)
            if period == 30:
                ref = pd.read_csv(study.OUT / f"{strategy.lower()}_baseline_trades.csv",
                                  parse_dates=["submitted", "entry_time", "exit_time"])
                pd.testing.assert_frame_equal(t, ref[t.columns], check_dtype=False)
                study.verify_native(t, strategy.lower())
            t["gross"] = (t.exit_price - t.fill) * study.engine.POINT_VALUE
            t["net"] = t.gross - study.COST
            t.to_csv(OUT / f"{strategy.lower()}_m{period}_trades.csv", index=False)
            for label, (lo, hi) in study.PERIODS.items():
                sample = t[t.submitted.between(lo, hi, inclusive="left")]
                bal = np.r_[0, sample.net.cumsum()]
                result.append(dict(strategy=strategy, minutes=period, era=label, trades=len(sample),
                                   gross=sample.gross.sum(), commissions=len(sample)*study.COST,
                                   net=sample.net.sum(), closed_dd=(np.maximum.accumulate(bal)-bal).max(),
                                   break_even_round_trip=sample.gross.mean(), win_pct=100*sample.net.gt(0).mean()))
            print(strategy, period, len(t), flush=True)
    pd.DataFrame(result).to_csv(OUT / "comparison.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
