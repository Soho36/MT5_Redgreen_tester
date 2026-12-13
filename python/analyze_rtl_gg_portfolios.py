"""Two independent one-MNQ strategies on the small-target replay's shared quote path.

Run from the project root after compare_small_targets.py. Fees and the one-tick
round-trip stress are charged per side in cents. Orders and fills stay fixed.
"""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import quote_indices, replay_quotes
from analyze_rtl_split_exit import load_control

FEE = 51  # cents per contract per side
HALF_TICK = round(study.TICK * study.POINT * 100 / 2)
EARLY, RTL, GG = "RTL 0.1R", "RTL 1R", "GG 1R"
# Gross single-contract equity drawdowns in the MT5 reports through Dec 4, 2026.
NATIVE_DD = {EARLY: 3195.50, RTL: 6898.50, GG: 6092.00}


def portfolio(first, second, ticks):
    """Combine the two legs at each quote before measuring the decline."""
    gross_a, paid_a = first
    gross_b, paid_b = second
    cost = FEE + ticks * HALF_TICK
    equity = gross_a + gross_b - cost * (paid_a + paid_b)
    return int(equity[-1]), *drawdown(equity)


def mark_leg(trades, minutes, prices):
    """Gross equity in cents and sides paid through each quote, with initial zero."""
    entries = quote_indices(minutes, trades.entry_time)
    exits = quote_indices(minutes, trades.exit_time)
    if (entries > exits).any() or (entries[1:] <= exits[:-1]).any():
        raise ValueError("Expected chronological, non-overlapping trades within each leg")
    np.testing.assert_array_equal(study.POINT * (trades.exit_price - trades.fill), trades.gross)
    assert (prices[entries] >= trades.fill.to_numpy()).all()

    gross = np.zeros(len(prices) + 1, dtype=np.int64)
    sides = np.zeros(len(prices) + 1, dtype=np.int32)
    last = balance = 0
    for i, (start, end, fill, pnl) in enumerate(zip(entries, exits, trades.fill, trades.gross)):
        # Entry is marked immediately. At the exit quote the recorded execution
        # price applies, even when the quote has passed the protective stop.
        gross[last + 1:start + 1] = balance
        sides[last + 1:start + 1] = 2 * i
        gross[start + 1:end + 1] = balance + np.rint(100 * study.POINT * (prices[start:end] - fill))
        sides[start + 1:end + 1] = 2 * i + 1
        balance += round(100 * pnl)
        last = end
    gross[last + 1:] = balance
    sides[last + 1:] = 2 * len(trades)
    assert balance == round(100 * trades.gross.sum())
    return gross, sides


def drawdown(equity):
    """Maximum drawdown and indices of its peak and trough, earliest ties first."""
    loss = np.maximum.accumulate(equity) - equity
    trough = int(loss.argmax())
    peak = int(equity[:trough + 1].argmax())
    return int(loss[trough]), peak, trough


def timestamp(minutes, index):
    if index == 0:
        return "start"
    minute, tick = divmod(index - 1, len(engine.TICK_SECONDS))
    return str(engine.stamp(*divmod(minutes[minute], 1440), tick))


def compare(period, ledgers, minutes, prices):
    trades = {name: study.period(t, period) for name, t in ledgers.items()}
    # Crop only the quote path. A trade submitted before midnight can close the next day.
    start = minutes.searchsorted(min(study.minutes(t.entry_time).min() for t in trades.values()))
    stop = minutes.searchsorted(max(study.minutes(t.exit_time).max() for t in trades.values()), side="right")
    minutes, prices = minutes[start:stop], prices[4 * start:4 * stop]
    legs = {name: mark_leg(t, minutes, prices) for name, t in trades.items()}
    daily = pd.DataFrame({name: (t.gross - 2 * FEE / 100).groupby(t.session).sum()
                          for name, t in trades.items()}).fillna(0)
    shared = trades[RTL].merge(trades[EARLY], on=["entry_time", "fill", "sl"], validate="1:1")
    print(f"\n{period}  Same RTL entry time, price and stop: {len(shared)} of {len(trades[RTL])}")
    print("Daily net correlation by submission session\n", daily.corr().round(4).to_string())
    for name, (gross, sides) in legs.items():
        dd = drawdown(gross)[0] / 100
        if period == study.MAIN[-1]:
            assert dd == NATIVE_DD[name], (name, dd)
        print(f"{name}: {len(trades[name])} trades, gross {gross[-1]/100:.2f}, "
              f"net {(gross[-1] - FEE * sides[-1])/100:.2f}, gross equity DD {dd:.2f}")

    for a, b in ((RTL, GG), (EARLY, GG), (EARLY, RTL)):
        for ticks in (0, 1):
            cost = FEE + ticks * HALF_TICK
            net, dd, peak, trough = portfolio(legs[a], legs[b], ticks)
            assert net == round(100 * (trades[a].gross.sum() + trades[b].gross.sum())) - (
                2 * cost * (len(trades[a]) + len(trades[b])))
            changes = {name: int(g[trough] - g[peak]) - cost * int(n[trough] - n[peak])
                       for name, (g, n) in legs.items()}
            assert changes[a] + changes[b] == -dd
            print(f"{a} + {b}, {ticks} extra tick: net {net/100:.2f}, equity DD {dd/100:.2f}, "
                  f"net/DD {net/dd:.4f}, {timestamp(minutes, peak)} to {timestamp(minutes, trough)}")
            print("  Each leg over this window: " + ", ".join(f"{k} {v/100:+.2f}" for k, v in changes.items()))


def main():
    gg = pd.read_csv(study.RUN / "trades_gg_1.0.csv", parse_dates=["session", "entry_time", "exit_time"])
    ledgers = {RTL: load_control(1.0), GG: gg, EARLY: load_control(0.1)}
    study.check_report(gg, ("GG", 1.0))
    study.check_report(ledgers[EARLY], ("RTL", 0.1))
    recent = study.period(ledgers[RTL], study.MAIN[-1])
    assert (len(recent), recent.gross.sum()) == (10_764, 40_983)
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    prices = replay_quotes(bars)
    for period in study.MAIN:
        compare(period, ledgers, minutes, prices)


if __name__ == "__main__":
    main()
