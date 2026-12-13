"""Move a profitable GG leg to entry only when RTL takes a gross profit at target.

Run after compare_small_targets.py. Replay GG orders anew for every variant.
If present, compare linked_early and linked_recent MT5 exports to these results.
"""
import pandas as pd

import analyze_rtl_gg_breakeven as be
import analyze_rtl_gg_merges as merges
import analyze_rtl_gg_portfolios as book
import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_split_exit import load_control
from project_paths import PROJECT_ROOT

RUN = PROJECT_ROOT / "Reports/rtl_gg_linked_be_20261214"
NATIVE = dict(zip(study.MAIN, ("linked_early", "linked_recent")))
AFTER_FEES = "Linked GG after fees"


def compare(runs, minutes, quotes):
    for label, (start, stop) in be.PERIODS.items():
        legs = book.between(runs, start, stop)
        _, marks = book.mark_all(legs, minutes, quotes)
        r = legs[book.EARLY]
        print(label, "GG change vs off at standard fees", be.explain_change(legs[book.GG], legs[merges.LINKED]))
        for rule in (book.GG, merges.LINKED, AFTER_FEES):
            g = legs[rule]
            for ticks in (0, 1):
                net, dd, _, _ = book.portfolio(marks[book.EARLY], marks[rule], ticks)
                if label in NATIVE and rule != AFTER_FEES:
                    prefix = NATIVE[label] + ("_off" if rule == book.GG else "") + ("_tick" if ticks else "")
                    fee = book.FEE + ticks * book.HALF_TICK
                    be.check_exports(RUN, prefix, r, g, net, dd, fee)
                yield dict(period=label, rule=rule, extra_ticks=ticks, rtl_trades=len(r), gg_trades=len(g),
                           gg_gross=g.gross.sum(), gg_triggers=g.be_time.notna().sum(),
                           gg_be_stops=g.reason.eq("breakeven").sum(), net=net / 100, equity_dd=dd / 100,
                           net_dd=net / dd)


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    quotes = replay_quotes(bars)
    cutoffs = engine.load_cutoffs()
    gg = pd.read_csv(study.RUN / "trades_gg_1.0.csv",
                     parse_dates=["session", "submitted", "entry_time", "exit_time"])
    runs = {}
    for name, reference, rr in [(book.EARLY, load_control(0.1), 0.1), (book.GG, gg, 1.0)]:
        t = merges.replay(bars, quotes, name, cutoffs)
        merges.check_control(t, reference)
        runs[name] = t.assign(target=t.fill + rr * (t.fill - t.sl), be_time=pd.NaT)
    linked = merges.replay(bars, quotes, merges.LINKED, cutoffs, runs[book.EARLY])
    linked["target"] = linked.fill + (linked.fill - linked.sl)
    runs[merges.LINKED] = linked
    # Sensitivity only. Require both legs to cover the usual round trip before
    # moving GG's stop to entry. Keep these orders fixed for the extra-tick check.
    fee_points = (2 * book.FEE / 100) / study.POINT
    runs[AFTER_FEES] = merges.replay(bars, quotes, merges.LINKED, cutoffs, runs[book.EARLY],
                                     min_profit_points=fee_points)
    RUN.mkdir(parents=True, exist_ok=True)
    linked.to_csv(RUN / "linked_gg.csv", index=False)
    table = pd.DataFrame(compare(runs, bars["day"] * 1440 + bars["minute"], quotes))
    table.to_csv(RUN / "comparison.csv", index=False)
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
