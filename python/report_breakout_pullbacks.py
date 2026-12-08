"""Rebuild the GG and RTL original-breakout pullback table in CLOSE_TARGETS.md."""
from math import floor

import numpy as np
import pandas as pd

import analyze_gg_vwap as gg
import analyze_rtl_vwap_cross as rtl
import rtl_weekly_engine as engine
from verify_rtl_failed_breakout_short import QuoteIndex, digest, epoch


TICK = 0.25
HEADER = ("Original breakout strategy", "High pierces", "Net loss after pierce",
          "Qualifying pullbacks", "Net loss after pullback", "Eventually stopped",
          "High reached first after pullback", "Low reached first", "Neither reached")


def classify(quotes, entry_time, exit_time, high, low):
    """Return (pierced, first level). None means no qualifying pullback."""
    midpoint = TICK * floor((high + low) / (2 * TICK) + 0.5)
    path = ((time, bid) for time, bid in quotes if entry_time <= time <= exit_time)
    if next((bid for _, bid in path if bid > high), None) is None:
        return False, None

    for time, bid in path:
        if bid + TICK <= midpoint:
            if time == exit_time or bid <= low:
                return True, None
            break
    else:
        return True, None

    for _, bid in path:
        if bid >= high:
            return True, "high"
        if bid <= low:
            return True, "low"
    return True, "neither"


def table_row(strategy, spec, frozen, index):
    report = spec["runs"] / (spec["tag"] + ".htm")
    assert digest(report) == frozen[report], report
    trades = rtl.parse_report(report, spec["symbol"])
    trades = trades[trades.submitted.ge("2016-01-01") & trades.submitted.lt("2026-10-01")]
    events = []
    for trade in trades.itertuples():
        signal = index.lookup[epoch(trade.submitted.floor("30min"))] - 1
        assert signal >= 0
        opening, high, low, close = index.ohlc[signal]
        assert (close > opening if strategy == "GG" else close < opening)
        assert trade.fill_price == trade.requested_price == high and trade.original_sl == low
        entry_time, exit_time = epoch(trade.entry_time), epoch(trade.exit_time)
        first, last = np.searchsorted(index.minute_epoch, [entry_time // 60 * 60, exit_time // 60 * 60])
        quotes = index.quotes(first, last + 1)
        pierced, level = classify(quotes, entry_time, exit_time, high, low)
        if pierced:
            events.append((level, trade.trade_profit < rtl.COST, trade.exit_comment.startswith("sl")))
    pierces = pd.DataFrame(events, columns=["level", "loss", "stop"])
    pulls = pierces[pierces.level.notna()]
    return (strategy, f"{len(pierces):,}", f"{pierces.loss.mean():.1%}", f"{len(pulls):,}",
            f"{pulls.loss.mean():.1%}", f"{pulls.stop.mean():.1%}",
            *(f"{pulls.level.eq(level).mean():.1%}" for level in ("high", "low", "neither")))


def main():
    source = rtl.INSTRUMENTS["NQ"]["minutes"]
    assert digest(source) == rtl.FROZEN[source], source
    bars = engine.load_minutes(source=source)
    bars["tick_volume"] = pd.read_csv(source, sep="\t", usecols=["<TICKVOL>"])["<TICKVOL>"].to_numpy()
    index = QuoteIndex(bars)
    rows = [table_row("GG", gg.SPEC, gg.FROZEN, index),
            table_row("RTL", rtl.INSTRUMENTS["NQ"], rtl.FROZEN, index)]
    print("| " + " | ".join(HEADER) + " |")
    print("|---|" + "---:|" * (len(HEADER) - 1))
    for row in rows:
        print("| " + " | ".join(row) + " |")


if __name__ == "__main__":
    main()
