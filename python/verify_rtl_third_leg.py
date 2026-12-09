"""Reconcile native deals by original signal candle, including overlapping entries."""
import numpy as np
import pandas as pd

from rtl_third_leg import OUT, COST, POINT_VALUE, load_quote_index, load_cutoffs, session_exits, long_exit
from run_rtl_third_leg import JOBS, RUN


def main():
    ref = pd.read_csv(OUT / "third_leg_trades.csv", parse_dates=["signal_submitted", "entry_time", "exit_time"])
    index = load_quote_index()
    sessions = session_exits(index, load_cutoffs())
    slots = index.minute_epoch[index.starts] // 1800
    j = slots.searchsorted(ref.signal_submitted.to_numpy("datetime64[s]").astype("int64") // 1800)
    ref.index = slots[j - 1] * 1800
    assert ref.index.is_unique
    for tag, ratio in JOBS.items():
        deals = pd.read_csv(RUN / (tag + "_deals.tsv"), sep="\t")
        buy = deals.side.eq(0)
        assert deals.volume.eq(1).all() and deals.inout.eq((~buy).astype(int)).all()
        exposure = buy.map({True: 1, False: -1}).cumsum()
        assert exposure.min() >= 0 and exposure.iloc[-1] == 0
        opens = deals[buy].set_index("order")
        exits = deals[~buy].copy()
        assert opens.comment.str.fullmatch(r"b\d+").all() and exits.comment.str.fullmatch(r"[stf]\d+").all()
        exits.index = exits.comment.str[1:].astype(int)
        assert exits.index.is_unique and opens.index.is_unique
        np.testing.assert_array_equal(exits.index.sort_values(), opens.index.sort_values())
        t = pd.DataFrame(dict(signal=opens.comment.str[1:].astype(int),
                              entry_time=pd.to_datetime(opens.time, unit="s"), fill=opens.price,
                              exit_time=pd.to_datetime(exits.time, unit="s"), exit_price=exits.price,
                              reason=exits.comment.str[0]))
        t = t.set_index("signal").sort_index()
        np.testing.assert_array_equal(t.index, ref.index.sort_values())
        expected = ref.loc[t.index].copy()
        np.testing.assert_array_equal(t.entry_time, expected.entry_time)
        np.testing.assert_array_equal(t.fill, expected.fill)
        if ratio != 1.0:
            outcomes = [long_exit(index, sessions, r.entry_time, r.fill, r.sl, ratio) for r in expected.itertuples()]
            times, prices, reasons = zip(*outcomes)
            expected["exit_time"] = pd.to_datetime(times, unit="s")
            expected["exit_price"] = prices
            expected["reason"] = reasons
        np.testing.assert_array_equal(t.exit_price, expected.exit_price)
        np.testing.assert_array_equal(t.exit_time.dt.floor("min"), expected.exit_time.dt.floor("min"))
        np.testing.assert_array_equal(t.reason, expected.reason.map({"sl": "s", "flatten": "f", "fallback": "f", "target": "t"}))
        net = (t.exit_price - t.fill) * POINT_VALUE - COST
        print(f"{ratio:g}R: {len(t):,} verified longs, peak {exposure.max()}, net after costs ${net.sum():,.2f}")


if __name__ == "__main__":
    main()
