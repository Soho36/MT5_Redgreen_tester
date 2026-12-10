"""GG and RTL with small close-confirmed targets (RiskReward 0.1 ... 1.0) on the 2026-12-05 NQ build.

The user's MT5 runs (2026-12-10, MNQcontDTBNT20261205, M30, 1-minute OHLC, 2020-01-01 start) showed
GG at RR 0.1 far below GG at RR 1, while RTL at RR 0.1 held up. This replays both EAs with
rtl_weekly_engine.simulate_m30_ea, unchanged. The RR is the EA's bar-close target: the position
closes at the next bar's first quote after an M30 close >= fill + RR x (fill - signal low).

The runs used the EA's candle-range filter (MaxCandleRange=20000 points = 200 NQ points on this
symbol), so the replay applies it too; the last table shows the runs without it. Checks: the
replay must match the user's native GG ledgers (RR 0.1 and 1.0) trade for trade on entry minute,
exit minute and profit, and must reproduce all three reports' trades, profit and balance drawdown
(RTL 0.1 has no ledger: the GG 0.1 run overwrote it). Outputs go to Reports/small_targets_20261210/.
"""
import sys

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from analyze_rtl_vwap import max_dd
from project_paths import PROJECT_ROOT as ROOT

SOURCE = e.MINUTES.parent / "NQ_extended_20261205" / e.MINUTES.name
RUN = ROOT / "Reports/small_targets_20261210"
NATIVE = RUN / "native"
CACHE = RUN / "minutes_20261205.npz"
COST = 1.05          # $ per MNQ round turn, as in every other study here
POINT = 2.0          # $ per NQ point on one MNQ
TICK = 0.25
CAP = (1, 20000)     # the runs' MinCandleRange / MaxCandleRange in 0.01 points
RRS = (0.1, 0.2, 0.3, 0.5, 1.0)
SIGNALS = {"GG": "green", "RTL": "red"}
PERIODS = {"2010-15": ("2010-01-01", "2016-01-01"), "2016-19": ("2016-01-01", "2020-01-01"),
           "2020-Dec 2026": ("2020-01-01", "2026-12-05")}
MAIN = ("2016-19", "2020-Dec 2026")
# The user's three MT5 reports (2020-01-01 to the end of data), gross of costs:
# trades, total net profit, balance drawdown maximal.
REPORTED = {("GG", 1.0): (11_499, 44_307.5, 5_998.0), ("GG", 0.1): (16_961, 18_698.0, 4_780.5),
            ("RTL", 0.1): (14_324, 41_660.0, 3_110.5)}
LAGS = (0, 1, 2, 3, 5, 8)   # M30 closes after the fill bar for the edge profile


def replay(bars, cutoffs, signal, rr, cap=CAP):
    t, _ = e.simulate_m30_ea(bars, rr=rr, cutoffs=cutoffs, signal=signal, candle_range=cap)
    for col in ("submitted", "entry_time", "exit_time"):
        t[col] = pd.to_datetime(t[col])
    t = t.loc[t.reason.ne("end_of_data")].copy()
    t["session"] = t.submitted.dt.normalize()
    t["risk"] = t.fill - t.sl
    t["r"] = (t.exit_price - t.fill) / t.risk
    t["gross"] = (t.exit_price - t.fill) * POINT
    t["net"] = t.gross - COST
    return t


def period(t, name):
    a, b = PERIODS[name]
    return t.loc[t.session.ge(a) & t.session.lt(b)]


def check_native(t, rr):
    """Native GG ledger: same entries, exits and profits from the run start on."""
    n = pd.read_csv(NATIVE / f"gg_{rr:.2f}.csv", sep="\t", encoding="utf-16",
                    parse_dates=["entry_time", "exit_time"])
    s = t.loc[t.entry_time >= "2020-01-01"].reset_index(drop=True)
    assert len(s) == len(n), (rr, len(s), len(n))
    assert (s.entry_time.dt.floor("min").values == n.entry_time.dt.floor("min").values).all(), rr
    assert (s.exit_time.dt.floor("min").values == n.exit_time.dt.floor("min").values).all(), rr
    np.testing.assert_allclose(s.gross.values, n.trade_profit.values, rtol=0, atol=1e-6, err_msg=str(rr))
    return len(n)


def check_report(t, key):
    s = t.loc[t.entry_time >= "2020-01-01"]
    got = (len(s), round(float(s.gross.sum()), 2), max_dd(s.sort_values("exit_time").gross.to_numpy()))
    assert got == REPORTED[key], (key, got)
    return got


