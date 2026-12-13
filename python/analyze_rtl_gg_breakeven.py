"""Replay independent RTL and GG entries with close-confirmed breakeven stops.

Run after compare_small_targets.py. Each leg trades one MNQ independently.
Compare the usual fee with one extra tick per round trip. If present, check
the local MT5 exports described in docs/baseline/rtl-gg-continuation/BREAKEVEN.md.
"""
import numpy as np
import pandas as pd

import analyze_rtl_gg_portfolios as book
import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import replay_quotes
from project_paths import PROJECT_ROOT

RUN = PROJECT_ROOT / "Reports/rtl_gg_be_20261213"
TRIGGERS = {0.0: "off", 0.10: "10", 0.25: "25", 0.50: "50", 0.75: "75"}
PERIODS = {name: study.PERIODS[name] for name in study.MAIN}
PERIODS["2020-2025"] = ("2020-01-01", "2026-01-01")


def replay_leg(bars, cutoffs, trigger, signal="green", rr=1.0):
    """Keep only the runner of the split engine. A stop-out frees the next entry."""
    t, _ = engine.simulate_m30_ea(bars, signal=signal, rr=rr, cutoffs=cutoffs,
                                  candle_range=study.CAP, breakeven_partial_rr=trigger or None)
    t = t.loc[t.reason.ne("end_of_data")].copy()
    # The split engine records an activation quote. No contract changes hands there.
    t["be_time"] = t.get("first_time", pd.NaT)
    t = t.drop(columns=["first_price", "first_time"], errors="ignore")
    t["reason"] = t.reason.replace("breakeven_at_partial", "breakeven_gap")
    t["target"] = t.fill + rr * (t.fill - t.sl)
    if trigger:
        t["be_level"] = t.fill + trigger * (t.fill - t.sl)
    t["session"] = t.submitted.dt.normalize()
    t["gross"] = study.POINT * (t.exit_price - t.fill)
    return t


def check_control(trades, filename):
    times = ["submitted", "entry_time", "exit_time"]
    cols = times + ["fill", "sl", "exit_price", "reason", "gross"]
    expected = pd.read_csv(study.RUN / filename, parse_dates=times)
    pd.testing.assert_frame_equal(trades[cols].reset_index(drop=True), expected[cols],
                                  check_dtype=False, check_exact=True)


def explain_change(base, variant):
    """Separate the BE exit on shared entries from trades gained or lost on a new path."""
    keys = ["submitted", "entry_time", "fill", "sl"]
    both = variant.merge(base, on=keys, suffixes=("", "_base"), validate="1:1")
    stopped = both.loc[both.reason.isin(["breakeven", "breakeven_gap"])]
    result = {"shared": len(both), "added": len(variant) - len(both), "skipped": len(base) - len(both)}
    for label, mask in (("loss", stopped.reason_base.eq("sl")),
                        ("target", stopped.reason_base.eq("target")),
                        ("session", stopped.reason_base.isin(["flatten", "fallback"]))):
        result[label + "_count"] = int(mask.sum())
        result[label + "_change"] = float((stopped.gross - stopped.gross_base)[mask].sum())
    shared_change = (both.gross - both.gross_base).sum()
    assert shared_change == result["loss_change"] + result["target_change"] + result["session_change"]
    other_gross = float(variant.gross.sum() - base.gross.sum() - shared_change)
    result["other_entries_net"] = round(other_gross - (len(variant) - len(base)) * 2 * book.FEE / 100, 2)
    return result


def check_native(label, tag, rtl, gg, net, dd):
    if label not in study.MAIN:
        return
    era = "early" if label == study.MAIN[0] else "recent"
    check_exports(RUN, f"rtl_gg_be_20261213_{era}_{tag}", rtl, gg, net, dd)


