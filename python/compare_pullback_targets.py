"""Move the GG and RTL close-confirmed target once a breakout trade pulls back to the signal midpoint.

Minute replay of the baseline M30 EA in the MT5 one-minute OHLC model of rtl_weekly_engine.
The loop is simulate_m30_ea with RR 1.0 and no optional filters; the engine is not changed.

Arms (the stop stays at the signal low unless stated):
  original  unchanged baseline: exit at the next bar's first quote after an M30 close
            >= high + (high - low).
  cut       reference: a sell stop at the midpoint from the fill, original target kept.
  rr1       after the first ask at or below the midpoint, the threshold becomes
            midpoint + (midpoint - low), the signal high (1:1 from the midpoint).
  rr2       after that pullback, the threshold becomes midpoint + (high - low) (2:1 from the midpoint).
Only M30 closes after the pullback quote use the new threshold. Session flatten, early closes,
the fallback and the single position are unchanged, so time freed by an earlier exit can take
later signals. Midpoints round half-ticks up, as in the midpoint-entry runs.
"""
from math import floor

import numpy as np
import pandas as pd

import analyze_gg_vwap as gg
import analyze_rtl_vwap as av
import analyze_rtl_vwap_cross as cx
import rtl_weekly_engine as e
from audit_granularity_ledgers import digest
from project_paths import PROJECT_ROOT as ROOT
from verify_gg_vwap_ea import PERIODS
from verify_rtl_failed_breakout_short import load_quote_index

TICK = 0.25
RUN = ROOT / "Reports/pullback_targets_20261209"
ARMS = ("original", "cut", "rr1", "rr2")
STRATEGIES = {"GG": ("green", gg.SPEC, gg.FROZEN), "RTL": ("red", cx.INSTRUMENTS["NQ"], cx.FROZEN)}
REASONS = ("target", "sl", "mid_stop", "flatten", "fallback")


def midpoint(high, low):
    return TICK * floor((high + low) / (2 * TICK) + 0.5)


