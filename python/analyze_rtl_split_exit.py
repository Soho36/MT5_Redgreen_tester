"""Replay the first exit on each existing 1R RTL entry and check against MT5 deals."""
import numpy as np
import pandas as pd

from compare_small_targets import CACHE, COST, PERIODS, POINT, RUN as BASE, SOURCE
from project_paths import PROJECT_ROOT
from rtl_weekly_engine import load_minutes

RUN = PROJECT_ROOT / "Reports/rtl_split_exit_20261210"


def load_control(rr):
    return pd.read_csv(BASE / f"trades_rtl_{rr:.1f}.csv",
                       parse_dates=["session", "submitted", "entry_time", "exit_time"])


def split_exits(base, bars):
    """A surviving runner occupies the entry slot until the ordinary 1R exit."""
    minute = bars["day"] * 1440 + bars["minute"]
    first = np.flatnonzero(np.r_[True, np.diff(minute // 30) != 0])
    times = (minute[first[1:]] * 60).astype("datetime64[s]")
    closes = bars["c"][first[1:] - 1]
    opens = bars["o"][first[1:]]
    entries = base.entry_time.to_numpy("datetime64[s]")
    exits = base.exit_time.to_numpy("datetime64[s]")
    early_times, early_prices = exits.copy(), base.exit_price.to_numpy(copy=True)
    starts = times.searchsorted(entries)
    ends = times.searchsorted(exits)  # At the final exit both legs get the same price.
    targets = (base.fill + 0.1 * base.risk).to_numpy()
    for i, (start, end) in enumerate(zip(starts, ends)):
        hits = np.flatnonzero(closes[start:end] >= targets[i])
        if hits.size:
            j = start + hits[0]
            early_times[i], early_prices[i] = times[j], opens[j]
    return base.assign(first_time=early_times, first_price=early_prices)


def check_native(split, deals_path=RUN / "rtl_split_20261210_deals.tsv"):
    deals = pd.read_csv(deals_path, sep="\t")
    deals["time"] = pd.to_datetime(deals.time, unit="s")
    buys = deals[deals.side.eq(0)].reset_index(drop=True)
    sells = deals[deals.side.eq(1)]
    assert len(buys) + len(sells) == len(deals)
    assert buys.position.is_unique and buys.volume.eq(2).all() and sells.volume.isin([1, 2]).all()
    # Allow the tester its startup warmup before its first native order.
    s = split[split.entry_time.dt.floor("min") >= buys.time.iloc[0].floor("min")].reset_index(drop=True)
    assert len(s) == len(buys), (len(s), len(buys))
    np.testing.assert_array_equal(buys.time.dt.floor("min"), s.entry_time.dt.floor("min"))
    np.testing.assert_array_equal(buys.price, s.fill)
    legs = sells.loc[sells.index.repeat(sells.volume.astype(int))].reset_index(drop=True)
    np.testing.assert_array_equal(legs.position, np.repeat(buys.position, 2))
    for offset, times, prices in ((0, s.first_time, s.first_price), (1, s.exit_time, s.exit_price)):
        native = legs.iloc[offset::2]
        np.testing.assert_array_equal(native.time.dt.floor("min"), times.dt.floor("min"))
        np.testing.assert_array_equal(native.price, prices)
    gross = ((s.first_price + s.exit_price - 2*s.fill) * POINT).sum()
    np.testing.assert_allclose(sells.profit.sum(), gross, rtol=0, atol=0.01)
    print(f"Native check: {len(s):,} two-contract entries and {len(legs):,} contract exits.")
    return s


def metrics(p, split):
    early_net = (p.first_price - p.fill) * POINT - COST if split else p.net
    position_net = early_net + p.net
    if split:
        realized = pd.concat([pd.Series(early_net.to_numpy(), index=p.first_time),
                              pd.Series(p.net.to_numpy(), index=p.exit_time)]).groupby(level=0).sum()
    else:
        realized = pd.Series(position_net.to_numpy(), index=p.exit_time).groupby(level=0).sum()
    equity = np.r_[0, realized.cumsum()]
    return dict(entries=len(p), net=round(position_net.sum(), 2),
                realized_dd=round((np.maximum.accumulate(equity) - equity).max(), 2),
                win_pct=round(100 * position_net.gt(0).mean(), 2),
                first_exited_earlier=int((p.first_time < p.exit_time).sum()) if split else 0)


def main():
    base = load_control(1.0)
    split = check_native(split_exits(base, load_minutes(cache=CACHE, source=SOURCE)))
    small = load_control(0.1)
    rows = []
    for era, (start, stop) in PERIODS.items():
        for label, frame in (("both 0.1R", small), ("split", split), ("both 1R", base)):
            p = frame[(frame.session >= start) & (frame.session < stop) &
                      (frame.entry_time >= split.entry_time.iloc[0])]
            rows.append(dict(period=era, exits=label, **metrics(p, label == "split")))
    summary = pd.DataFrame(rows)
    summary.to_csv(RUN / "summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
