"""Replay the two order rules frozen in docs/baseline/rtl-gg-continuation/MERGE_PROTOCOL.md.

Process resting orders and stops between M30 decisions on the original four quotes
per minute. Check the same machinery against every trade in three reference ledgers.
"""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import quote_indices, replay_quotes, rtl_open
from analyze_rtl_gg_portfolios import EARLY, FEE, GG, RTL, mark_leg, portfolio, timestamp
from analyze_rtl_split_exit import load_control

GATED = "Gated GG"
HANDOFF = "Hand-off"
LINKED = "Linked GG"


def replay(bars, quotes, rule, cutoffs, rtl=None, *, min_profit_points=0.0, lower_on_green=False,
           lower_red_slots=None, cancel_only=False, blocked_red_slots=(), cancellation_log=None,
           high_tp=False, require_trade_through=False, high_tp_be_ticks=None):
    """Run one leg or a hand-off. Linked GG requires both gains above min_profit_points."""
    tp_offset = study.TICK if require_trade_through else 0
    if high_tp and rule not in (RTL, EARLY):
        raise ValueError("High TP requires an RTL leg")
    if require_trade_through and not high_tp:
        raise ValueError("Trade-through requires a high TP")
    if high_tp_be_ticks is not None and (not high_tp or not isinstance(high_tp_be_ticks, int)
                                         or high_tp_be_ticks < 0):
        raise ValueError("High TP protection requires a high TP and a nonnegative tick offset")
    if cancel_only and not lower_on_green:
        raise ValueError("Cancel-only control requires the first-green rule")
    if lower_red_slots is not None and not lower_on_green:
        raise ValueError("A red-slot filter requires lower_on_green")
    if lower_on_green and rule not in (RTL, EARLY):
        raise ValueError("Only ordinary RTL can lower a pending red order")
    if rule not in (RTL, EARLY, GG, GATED, HANDOFF, LINKED):
        raise ValueError(f"Unknown strategy {rule}")
    if not np.isfinite(min_profit_points) or min_profit_points < 0 or (min_profit_points and rule != LINKED):
        raise ValueError("A profit threshold is only valid for linked GG and must be finite and nonnegative")
    minutes = bars["day"] * 1440 + bars["minute"]
    first = np.flatnonzero(np.r_[True, np.diff(minutes // 30) != 0])
    boundary = first * 4
    dates = bars["date"][first]
    clock = bars["minute"][first]
    opens = bars["o"][first]
    highs = np.maximum.reduceat(bars["h"], first)
    lows = np.minimum.reduceat(bars["l"], first)
    closes = bars["c"][np.r_[first[1:] - 1, len(minutes) - 1]]

    if rule == GATED:
        # The independent RTL strategy does not react to GG. Its entry/exit events
        # arm the gate and cancel pending orders without changing any GG levels.
        starts = quote_indices(minutes, rtl.entry_time)
        ends = quote_indices(minutes, rtl.exit_time)
        last = starts.searchsorted(boundary, side="right") - 1
        gate_until = np.where(last >= 0, ends[last], -1)
    if rule == LINKED:
        # A qualifying RTL close can still sell at a loss on the next quote.
        sales = rtl.loc[rtl.reason.eq("target") & (rtl.exit_price - rtl.fill).gt(min_profit_points)]
        events = quote_indices(minutes, sales.exit_time)
        np.testing.assert_array_equal(quotes[events], sales.exit_price)
        paid = set(events)

    def stamp(q):
        i, k = divmod(q, 4)
        return engine.stamp(bars["day"][i], bars["minute"][i], k)

    def close(at, price, reason):
        nonlocal position
        ledger.append(dict(**position, exit_time=stamp(at), exit_price=price, reason=reason))
        position = None

    ledger = []
    position = pending = None
    expires = len(quotes)
    for j in range(max(1, dates.searchsorted(20160101)), len(first)):
        q = boundary[j]
        start = boundary[j - 1] + 1
        if pending is not None:
            # A buy stop still participates on the quote that closes RTL.
            hits = np.flatnonzero(quotes[start:min(q, expires) + 1] >= pending["fill"])
            if hits.size:
                entry = start + hits[0]
                position = dict(**pending, entry_time=stamp(entry))
                pending = None
                start = entry + 1
            elif expires <= q:
                pending = None
        if position is not None:
            protected = "be_time" in position
            stop = position.get("be_stop", position["fill"]) if protected else position["sl"]
            path = quotes[start:q + 1]
            trigger = path <= stop
            if "tp" in position:
                trigger |= path >= position["tp"] + tp_offset
            hits = np.flatnonzero(trigger)
            if hits.size:
                if path[hits[0]] <= stop:
                    close(start + hits[0], stop, "breakeven" if protected else "sl")
                else:
                    close(start + hits[0], position["tp"], "high_tp")

        # Opening quote processed. Handle the calendar, then the completed candle.
        if dates[j] != dates[j - 1]:
            if position is not None:
                close(q, opens[j], "fallback")
            pending = None
        if clock[j] >= cutoffs.get(dates[j], engine.CUTOFF):
            if position is not None:
                close(q, opens[j], "flatten")
            pending = None
            continue

        offer = False
        if position is not None:
            if "tp" in position:
                continue  # Keep the first qualifying high until an order or session exit.
            fill = position["fill"]
            rr = 0.1 if position["kind"] == EARLY else 1.0
            if closes[j - 1] < fill + rr * (fill - position["sl"]):
                # Only this quote can arm the stop. A GG fill on it is too late.
                if (rule == LINKED and q in paid and opens[j] - fill > min_profit_points
                        and "be_time" not in position and position["entry_time"] < stamp(q)):
                    position["be_time"] = stamp(q)
                continue
            if high_tp:
                position.update(tp=highs[j - 1], tp_time=stamp(q))
                if high_tp_be_ticks is not None:
                    position["be_time"] = position["tp_time"]
                    position["be_stop"] = fill + high_tp_be_ticks * study.TICK
                # A marketable sell limit executes at the current quote.
                if opens[j] >= position["tp"] + tp_offset:
                    close(q, opens[j], "high_tp")
                elif "be_stop" in position and opens[j] <= position["be_stop"]:
                    # The quote may already be below the requested stop at activation.
                    close(q, opens[j], "breakeven_gap" if opens[j] < position["be_stop"] else "breakeven")
                continue
            offer = rule == HANDOFF and position["kind"] == EARLY
            close(q, opens[j], "target")
            if not offer:
                continue

        high, low = highs[j - 1], lows[j - 1]
        if clock[j] < 60 or not study.CAP[0] <= (high - low) / 0.01 <= study.CAP[1]:
            pending = None
            continue
        green = closes[j - 1] > opens[j - 1]
        red = closes[j - 1] < opens[j - 1]
        if rule == HANDOFF and pending is not None and pending["kind"] == GG:
            if green:
                pending = None  # Only the actual RTL exit candle can offer a hand-off.
            continue
        kind = GG if offer or rule in (GG, GATED, LINKED) else (RTL if rule == RTL else EARLY)
        # Only the first green immediately after the unfilled red can lower
        # the order. A gap to the green high leaves the original stop working.
        if (lower_on_green and green and pending is not None and j >= 2
                and closes[j - 2] < opens[j - 2] and opens[j] < high < pending["fill"]
                and (lower_red_slots is None or minutes[first[j - 2]] // 30 in lower_red_slots)):
            if cancel_only and cancellation_log is not None:
                cancellation_log.append((pending["submitted"], stamp(q)))
            pending = None if cancel_only else dict(kind=kind, submitted=stamp(q), fill=high, sl=low)
            continue
        if not (green if kind == GG else red):
            continue
        pending = None
        # New red signals retire the old order before the VWAP test.
        if kind in (EARLY, RTL) and minutes[first[j - 1]] // 30 in blocked_red_slots:
            continue
        expires = gate_until[j] if rule == GATED else len(quotes)
        if expires > q and high > opens[j]:
            pending = dict(kind=kind, submitted=stamp(q), fill=high, sl=low)

    if pending is not None or position is not None:
        raise ValueError("This replay needs a complete final session through flatten")
    columns = ["kind", "submitted", "fill", "sl", "entry_time", "exit_time", "exit_price", "reason"]
    if rule == LINKED or high_tp_be_ticks is not None:
        columns.append("be_time")
    if high_tp_be_ticks is not None:
        columns.append("be_stop")
    if high_tp:
        columns.extend(["tp", "tp_time"])
    t = pd.DataFrame(ledger, columns=columns)
    if t.empty:
        return t.assign(session=pd.NaT, gross=0.)
    t["session"] = t.submitted.dt.normalize()
    t["gross"] = (t.exit_price - t.fill) * study.POINT
    if rule == GATED:
        assert rtl_open(rtl, t.submitted).all()
    if rule == HANDOFF:
        offers = t.kind.eq(GG)
        assert (t.kind.shift()[offers] == EARLY).all()
        assert (t.reason.shift()[offers] == "target").all()
        assert (t.exit_time.shift()[offers] == t.submitted[offers]).all()
    return t


def check_control(trades, reference):
    """Require the ordinary replay to recover the existing ledger, including event order."""
    expected = reference.loc[reference.session >= "2016-01-01"]
    for column in ("submitted", "entry_time", "exit_time", "fill", "sl", "exit_price", "gross", "reason"):
        np.testing.assert_array_equal(trades[column].to_numpy(), expected[column].to_numpy(), err_msg=column)


def evaluate(period, runs, minutes, quotes):
    start, stop = study.PERIODS[period]
    a, b = minutes.searchsorted(np.array([start, stop], dtype="datetime64[m]").astype(np.int64))
    minutes, quotes = minutes[a:b], quotes[4 * a:4 * b]
    legs = {}
    trades = {name: study.period(run, period) for name, run in runs.items()}
    for name, t in trades.items():
        legs[name] = mark_leg(t, minutes, quotes)
        print(f"{period} {name} per contract")
        print(t.groupby("kind").gross.agg(["size", "sum"]).to_string())

    # Compare orders, as an omitted position can free GG for a later signal.
    changes = trades[GG].merge(trades[GATED], on=["submitted", "entry_time"], how="outer",
                               suffixes=("_old", "_new"), indicator=True, validate="1:1")
    same = changes._merge.eq("both")
    np.testing.assert_array_equal(changes.gross_old[same], changes.gross_new[same])
    during = rtl_open(trades[RTL], changes.entry_time) & changes.gross_old.notna()
    submitted_flat = ~rtl_open(trades[RTL], changes.submitted)
    for label, pnl in (("originally filled during RTL", changes.gross_old[during]),
                       ("of those, placed while flat", changes.gross_old[during & submitted_flat]),
                       ("retained from that group", changes.gross_old[during & same]),
                       ("all retained", changes.gross_old[same]),
                       ("all skipped", changes.gross_old[changes._merge.eq("left_only")]),
                       ("new", changes.gross_new[changes._merge.eq("right_only")])):
        print(f"GG {label}: {len(pnl)}, net {pnl.sum() - len(pnl)*2*FEE/100:.2f}")

    wins = {}
    for ticks in (0, 1):
        for label, x, y in (("Both 1R", RTL, GG), (GATED, RTL, GATED), (HANDOFF, HANDOFF, HANDOFF)):
            net, dd, peak, trough = portfolio(legs[x], legs[y], ticks)
            print(f"{label}, {ticks} extra tick: net {net/100:.2f}, equity DD {dd/100:.2f}, "
                  f"net/DD {net/dd:.4f}, {timestamp(minutes, peak)} to {timestamp(minutes, trough)}")
            if label == "Both 1R":
                reference = net / dd
            else:
                wins[label] = wins.get(label, True) and net / dd > reference
    return wins


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    cutoffs = engine.load_cutoffs()
    gg = pd.read_csv(study.RUN / "trades_gg_1.0.csv",
                     parse_dates=["session", "submitted", "entry_time", "exit_time"])
    runs = {}
    for rule, reference in ((RTL, load_control(1.0)), (EARLY, load_control(0.1)), (GG, gg)):
        trades = replay(bars, quotes, rule, cutoffs)
        check_control(trades, reference)
        print(f"{rule} matched {len(trades):,} control trades")
        if rule != EARLY:
            runs[rule] = trades
    runs[GATED] = replay(bars, quotes, GATED, cutoffs, runs[RTL])
    runs[HANDOFF] = replay(bars, quotes, HANDOFF, cutoffs)
    results = [evaluate(period, runs, minutes, quotes) for period in study.MAIN]
    for name in (GATED, HANDOFF):
        print(name, "PASS" if all(result[name] for result in results) else "FAIL")


if __name__ == "__main__":
    main()
