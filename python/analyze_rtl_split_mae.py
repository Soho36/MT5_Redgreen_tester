"""Verify the native RTL runner sizing runs against the signal bars and session balances."""
import numpy as np
import pandas as pd

from analyze_rtl_split_exit import check_native, load_control, split_exits
from compare_propfirm_legacy_mae import allowance, FLOOR_CENTS
from compare_small_targets import CACHE, POINT, SOURCE
from project_paths import PROJECT_ROOT
from rtl_weekly_engine import load_minutes

RUN = PROJECT_ROOT / "Reports/rtl_split_mae_20261217"
FEE_CENTS = 51


def signal_bars(bars):
    minute = bars["day"] * 1440 + bars["minute"]
    first = np.flatnonzero(np.r_[True, np.diff(minute // 30) != 0])
    closes = bars["c"][first[1:] - 1]
    red = closes < bars["o"][first[:-1]]
    # A stop triggered on the opening quote precedes that bar's EA callback.
    return pd.DataFrame({
        "submitted": pd.to_datetime(minute[first[1:]], unit="m"),
        "high": np.maximum.reduceat(bars["h"], first)[:-1],
        "low": np.minimum.reduceat(bars["l"], first)[:-1],
    })[red]


def native(mode, signals):
    folder = RUN / "25k" if mode == 3 else RUN
    deals = pd.read_csv(folder / f"rtl_split_mae_20261217_{mode}_deals.tsv", sep="\t")
    deals["time"] = pd.to_datetime(deals.time, unit="s")
    assert deals.time.is_monotonic_increasing and deals.volume.isin([1, 2]).all()
    assert deals.side.isin([0, 1]).all()
    deals["cash"] = (deals.profit * 100).round().astype(int) - FEE_CENTS * deals.volume.astype(int)
    daily = deals.groupby(deals.time.dt.normalize()).cash.sum()
    opening = daily.cumsum() - daily
    equity = np.r_[0, deals.groupby("time").cash.sum().cumsum()]
    buys = deals[deals.side.eq(0)]
    sells = deals[deals.side.eq(1)]
    assert buys.position.is_unique
    np.testing.assert_array_equal(buys.position.repeat(buys.volume.astype(int)),
                                  sells.position.repeat(sells.volume.astype(int)))
    entries = pd.merge_asof(buys, signals, left_on="time", right_on="submitted", allow_exact_matches=False)
    np.testing.assert_array_equal(entries.price, entries.high)
    entries["risk_two"] = 2 * POINT * (entries.high - entries.low)
    entries["opening_cents"] = entries.time.dt.normalize().map(opening)
    entries["limit"] = entries.opening_cents.map(lambda c: allowance(c, "30pct")) / 100
    if mode in (2, 3):
        entries["limit"] = FLOOR_CENTS / 100 if mode == 2 else 450
    if mode:
        np.testing.assert_array_equal(entries.volume, np.where(entries.risk_two > entries.limit, 1, 2))
        assert (entries.risk_two * entries.volume / 2 <= entries.limit).all()
    else:
        assert entries.volume.eq(2).all()
    entries["net"] = entries.position.map(deals.groupby("position").cash.sum()) / 100
    entries["first_exit"] = entries.position.map(sells.groupby("position").time.first())
    entries["first_price"] = entries.position.map(sells.groupby("position").price.first())
    entries["last_exit"] = entries.position.map(sells.groupby("position").time.last())
    singles = entries[entries.volume.eq(1)]
    np.testing.assert_array_equal(singles.first_exit, singles.last_exit)
    np.testing.assert_array_equal(singles.net.round(2),
                                  ((singles.first_price - singles.price) * POINT - 2 * FEE_CENTS / 100).round(2))
    dd = (np.maximum.accumulate(equity) - equity).max()
    stats = dict(entries=len(entries), singles=int(entries.volume.eq(1).sum()),
                 net=equity[-1] / 100, realized_dd=dd / 100, profit_dd=equity[-1] / dd,
                 worst_position=entries.net.min(), max_risk=(entries.risk_two * entries.volume / 2).max())
    return entries.set_index("time"), stats


def main():
    bars = load_minutes(cache=CACHE, source=SOURCE)
    signals = signal_bars(bars)
    base = load_control(1.0)
    split = split_exits(base[base.session.ge("2020-01-01")], bars)
    assert len(check_native(split, RUN / "rtl_split_mae_20261217_0_deals.tsv")) == len(split)
    runs, summary = {}, {}
    for mode, name in [(0, "always"), (1, "retained"), (2, "fixed_750"),
                       (3, "fixed_450"), ("fresh", "fresh_nov02")]:
        runs[name], summary[name] = native(mode, signals)
    control, retained, fixed = runs["always"], runs["retained"], runs["fixed_750"]
    pd.testing.assert_frame_equal(control, retained)
    fresh = runs["fresh_nov02"]
    recent_control = control.loc["2026-11-02":]
    pd.testing.assert_index_equal(recent_control.index, fresh.index)
    np.testing.assert_array_equal(recent_control.price, fresh.price)
    # All control entries are still present in the $750 sample.
    aligned = fixed.loc[control.index]
    pd.testing.assert_frame_equal(control[["price", "first_exit", "first_price"]],
                                  aligned[["price", "first_exit", "first_price"]])
    reduced = aligned.volume.eq(1)
    np.testing.assert_array_equal(control.net[~reduced], aligned.net[~reduced])
    extra = fixed[~fixed.index.isin(control.index)]
    wide = control[reduced].copy()
    wide["fixed_net"] = aligned.net[reduced]
    wide["change"] = wide.fixed_net - wide.net
    assert round(wide.change.sum() + extra.net.sum(), 2) == round(fixed.net.sum() - control.net.sum(), 2)
    results = pd.DataFrame.from_dict(summary, orient="index")
    results.to_csv(RUN / "comparison.csv", float_format="%.4f")
    wide.to_csv(RUN / "wide_entries.csv", float_format="%.2f")
    extra.to_csv(RUN / "additional_entries.csv", float_format="%.2f")
    print(results.round(2).to_string())
    print(f"November 2 through December 4 control net {recent_control.net.sum():.2f}")
    print(fresh[fresh.volume.eq(1)][["risk_two", "limit", "net"]].to_string())
    print(f"Reduced positions {wide.change.sum():+.2f}, extra entries {len(extra)} for {extra.net.sum():+.2f}")
    small = runs["fixed_450"]
    common = small.index.intersection(control.index)
    fields = ["price", "low", "first_exit", "first_price"]
    pd.testing.assert_frame_equal(small.loc[common, fields], control.loc[common, fields])
    both = common[small.loc[common, "volume"].eq(2)]
    np.testing.assert_array_equal(small.loc[both, "net"], control.loc[both, "net"])
    delta = small.net.subtract(control.net, fill_value=0)
    assert round(delta.sum(), 2) == round(small.net.sum() - control.net.sum(), 2)
    print("Fixed $450 contribution from shared, added and missed entries:")
    for group in (common, small.index.difference(common), control.index.difference(common)):
        print(len(group), round(delta.loc[group].sum(), 2))
    yearly = pd.DataFrame({name: frame.net.groupby(frame.index.year).sum()
                           for name, frame in runs.items() if name in ("always", "fixed_750", "fixed_450")})
    yearly["singles_450"] = small.volume.eq(1).groupby(small.index.year).sum()
    yearly["entries_450"] = small.groupby(small.index.year).size()
    yearly.to_csv(RUN / "25k/yearly.csv", float_format="%.2f", index_label="year")
    small.to_csv(RUN / "25k/entries.csv", float_format="%.2f")
    print(yearly.round(2).to_string())
    print("Fixed $450 from Nov 2:", round(small.loc["2026-11-02":].net.sum(), 2))


if __name__ == "__main__":
    main()
