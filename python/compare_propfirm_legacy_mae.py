"""Replay the Legacy $50K trailing-account MAE rule on archived one-MNQ M30 baselines."""
from functools import lru_cache

import numpy as np
import pandas as pd

import rtl_weekly_engine as engine
from compare_m30_m15_split import COST, OUT as ARCHIVE, PERIODS, SOURCE, verify_native
from project_paths import PROJECT_ROOT

OUT = PROJECT_ROOT / "Reports/propfirm_legacy_mae_20261203"
TIMES = ["submitted", "entry_time", "exit_time"]
FIELDS = ["submitted", "requested", "sl", "entry_time", "fill", "exit_time", "exit_price", "reason"]
TICK_CENTS = 50  # One MNQ tick = 0.25 points = $0.50.
FLOOR_CENTS = 75000
SAFETY_CENTS = 260000


def allowance(profit, policy):
    if policy == "floor" or profit < SAFETY_CENTS:
        return FLOOR_CENTS
    percent = 50 if policy == "graduated" and profit >= 2 * SAFETY_CENTS else 30
    return (profit * percent // (100 * TICK_CENTS)) * TICK_CENTS


def net_cents(trades):
    return np.rint(((trades.exit_price - trades.fill) * engine.POINT_VALUE - COST) * 100).astype("int64")


def stats(trades):
    net = net_cents(trades).to_numpy()
    balance = np.r_[0, net.cumsum()]
    return {"trades": len(net), "net": balance[-1] / 100,
            "closed_dd": (np.maximum.accumulate(balance) - balance).max() / 100,
            "worst_trade": net.min() / 100, "mae_stops": int(trades.reason.eq("mae_stop").sum())}


def load_control(strategy):
    trades = pd.read_csv(ARCHIVE / f"{strategy}_baseline_trades.csv", parse_dates=TIMES)
    np.testing.assert_array_equal(net_cents(trades), np.rint(100 * trades.net))
    assert trades.entry_time.dt.normalize().equals(trades.exit_time.dt.normalize())
    assert trades.entry_time.dt.normalize().equals(trades.submitted.dt.normalize())
    assert trades.fill.eq(trades.requested).all()
    assert trades.exit_price.ge(trades.sl).all()
    print(strategy, "native control fills matched:", verify_native(trades, strategy), flush=True)
    return trades[FIELDS].copy()


def audit_trade(trade, bars, minute_index, low_first):
    # Only marks while long count. At a stop, model execution at the resting
    # order price, including when a generated quote crosses it.
    start, end = [int(np.searchsorted(minute_index, t.value // 60_000_000_000))
                  for t in (trade.entry_time, trade.exit_time)]
    entry_tick, exit_tick = [engine.TICK_SECONDS.index(t.second) for t in (trade.entry_time, trade.exit_time)]
    worst = min(trade.fill, trade.exit_price)
    for i in range(start, end + 1):
        quotes = engine.path(*(bars[key][i] for key in "ohlc"), low_first[i])
        left = entry_tick + 1 if i == start else 0
        right = exit_tick if i == end else 4
        if quotes[left:right]:
            worst = min(worst, *quotes[left:right])
    assert worst >= trade.sl
    return (trade.fill - worst) * engine.POINT_VALUE


def analyze(strategy, bars, minutes, low_first, cutoffs, results, events, audit):
    control = load_control(strategy)
    days = {day: rows for day, rows in control.groupby(control.entry_time.dt.normalize())}
    bounds = [(name, pd.Timestamp(start), pd.Timestamp(end)) for name, (start, end) in PERIODS.items()
              if name != "Full history"]
    era_by_day = {day: next(name for name, start, end in bounds if start <= day < end) for day in days}
    max_risk = {day: int(round(((t.fill - t.sl) * 200).max())) for day, t in days.items()}
    daily_net = net_cents(control).groupby(control.entry_time.dt.normalize()).sum()
    opening_profit = (daily_net.cumsum() - daily_net).to_dict()
    for t in control.itertuples():
        risk = (t.fill - t.sl) * engine.POINT_VALUE
        if risk >= FLOOR_CENTS / 100:
            start_profit = opening_profit[t.entry_time.normalize()]
            audit.append(dict(strategy=strategy, entry=t.entry_time, exit=t.exit_time,
                              continuous_start_profit=start_profit / 100,
                              cap_30=allowance(start_profit, "30pct") / 100,
                              cap_graduated=allowance(start_profit, "graduated") / 100,
                              original_risk=risk, gross_mae=audit_trade(t, bars, minutes, low_first),
                              original_net=round((t.exit_price - t.fill) * engine.POINT_VALUE - COST, 2)))

    @lru_cache(None)
    def replay(day, cap):
        date = int(day.strftime("%Y%m%d"))
        first, end = np.searchsorted(bars["date"], [date, date + 1])
        warm = np.searchsorted(bars["date"], bars["date"][first - 1]) if first else 0
        subset = {key: values[warm:end] for key, values in bars.items()}
        out, _ = engine.simulate_m30_ea(subset, signal="red" if strategy == "rtl" else "green",
                                        cutoffs=cutoffs, max_loss_points=None if cap is None else cap / 200)
        sample = out[out.entry_time.dt.normalize().eq(day)].reset_index(drop=True)
        assert not sample.reason.eq("end_of_data").any()
        if cap is None:
            pd.testing.assert_frame_equal(sample[FIELDS], days[day][FIELDS].reset_index(drop=True),
                                          check_dtype=False)
        else:
            assert ((sample.fill - sample.exit_price) * 200 <= cap).all()
        return sample

    totals = {date: int(net_cents(t).sum()) for date, t in days.items()}
    for clock, policy in [("continuous", "control"), ("continuous", "30pct"),
                          ("continuous", "graduated"), ("era_start", "graduated"),
                          ("month_start", "graduated"), ("continuous", "floor")]:
        profit = 0
        path = []
        last_group = None
        for day, original in days.items():
            group = None
            if clock == "month_start":
                group = day.to_period("M")
            elif clock == "era_start":
                group = era_by_day[day]
            if group != last_group:
                profit = 0
            last_group = group
            cap = allowance(profit, policy)
            actual = original
            if policy != "control" and max_risk[day] > cap:
                replay(day, None)  # Verify the same-day uncapped replay before using the variant.
                actual = replay(day, cap)
                cap_exits = actual[actual.reason.eq("mae_stop")]
                new_entries = actual.loc[~actual.entry_time.isin(original.entry_time)]
                for t in cap_exits.itertuples():
                    events.append(dict(strategy=strategy, clock=clock, policy=policy, entry=t.entry_time,
                                       exit=t.exit_time, start_profit=profit / 100, gross_allowance=cap / 100,
                                       stop_net=round((t.exit_price - t.fill) * engine.POINT_VALUE - COST, 2),
                                       session_new_entries=len(new_entries),
                                       session_new_entry_net=net_cents(new_entries).sum() / 100))
                if cap_exits.empty:
                    pd.testing.assert_frame_equal(actual[FIELDS], original.reset_index(drop=True), check_dtype=False)
            path.append(actual)
            profit += totals[day] if actual is original else int(net_cents(actual).sum())
        trades = pd.concat(path, ignore_index=True)
        for period, (start, end) in PERIODS.items():
            period_trades = trades[trades.submitted.between(start, end, inclusive="left")]
            results.append(dict(strategy=strategy, clock=clock, policy=policy, period=period,
                                **stats(period_trades)))


def main():
    bars = engine.load_minutes(source=SOURCE)
    assert bars["date"][-1] == 20261113
    minutes = bars["day"] * 1440 + bars["minute"]
    low_first = engine.low_first(bars["o"], bars["c"])
    results, events, audit = [], [], []
    for strategy in ["rtl", "gg"]:
        analyze(strategy, bars, minutes, low_first, engine.load_cutoffs(), results, events, audit)
    OUT.mkdir(exist_ok=True, parents=True)
    summary = pd.DataFrame(results)
    prior = pd.read_csv(ARCHIVE / "comparison.csv").query("policy == 'baseline'")
    metrics = ["trades", "net", "closed_dd", "worst_trade"]
    keys = ["strategy", "period"]
    base = summary.query("policy == 'control'").set_index(keys)[metrics].sort_index()
    np.testing.assert_allclose(base, prior.set_index(keys)[metrics].sort_index(), atol=0.00001, rtol=0)
    summary.to_csv(OUT / "comparison.csv", index=False)
    pd.DataFrame(events).to_csv(OUT / "stop_events.csv", index=False)
    pd.DataFrame(audit).to_csv(OUT / "wide_trade_mae.csv", index=False)
    print(summary.query("period == 'Full history'").to_string(index=False))
    print(pd.DataFrame(audit).to_string(index=False))


if __name__ == "__main__":
    main()