def summary(t, strategy, rr):
    rows = []
    for name in PERIODS:
        p = period(t, name)
        wins, losses = p.net[p.net > 0], p.net[p.net <= 0]
        rows.append(dict(
            strategy=strategy, rr=rr, period=name, trades=len(p),
            gross=p.gross.sum(), net=p.net.sum(), mean_r=p.r.mean(), cost_r=(COST / (p.risk * POINT)).mean(),
            win_pct=100 * p.net.gt(0).mean(), avg_win=wins.mean(), avg_loss=losses.mean(),
            pf=wins.sum() / -losses.sum(), net_dd=max_dd(p.sort_values("exit_time").net.to_numpy()),
            hold_min=(p.exit_time - p.entry_time).dt.total_seconds().mean() / 60, risk_pts=p.risk.mean(),
            **{f"{why}_pct": 100 * p.reason.eq(why).mean() for why in ("target", "sl", "flatten")}))
    return rows


def decompose(small, base, strategy, name):
    """Same signal and entry in both runs, only at RR 0.1, only at RR 1; shared trades split by outcome."""
    j = period(small, name).merge(period(base, name), on=["submitted", "entry_time"], how="outer",
                                  suffixes=("", "_base"), indicator=True)
    both, new, gone = (j.loc[j._merge.eq(m)] for m in ("both", "left_only", "right_only"))
    cut = both.loc[both.reason.eq("target") & both.reason_base.eq("target")]
    saved = both.loc[both.reason.eq("target") & both.reason_base.eq("sl")]
    return dict(strategy=strategy, period=name,
                change=small.pipe(period, name).net.sum() - base.pipe(period, name).net.sum(),
                shared=len(both), shared_change=both.net.sum() - both.net_base.sum(),
                shared_change_r=(both.r - both.r_base).sum(),
                cut_n=len(cut), cut_r_small=cut.r.mean(), cut_r_base=cut.r_base.mean(),
                cut_change=cut.net.sum() - cut.net_base.sum(),
                saved_n=len(saved), saved_r_small=saved.r.mean(), saved_change=saved.net.sum() - saved.net_base.sum(),
                new=len(new), new_net=new.net.sum(), new_r=new.r.mean(),
                gone=len(gone), gone_net=-gone.net_base.sum(), gone_r=gone.r_base.mean())


def m30(bars):
    slot = (bars["day"] * 1440 + bars["minute"]) // 30
    first = np.flatnonzero(np.r_[True, slot[1:] != slot[:-1]])
    last = np.r_[first[1:] - 1, len(slot) - 1]
    return pd.Series(bars["c"][last], index=slot[first])


def minutes(ts):
    return ts.values.astype("datetime64[m]").astype(np.int64)


def edge_profile(base, closes, strategy, name):
    """Mean R by the close of the fill bar and later bars: open trades marked at the close,
    closed trades at their result (a stop inside a bar counts by that bar's close)."""
    p = period(base, name)
    fill_slot, exit_slot = minutes(p.entry_time) // 30, minutes(p.exit_time) // 30
    row = dict(strategy=strategy, period=name)
    for lag in LAGS:
        close = closes.reindex(fill_slot + lag, method="ffill").values  # a missing slot keeps the last close
        mark = np.where(exit_slot <= fill_slot + lag, p.r.values, (close - p.fill.values) / p.risk.values)
        row[f"bar+{lag}"] = mark.mean()
    row["final"] = p.r.mean()
    return row


