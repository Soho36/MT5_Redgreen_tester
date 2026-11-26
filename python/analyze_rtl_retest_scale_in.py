"""Rebuild scale-in eligibility and first fills from M1 data, and reconcile both native baskets."""
import json

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from analyze_rtl_regression_slope import PERIODS, SYMBOL, metrics
from analyze_rtl_vwap_cross import parse_report
from audit_granularity_ledgers import reconcile_totals
from prepare_rtl_cost_floor import sha
from prepare_rtl_retest_scale_in import ARMS, BASE, CONTROL, RUN, tag
from rtl_sell_limit_fade import CACHE


def minute_context(bars):
    minute = bars["day"] * 1440 + bars["minute"]
    slot = minute // 30
    first = np.flatnonzero(np.r_[True, slot[1:] != slot[:-1]])
    last = np.r_[first[1:] - 1, len(slot) - 1]
    cutoffs = e.load_cutoffs()
    m30 = pd.DataFrame(dict(first_min=minute[first], open=bars["o"][first], close=bars["c"][last],
                            high=np.maximum.reduceat(bars["h"], first),
                            cutoff=[cutoffs.get(d, e.CUTOFF) for d in bars["date"][first]]), index=slot[first])
    return minute, m30


def expected_orders(base, m30, veto):
    breakout = base.entry_time.to_numpy("datetime64[m]").astype("int64") // 30
    decision = breakout + 2
    confirm = m30.reindex(breakout + 1).reset_index(drop=True)
    submit = m30.reindex(decision).reset_index(drop=True)
    target = 2 * base.fill_price - base.original_sl
    # Session/target/stop exits at the decision opening quote preclude a new add.
    open_position = base.exit_time.to_numpy("datetime64[s]").astype("int64") > 60 * submit.first_min
    eligible = ((decision // 48 == breakout // 48) & open_position &
                ((decision % 48) * 30 < submit.cutoff) & (decision % 48 >= 2) &
                confirm.close.gt(base.requested_price) & confirm.close.lt(target))
    if veto:
        eligible &= confirm.high.lt(target)
    valid_limit = (submit.open + .25).gt(base.requested_price)
    status = np.select([eligible & valid_limit, eligible], [1, 2], default=0)
    return status, submit.first_min


def check_fill_minutes(base, native, status, decision_minutes, bars, minutes):
    placed = np.flatnonzero(status == 1)
    fills = np.full(len(base), np.datetime64("NaT", "m"))
    exits = base.exit_time.to_numpy("datetime64[s]").astype("int64")
    for row in placed:
        first = np.searchsorted(minutes, int(decision_minutes.iat[row]))
        last = np.searchsorted(minutes, exits[row] // 60)
        limit = base.requested_price.iat[row]
        hits = np.flatnonzero(bars["l"][first:last] + .25 <= limit)
        if len(hits):
            fill = first + hits[0]
        else:
            # A resting order can fill on the exit quote before the EA flattens.
            # Later prices in the exit minute are unavailable to the order.
            last_bid = bars["o"][last] if exits[row] % 60 == 0 else base.exit_price.iat[row]
            if last_bid + .25 > limit:
                continue
            fill = last
        fills[row] = np.datetime64(int(minutes[fill]), "m")
    np.testing.assert_array_equal(fills, native.add_time.to_numpy("datetime64[m]"))


def read_baskets(arm, base, bars, minutes, m30):
    name = tag(arm)
    manifest = json.loads((RUN / (name + ".completed.json")).read_text())
    for path, digest in manifest["outputs"].items():
        assert sha(RUN / path) == digest
    def load(suffix):
        return pd.read_csv(RUN / f"runband_{name}_1.00{suffix}.csv", encoding="utf-16", sep="\t")
    n = load("")
    stats = load("_stats").iloc[0]
    for field in ("entry_time", "base_exit_time", "exit_time", "add_time"):
        n[field] = pd.to_datetime(n[field], format="%Y.%m.%d %H:%M:%S")
    assert len(n) == len(base) and n.base_volume.eq(1).all() and n.add_volume.isin([0, 1]).all()
    assert stats.veto_target_touch == int(ARMS[arm])
    assert stats.adds_rejected == stats.cancel_errors == stats.orphan_close_errors == 0
    assert n.exit_deals.sum() == stats.trades and n.trade_profit.sum() == stats.net_profit
    assert n.broker_costs.eq(0).all() and n.exit_volume.eq(1 + n.add_volume).all()
    for field, control in (("entry_time", "entry_time"), ("base_exit_time", "exit_time"),
                           ("base_entry", "fill_price"), ("initial_stop", "original_sl"),
                           ("exit_price", "exit_price"), ("base_profit", "trade_profit")):
        np.testing.assert_array_equal(n[field], base[control])
    # Original buy-stop execution on this symbol fills at the red high.
    np.testing.assert_array_equal(base.fill_price, base.requested_price)
    status, decisions = expected_orders(base, m30, ARMS[arm])
    np.testing.assert_array_equal(status, n.add_status)
    assert stats.adds_placed == (status == 1).sum() and stats.adds_skipped == (status == 2).sum()
    check_fill_minutes(base, n, status, decisions, bars, minutes)
    filled = n.add_volume.eq(1)
    assert n.add_time.notna().equals(filled)
    assert n.loc[filled, "add_entry"].eq(base.loc[filled, "requested_price"]).all()
    assert n.loc[filled, "add_limit"].eq(n.loc[filled, "base_entry"]).all()
    assert n.loc[filled, "add_profit"].eq(2*(n.loc[filled, "add_exit_price"]-n.loc[filled, "add_entry"])).all()
    assert n.trade_profit.eq(n.base_profit+n.add_profit).all()
    n["submitted"] = base.submitted
    n["add_net_cents"] = (100*n.add_profit).round().astype(int) - 105*n.add_volume.astype(int)
    n["net_cents"] = base.net_cents + n.add_net_cents
    return n


def main():
    base = parse_report(BASE / (CONTROL + ".htm"), SYMBOL)
    reconcile_totals(base, BASE / f"runband_{CONTROL}_1.00_stats.csv", CONTROL)
    base["net_cents"] = (base.trade_profit*100).round().astype(int)-105
    bars = e.load_minutes(CACHE)
    minutes, m30 = minute_context(bars)
    arms = {"baseline": base}
    for arm in ARMS:
        arms[arm] = read_baskets(arm, base, bars, minutes, m30)
    rows = []
    for arm, frame in arms.items():
        for period, (start, end) in PERIODS.items():
            part = frame[frame.submitted.ge(start) & frame.submitted.lt(end)]
            row = dict(arm=arm, period=period, **metrics(part))
            if arm != "baseline":
                adds = part.loc[part.add_volume.eq(1)]
                row.update(placed=int(part.add_status.eq(1).sum()), filled=len(adds),
                           add_net=adds.add_net_cents.sum()/100, orphan_fills=int(part.orphan_volume.sum()),
                           skipped_at_open=int(part.add_status.eq(2).sum()))
            rows.append(row)
    results = pd.DataFrame(rows)
    results.to_csv(RUN / "comparison.csv", index=False)
    print(results.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
