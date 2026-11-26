"""Verify green-high short orders, independently replay minutes, and compare both arms."""
import json

import numpy as np
import pandas as pd

import rtl_sell_limit_fade as fade
from analyze_rtl_regression_slope import PERIODS, END
from prepare_gg_green_high_short import ARMS, PREFIX, ROOT, RUN, sha


def verify(arm, prices, minutes, cutoffs):
    tag = PREFIX + arm
    for name, digest in json.loads((RUN / (tag + ".completed.json")).read_text())["outputs"].items():
        assert sha(RUN / name) == digest
    log = pd.read_csv(RUN / f"slope_{tag}.tsv", sep="\t")
    log.index = pd.to_datetime(log.bar, unit="s")
    log = log.loc[log.index < END]
    assert log.index.is_unique and log.index.is_monotonic_increasing
    idx = prices.index.searchsorted(log.index, side="left") - 1
    assert (idx >= 0).all()
    signal = prices.iloc[idx]
    np.testing.assert_array_equal(signal.index, pd.to_datetime(log.signal, unit="s"))
    assert signal.close.gt(signal.open).all() and log["count"].eq(7).all()
    np.testing.assert_array_equal(signal.numerator, log.numerator)
    np.testing.assert_array_equal(log.allowed, (signal.numerator.lt(0) | (arm == "all")).astype(int))
    trades, order_states = fade.parse_report(RUN / (tag + ".htm"))
    led = pd.read_csv(RUN / f"sell_limit_{tag}_1.00.csv", sep="\t", encoding="utf-16")
    stats = pd.read_csv(RUN / f"sell_limit_{tag}_1.00_stats.csv", sep="\t", encoding="utf-16").iloc[0]
    assert len(trades) == stats.trades and trades.trade_profit.sum() == stats.net_profit
    assert stats.exit_mode == 1 and stats.entry_offset_ticks == 0 and stats.risk_reward == 1
    np.testing.assert_array_equal(trades.ticket, led.ticket)
    np.testing.assert_array_equal(trades.trade_profit, led.trade_profit)
    np.testing.assert_array_equal(trades.fill, trades.requested)
    np.testing.assert_array_equal(trades.trade_profit, 2*(trades.fill-trades.exit_price))
    for col in ("entry_time", "exit_time"):
        np.testing.assert_array_equal(trades[col], pd.to_datetime(led[col], format="%Y.%m.%d %H:%M:%S"))
    trades = fade.economics(fade.label_native(trades, cutoffs))
    trades = trades.loc[trades.submitted < END].copy()
    accepted = log.loc[trades.submitted.dt.floor("30min")]
    assert accepted.allowed.eq(1).all()
    source = prices.loc[pd.to_datetime(accepted.signal, unit="s")]
    np.testing.assert_array_equal(trades.requested, source.high)
    np.testing.assert_array_equal(trades.sl, 2*source.high-source.low)
    np.testing.assert_array_equal(trades.tp, source.low)
    assert trades.submitted.is_unique and trades.exit_time.is_monotonic_increasing
    trades["numerator"] = source.numerator.to_numpy()
    allowed = None
    if arm == "down":
        dates = prices.index[prices.numerator.lt(0)]
        allowed = set(dates.to_numpy(dtype="datetime64[s]").astype("int64") // 1800)
    replay, _ = fade.simulate_fade(minutes, cutoffs, resting_tp=True, allowed=allowed,
                                   green_signal=True, same_session_gate=False)
    agreement = fade.compare(trades, replay)
    assert agreement.get("all_trades_identical"), agreement
    checks = dict(native_orders=order_states, decisions=len(log), blocked=int(log.allowed.eq(0).sum()),
                  fills_verified=len(trades), minutes_replay=agreement)
    trades.to_csv(RUN / f"{arm}_verified_trades.csv", index=False)
    return trades, checks


def main():
    prices = pd.read_csv(ROOT / "Reports/rtl_vwap_cross_20261027/features_NQ.csv", parse_dates=["bar_time"],
                         usecols=["bar_time","open","high","low","close"]).set_index("bar_time")
    assert prices.index.is_unique and prices.index.is_monotonic_increasing
    c = prices.close
    prices["numerator"] = 3*(c-c.shift(6)) + 2*(c.shift(1)-c.shift(5)) + (c.shift(2)-c.shift(4))
    minutes = fade.e.load_minutes(fade.CACHE)
    cutoffs = fade.e.load_cutoffs()
    frames, checks = {}, {}
    for arm in ARMS:
        frames[arm], checks[arm] = verify(arm, prices, minutes, cutoffs)
        print("Verified", arm, checks[arm], flush=True)
    rows = []
    for period, (start, stop) in PERIODS.items():
        for arm, data in frames.items():
            g = data.loc[data.session.ge(pd.Timestamp(start)) & data.session.lt(pd.Timestamp(stop))]
            net = g.net
            rows.append(dict(period=period, arm=arm, trades=len(g), gross=g.gross.sum(), net=net.sum(),
                             win_pct=100*net.gt(0).mean(), profit_factor=net[net > 0].sum()/-net[net < 0].sum(),
                             net_r=g.net_r.mean(), closed_dd=fade.max_dd(net), tp=int(g.reason.eq("tp").sum()),
                             sl=int(g.reason.eq("sl").sum()), flatten=int(g.reason.eq("flatten").sum())))
    summary = pd.DataFrame(rows)
    summary.to_csv(RUN / "summary.csv", index=False)
    (RUN / "verification.json").write_text(json.dumps(checks, indent=2))
    print(summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
