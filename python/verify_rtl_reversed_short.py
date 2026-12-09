"""Audit sell-only exposure, stop triggers and next-quote target covers against the independent study."""
import numpy as np
import pandas as pd

from rtl_weekly_engine import CUTOFF, load_cutoffs
from rtl_independent_reversals import OUT
from rtl_sell_limit_fade import CACHE, COST, TICK, POINT_VALUE
from run_rtl_reversed_short import RUN, TAG


def main():
    deals = pd.read_csv(RUN / (TAG + "_deals.tsv"), sep="\t")
    sell = deals.side.eq(1)
    assert deals.volume.eq(1).all() and deals.inout.eq((~sell).astype(int)).all()
    exposure = sell.map({True: 1, False: -1}).cumsum()
    assert exposure.min() >= 0 and exposure.iloc[-1] == 0
    opens = deals[sell].set_index("order")
    covers = deals[~sell].copy()
    assert covers.comment.str.fullmatch(r"[stf]\d+").all()
    covers.index = covers.comment.str.slice(1).astype(int)
    assert covers.index.is_unique and opens.index.is_unique
    np.testing.assert_array_equal(opens.index.sort_values(), covers.index.sort_values())
    t = pd.DataFrame(dict(entry_time=pd.to_datetime(opens.time, unit="s"), fill=opens.price,
                          exit_time=pd.to_datetime(covers.time, unit="s"), exit_price=covers.price,
                          kind=covers.comment.str[0])).sort_values("entry_time").reset_index(drop=True)
    ref = pd.read_csv(OUT / "reversed_trades.csv", parse_dates=["entry_time", "exit_time"])
    assert len(t) == len(ref), (len(t), len(ref))
    np.testing.assert_array_equal(t.entry_time.dt.floor("min"), ref.entry_time.dt.floor("min"))
    np.testing.assert_array_equal(t.fill, ref.fill)

    # Replace each idealized target fill with the first quote on the next bar.
    # A resting stop at that open has priority, followed by session flatten.
    price = ref.exit_price.copy()
    time = ref.exit_time.dt.floor("min").copy()
    kind = ref.reason.map({"sl": "s", "flatten": "f", "fallback": "f", "target": "t"})
    target = ref.reason.eq("target")
    with np.load(CACHE) as bars:
        minute = bars["day"] * 1440 + bars["minute"]
        close_minute = ref.loc[target, "exit_time"].to_numpy("datetime64[m]").astype("int64")
        i = minute.searchsorted(close_minute, side="right")
        bid = bars["o"][i]
        stops = ref.loc[target, "sl"].to_numpy()
        cutoffs = load_cutoffs()
        cutoff = np.array([cutoffs.get(d, CUTOFF) for d in bars["date"][i]])
        flatten = (minute[i] // 1440 != close_minute // 1440) | (bars["minute"][i] // 30 * 30 >= cutoff)
        price.loc[target] = np.where(bid >= stops, stops, bid + TICK)
        time.loc[target] = pd.to_datetime(minute[i], unit="m").to_numpy()
        kind.loc[target] = np.where(bid >= stops, "s", np.where(flatten, "f", "t"))
    np.testing.assert_array_equal(t.exit_time.dt.floor("min"), time)
    np.testing.assert_array_equal(t.exit_price, price)
    np.testing.assert_array_equal(t.kind, kind)
    t["net_dollars"] = (t.fill - t.exit_price) * POINT_VALUE - COST
    print("Verified", len(t), "shorts, peak volume", exposure.max(), "MNQ")
    for start in ["2010", "2016", "2020"]:
        sub = t[t.entry_time >= pd.Timestamp(start)]
        print(start, len(sub), "net USD", round(sub.net_dollars.sum(), 2))
    t.to_csv(RUN / "verified_shorts.csv", index=False)


if __name__ == "__main__":
    main()