def check_exports(folder, prefix, rtl, gg, net, dd, fee=book.FEE):
    """Compare optional per-leg exports and equity summaries. Dollar inputs are in cents."""
    path = folder / f"{prefix}_trades.tsv"
    if not path.exists():
        return
    native = pd.read_csv(path, sep="\t")
    assert len(native) == len(rtl) + len(gg) and native.lots.eq(1).all()
    for name, ref in [("RTL", rtl), ("GG", gg)]:
        actual = native.loc[native.strategy.eq(name)]
        for col in ("submitted", "entry_time", "exit_time"):
            times = pd.to_datetime(actual[col], unit="s")
            np.testing.assert_array_equal(times.dt.floor("min"), ref[col].dt.floor("min"), err_msg=col)
        for col in ("fill", "sl", "target", "exit_price", "gross", "reason"):
            np.testing.assert_array_equal(actual[col], ref[col], err_msg=col)
        np.testing.assert_allclose(actual.net, ref.gross - 2 * fee / 100, rtol=0, atol=1e-8)
    journal = folder / f"{prefix}.txt"
    if journal.exists():
        text = journal.read_text()
        summary = f"At {fee/100:.2f} per side | estimated net {net/100:.2f} | max equity DD {dd/100:.2f}"
        assert summary in text, (prefix, summary)
        if rtl.be_time.notna().any() or gg.be_time.notna().any():
            counts = "BE moves / stop fills / immediate exits"
            for name, ref in [("RTL", rtl), ("GG", gg)]:
                gaps = ref.reason.eq("breakeven_gap").sum()
                moves = ref.be_time.notna().sum() - gaps
                stops = ref.reason.eq("breakeven").sum()
                counts += f" | {name} {moves} / {stops} / {gaps}"
            assert counts in text, (prefix, counts)
    print(prefix, len(native), "MT5 exits matched")


def compare(rtl, variants, minutes, prices):
    for label, (start, stop) in PERIODS.items():
        # Crop by session for trade selection and keep the last exit after midnight.
        def period(t):
            return t.loc[t.session.ge(start) & t.session.lt(stop)]

        reds = {key: period(t) for key, t in rtl.items()}
        legs = {trigger: period(t) for trigger, t in variants.items()}
        all_legs = [*reds.values(), *legs.values()]
        a = minutes.searchsorted(min(study.minutes(t.entry_time).min() for t in all_legs))
        b = minutes.searchsorted(max(study.minutes(t.exit_time).max() for t in all_legs), side="right")
        path = minutes[a:b], prices[4 * a:4 * b]
        # Protect GG next to RTL 0.1R, then try the earlier RTL runner rule
        # next to unchanged GG. "both" tests simultaneous ticket management.
        cases = [(tag, 0.1, 0.0, x) for x, tag in TRIGGERS.items()]
        cases += [("control", 1.0, 0.0, 0.0), ("rtl", 1.0, 0.1, 0.0), ("both", 1.0, 0.1, 0.5)]
        red_key = None
        for tag, exit_r, be, trigger in cases:
            if red_key != (exit_r, be):
                red_key = exit_r, be
                r = reds[red_key]
                red = book.mark_leg(r, *path)
            g = legs[trigger]
            green = book.mark_leg(g, *path)
            if trigger and not be:
                print(label, trigger, "GG change vs off at standard fees", explain_change(legs[0.0], g))
            for ticks in (0, 1):
                net, dd, _, _ = book.portfolio(red, green, ticks)
                cost = 2 * (book.FEE + ticks * book.HALF_TICK)
                assert net == round(100 * (r.gross.sum() + g.gross.sum())) - cost * (len(r) + len(g))
                if ticks == 0:
                    check_native(label, tag, r, g, net, dd)
                yield dict(period=label, rtl_exit_r=exit_r, rtl_be_r=be, gg_be_r=trigger,
                           extra_ticks=ticks, rtl_trades=len(r), gg_trades=len(g),
                           gg_gross=g.gross.sum(), gg_triggers=g.be_time.notna().sum(),
                           gg_be_stops=g.reason.eq("breakeven").sum(), gg_gaps=g.reason.eq("breakeven_gap").sum(),
                           net=net / 100, equity_dd=dd / 100, net_dd=net / dd)


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    cutoffs = engine.load_cutoffs()
    rtl = {(rr, trigger): replay_leg(bars, cutoffs, trigger, "red", rr)
           for rr, trigger in [(0.1, 0.0), (1.0, 0.0), (1.0, 0.1)]}
    for rr in (0.1, 1.0):
        check_control(rtl[rr, 0.0], f"trades_rtl_{rr:.1f}.csv")
    RUN.mkdir(parents=True, exist_ok=True)
    variants = {}
    for trigger in TRIGGERS:
        g = replay_leg(bars, cutoffs, trigger)
        if not trigger:
            check_control(g, "trades_gg_1.0.csv")
        g.to_csv(RUN / f"gg_{trigger:.2f}.csv", index=False)
        variants[trigger] = g
    table = pd.DataFrame(compare(rtl, variants, bars["day"] * 1440 + bars["minute"], replay_quotes(bars)))
    table.to_csv(RUN / "comparison.csv", index=False)
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