def simulate(bars, cutoffs, signal, arm):
    if arm not in ARMS:
        raise ValueError(arm)
    date, day, minute = bars["date"], bars["day"], bars["minute"]
    o, h, l, c = bars["o"], bars["h"], bars["l"], bars["c"]
    slot = day * 48 + minute // 30
    lf = e.low_first(o, c)
    trades, rejected = [], 0
    pend = pos = None
    last_flat = prev_date = 0
    bar1 = cur = None
    cur_slot = signal_slot = -1

    def close(i, k, price, why):
        nonlocal pos
        trades.append({**pos, "exit_time": e.stamp(day[i], minute[i], k), "exit_price": price, "reason": why})
        pos = None

    for i in range(len(o)):
        new = slot[i] != cur_slot
        if new:
            signal_slot = cur_slot
            bar1 = cur
            cur = [o[i], h[i], l[i], c[i]]
            cur_slot = slot[i]
        else:
            cur[1] = max(cur[1], h[i]); cur[2] = min(cur[2], l[i]); cur[3] = c[i]
        if not new and (pend is None or h[i] < pend["requested"]):
            if pos is None:
                continue
            # Skip minutes that can neither stop the trade nor record its first pullback.
            if l[i] > pos["stop"] and (pos["pull_slot"] >= 0 or l[i] + TICK > pos["mid"]):
                continue
        for k, p in enumerate(e.path(o[i], h[i], l[i], c[i], lf[i])):
            if pos is not None and p <= pos["stop"]:
                close(i, k, pos["stop"], "sl" if pos["stop"] == pos["sl"] else "mid_stop")
            if pos is not None and pos["pull_slot"] < 0 and p + TICK <= pos["mid"]:
                pos["pull_slot"] = cur_slot  # one-tick spread: the ask reached the midpoint
                pos["pull_time"] = e.stamp(day[i], minute[i], k)
            if pend is not None and p >= pend["requested"]:
                fill, low = pend["requested"], pend["sl"]
                mid = midpoint(fill, low)
                moved = {"rr1": 2 * mid - low, "rr2": mid + fill - low}
                pos = {**pend, "entry_time": e.stamp(day[i], minute[i], k), "fill": fill, "mid": mid,
                       "stop": mid if arm == "cut" else low, "pull_slot": -1, "pull_time": None,
                       "target": 2 * fill - low, "pulled_target": moved.get(arm, 2 * fill - low)}
                pend = None
            if k or not new:
                continue
            # OnTick at the first quote of a new M30 bar
            bar_date, bar_min = date[i], (minute[i] // 30) * 30
            if prev_date and bar_date != prev_date and last_flat != prev_date:
                last_flat = prev_date
                if pos is not None:
                    close(i, k, p, "fallback")
                pend = None
            prev_date = bar_date
            if bar_min >= cutoffs.get(bar_date, e.CUTOFF):
                if last_flat != bar_date:
                    last_flat = bar_date
                    if pos is not None:
                        close(i, k, p, "flatten")
                    pend = None
                continue
            if pos is not None:
                # The new threshold applies to closes of the pullback's bar and later bars.
                pulled = 0 <= pos["pull_slot"] <= signal_slot
                if bar1[3] >= (pos["pulled_target"] if pulled else pos["target"]):
                    close(i, k, p, "target")
                continue
            if bar_min < 60:
                pend = None
                continue
            if bar1 is not None and e.is_signal(bar1[0], bar1[3], signal):
                pend = None
                if bar1[1] - bar1[2] <= 0:
                    continue
                if bar1[1] <= p:
                    rejected += 1
                    continue
                pend = {"submitted": e.stamp(day[i], minute[i], 0), "requested": bar1[1], "sl": bar1[2]}
    if pos is not None:
        close(len(o) - 1, 3, c[-1], "end_of_data")
    return pd.DataFrame(trades), rejected


def check_engine(mine, engine):
    """The original arm must be the engine's own replay, trade for trade."""
    assert len(mine) == len(engine), (len(mine), len(engine))
    for col in ("submitted", "entry_time", "exit_time", "reason"):
        assert np.array_equal(mine[col].to_numpy(), engine[col].to_numpy()), col
    for col in ("requested", "sl", "fill", "exit_price"):
        np.testing.assert_array_equal(mine[col].to_numpy(), engine[col].to_numpy(), err_msg=col)


def check_native(sim, native):
    """Every native baseline trade, from MT5's history start to its last entry, must be replayed."""
    entry = pd.to_datetime(sim.entry_time).dt.floor("min")
    first, last = native.entry_time.min().floor("min"), native.entry_time.max().floor("min")
    later = sim.loc[entry.ge(first) & entry.le(last)].reset_index(drop=True)
    assert len(later) == len(native), (len(later), len(native))
    assert np.array_equal(pd.to_datetime(later.entry_time).dt.floor("min"), native.entry_time.dt.floor("min"))
    assert np.array_equal(pd.to_datetime(later.exit_time).dt.floor("min"), native.exit_time.dt.floor("min"))
    for a, b in (("requested", "requested_price"), ("sl", "original_sl"), ("fill", "fill_price"),
                 ("exit_price", "exit_price")):
        np.testing.assert_allclose(later[a], native[b], rtol=0, atol=1e-7, err_msg=a)
    return first, last


def economics(sim, first, last):
    t = sim.copy()
    for col in ("submitted", "entry_time", "exit_time"):
        t[col] = pd.to_datetime(t[col])
    t = t.loc[t.entry_time.dt.floor("min").ge(first) & t.entry_time.dt.floor("min").le(last)].copy()
    t["session"] = t.submitted.dt.normalize()
    t["net_dollars"] = (t.exit_price - t.fill) * 2.0 - cx.COST
    t["pulled"] = t.pull_slot.ge(0)
    return t


def summarize(t, strategy, arm):
    rows = []
    for period, (start, end) in PERIODS.items():
        part = t.loc[t.session.ge(start) & t.session.lt(end)]
        net = part.net_dollars
        daily = part.groupby("session").net_dollars.sum().sort_index()
        ordered = part.sort_values(["exit_time", "entry_time"]).net_dollars
        rows.append(dict(strategy=strategy, arm=arm, period=period, trades=len(part),
                         net_dollars=float(net.sum()), gross_dollars=float(net.sum() + cx.COST * len(part)),
                         profit_factor=float(net[net > 0].sum() / -net[net < 0].sum()),
                         win_pct=float(100 * net.gt(0).mean()), daily_close_dd=av.max_dd(daily.to_numpy()),
                         closed_trade_dd=av.max_dd(ordered.to_numpy()), pulled_pct=float(100 * part.pulled.mean()),
                         **{f"{r}_pct": float(100 * part.reason.eq(r).mean()) for r in REASONS}))
    return rows


def main():
    RUN.mkdir(exist_ok=True)
    source = cx.INSTRUMENTS["NQ"]["minutes"]
    assert digest(source) == cx.FROZEN[source], source
    bars = load_quote_index().b  # checks every cached minute against the raw file
    cutoffs = e.load_cutoffs()
    rows, extra = [], []
    for strategy, (signal, spec, frozen) in STRATEGIES.items():
        report = spec["runs"] / (spec["tag"] + ".htm")
        assert digest(report) == frozen[report], report
        native = cx.parse_report(report, spec["symbol"])
        engine, _ = e.simulate_m30_ea(bars, cutoffs=cutoffs, signal=signal)
        runs = {}
        for arm in ARMS:
            sim, rejected = simulate(bars, cutoffs, signal, arm)
            if arm == "original":
                check_engine(sim, engine)
                first, last = check_native(sim, native)
            runs[arm] = economics(sim, first, last)
            runs[arm].to_csv(RUN / f"trades_{strategy.lower()}_{arm}.csv", index=False)
            rows += summarize(runs[arm], strategy, arm)
            print(strategy, arm, len(sim), "trades", rejected, "rejected", flush=True)
        key = ["submitted", "entry_time"]
        base = runs["original"]
        for arm in ARMS[1:]:
            j = runs[arm].merge(base, on=key, how="outer", suffixes=("", "_base"), indicator=True)
            for period, (start, end) in PERIODS.items():
                s = j.session.fillna(j.session_base)
                p = j.loc[s.ge(start) & s.lt(end)]
                both, new, gone = (p.loc[p._merge.eq(m)] for m in ("both", "left_only", "right_only"))
                extra.append(dict(strategy=strategy, arm=arm, period=period,
                                  shared_trades=len(both),
                                  shared_change=float(both.net_dollars.sum() - both.net_dollars_base.sum()),
                                  new_trades=len(new), new_net=float(new.net_dollars.sum()),
                                  lost_trades=len(gone), lost_net=float(gone.net_dollars_base.sum())))
    result = pd.DataFrame(rows)
    result.to_csv(RUN / "comparison.csv", index=False)
    parts = pd.DataFrame(extra)
    parts.to_csv(RUN / "decomposition.csv", index=False)
    pd.set_option("display.width", 250)
    print(result[["strategy", "arm", "period", "trades", "net_dollars", "gross_dollars", "profit_factor", "win_pct",
                  "daily_close_dd", "pulled_pct", "target_pct", "sl_pct", "mid_stop_pct", "flatten_pct"]]
          .round(2).to_string(index=False))
    print(parts.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