def fills(base, small, closes, minute_open, strategy, name):
    """How far price travels from the signal close to the buy stop, how soon it fills,
    gap fills the tester gives at the stop price, and where the RR 0.1 exits happen."""
    p = period(base, name)
    slot = minutes(p.submitted) // 30
    signal_close = closes.values[closes.index.get_indexer(slot) - 1]
    travel = (p.requested.values - signal_close) / p.risk.values
    delay = minutes(p.entry_time) - minutes(p.submitted)
    opened = minute_open.reindex(minutes(p.entry_time)).values
    gap = p.entry_time.dt.second.eq(0).values & (opened > p.requested.values)
    s = period(small, name)
    hit = s.loc[s.reason.eq("target")]
    on_fill_bar = (minutes(hit.exit_time) // 30 - minutes(hit.entry_time) // 30) == 1
    return dict(strategy=strategy, period=name, travel_median_r=np.median(travel),
                filled_first_bar_pct=100 * np.mean(delay < 30), delay_median_min=np.median(delay),
                gap_fills=int(gap.sum()), gap_fill_dollars=float(((opened - p.requested.values)[gap]).sum() * POINT),
                small_target_pct=100 * len(hit) / len(s), small_target_r=hit.r.mean(),
                small_on_fill_bar_pct=100 * on_fill_bar.mean())


def yearly(runs):
    cols = []
    for (strategy, rr), t in runs.items():
        if rr in (0.1, 1.0):
            y = t.loc[t.session.ge("2016-01-01")].groupby(t.session.dt.year).agg(
                trades=("net", "size"), net=("net", "sum"), mean_r=("r", "mean"))
            y.columns = [f"{strategy} {rr} {c}" for c in y.columns]
            cols.append(y)
    return pd.concat(cols, axis=1)


def slippage(runs):
    rows = []
    for name in MAIN:
        for (strategy, rr), t in runs.items():
            if rr in (0.1, 0.3, 1.0):
                p = period(t, name).sort_values("exit_time")
                for ticks in (0, 1, 2):
                    net = p.net - ticks * TICK * POINT
                    rows.append(dict(period=name, strategy=strategy, rr=rr, slip_ticks=ticks,
                                     net=net.sum(), net_dd=max_dd(net.to_numpy())))
    return pd.DataFrame(rows)


def show(df, path, title):
    df.to_csv(RUN / path, index=False)
    print(f"\n{title}\n" + df.round(3).to_string(index=False), flush=True)


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    bars = e.load_minutes(cache=CACHE, source=SOURCE)
    cutoffs = e.load_cutoffs()
    closes = m30(bars)
    minute_open = pd.Series(bars["o"], index=bars["day"] * 1440 + bars["minute"])
    runs, rows = {}, []
    for strategy, signal in SIGNALS.items():
        for rr in RRS:
            t = replay(bars, cutoffs, signal, rr)
            runs[strategy, rr] = t
            t.to_csv(RUN / f"trades_{strategy.lower()}_{rr:.1f}.csv", index=False)
            rows += summary(t, strategy, rr)
            if strategy == "GG" and rr in (0.1, 1.0):
                print(f"GG {rr}: {check_native(t, rr)} native trades matched", flush=True)
            if (strategy, rr) in REPORTED:
                print(f"{strategy} {rr}: report matched (trades, gross $, balance DD) =",
                      check_report(t, (strategy, rr)), flush=True)
    show(pd.DataFrame(rows), "summary.csv", "Net of $1.05 per trade; DD = net closed-trade drawdown")
    show(pd.DataFrame([decompose(runs[s, 0.1], runs[s, 1.0], s, n) for s in SIGNALS for n in PERIODS]),
         "decomposition_0.1_vs_1.0.csv", "RR 0.1 minus RR 1.0, net $")
    show(pd.DataFrame([edge_profile(runs[s, 1.0], closes, s, n) for n in MAIN for s in SIGNALS]),
         "edge_profile_rr1.csv", "RR 1 trades: mean R by the close of the fill bar + n")
    show(pd.DataFrame([fills(runs[s, 1.0], runs[s, 0.1], closes, minute_open, s, n) for n in MAIN for s in SIGNALS]),
         "fills.csv", "Fill mechanics (RR 1 fills) and RR 0.1 target exits")
    y = yearly(runs)
    y.to_csv(RUN / "yearly.csv")
    print("\nNet $ and mean R per year\n" + y.round(3).to_string(), flush=True)
    show(slippage(runs), "slippage.csv", "Extra slippage per trade (ticks of $0.50)")
    cap = []
    for strategy, signal in SIGNALS.items():
        for rr in (0.1, 1.0):
            off = replay(bars, cutoffs, signal, rr, cap=None)
            for name in MAIN:
                for label, t in (("200-point cap", runs[strategy, rr]), ("no cap", off)):
                    p = period(t, name)
                    cap.append(dict(strategy=strategy, rr=rr, period=name, filter=label, trades=len(p),
                                    net=p.net.sum(), net_dd=max_dd(p.sort_values("exit_time").net.to_numpy())))
    show(pd.DataFrame(cap), "candle_cap.csv", "The runs' candle-range filter on and off")


if __name__ == "__main__":
    sys.exit(main())
