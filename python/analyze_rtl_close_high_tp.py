"""Replay RTL with a sell limit at the high of the first qualifying M30 close."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_gg_after_red import metrics
from analyze_rtl_gg_continuation import quote_indices, replay_quotes
from analyze_rtl_gg_merges import EARLY, FEE, RTL, check_control, load_control, replay
from verify_rtl_gg_independent import check_leg, ledger

OUT = study.ROOT / "Reports/rtl_close_high_tp"
STOPS = ("sl", "breakeven", "breakeven_gap")


def audit(t, rr, through, minutes, quotes, chart, ticks=None):
    """Check each order against completed candles and find the first executable quote."""
    armed = t.loc[t.tp_time.notna()]
    be = ticks is not None
    if be:
        pd.testing.assert_series_equal(t.be_time, t.tp_time, check_names=False)
        np.testing.assert_array_equal(armed.be_stop, armed.fill + ticks * study.TICK)
        assert t.loc[t.reason.isin(STOPS[1:]), "be_time"].notna().all()
    j = chart.index.get_indexer(study.minutes(armed.tp_time) // 30)
    assert (j > 0).all()
    np.testing.assert_array_equal(chart.h.to_numpy()[j - 1], armed.tp)
    closes = chart.c.to_numpy()
    entry = chart.index.get_indexer(study.minutes(armed.entry_time) // 30)
    for a, b, target in zip(entry, j, armed.fill + rr * (armed.fill - armed.sl)):
        assert 0 <= a < b and closes[b - 1] >= target
        assert not (closes[a:b - 1] >= target).any()
    start = quote_indices(minutes, armed.tp_time)
    end = quote_indices(minutes, armed.exit_time)
    assert (end >= start).all()
    for a, b, row in zip(start, end, armed.itertuples()):
        threshold = row.tp + (study.TICK if through else 0)
        assert not (quotes[a:b] >= threshold).any()
        stop = row.be_stop if be else row.sl
        assert not (quotes[a:b] <= stop).any()
        if quotes[b] >= threshold:
            assert row.reason == "high_tp"
            assert row.exit_price == (quotes[b] if a == b else row.tp)
        elif quotes[b] <= stop:
            if be and a == b and quotes[b] < stop:
                assert row.reason == "breakeven_gap" and row.exit_price == quotes[b]
            else:
                assert row.reason == ("breakeven" if be else "sl") and row.exit_price == stop
        else:
            assert row.reason in ("flatten", "fallback") and row.exit_price == quotes[b]
    assert t.loc[t.reason.eq("high_tp"), "tp_time"].notna().all()
    assert not t.reason.eq("target").any()


def attribute(base, variant):
    """Separate the change on shared entries from changed signal availability."""
    pairs = base.merge(variant, on=["submitted", "entry_time", "fill", "sl"], how="outer",
                       suffixes=("_base", ""), indicator=True, validate="1:1")
    shared = pairs._merge.eq("both")
    delta = pairs.net.fillna(0) - pairs.net_base.fillna(0)
    armed = shared & pairs.tp_time.notna()
    assert (pairs.reason_base.eq("target") & shared).equals(armed)
    assert pairs.tp_time[armed].eq(pairs.exit_time_base[armed]).all()
    assert delta[shared & ~armed].eq(0).all()
    groups = {"tp": armed & pairs.reason.eq("high_tp"), "stop": armed & pairs.reason.isin(STOPS),
              "session": armed & pairs.reason.isin(["flatten", "fallback"]),
              "added": pairs._merge.eq("right_only"), "skipped": pairs._merge.eq("left_only")}
    row = dict(shared=shared.sum(), shared_orders=armed.sum())
    for name, mask in groups.items():
        row[name] = mask.sum()
        row[name + "_delta"] = delta[mask].sum()
    row["net_change"] = variant.net.sum() - base.net.sum()
    np.testing.assert_allclose(sum(row[k + "_delta"] for k in groups), row["net_change"], atol=1e-8)
    return row


def compare_stops(original, protected):
    """What would the same entries have earned with the original stop?"""
    pairs = original.merge(protected, on=["submitted", "entry_time", "fill", "sl"], how="outer",
                           suffixes=("_old", ""), indicator=True, validate="1:1")
    shared = pairs._merge.eq("both")
    delta = pairs.net.fillna(0) - pairs.net_old.fillna(0)
    stopped = shared & pairs.reason.isin(STOPS[1:])
    assert delta[shared & ~stopped].eq(0).all()
    assert pairs.tp_time[stopped].eq(pairs.tp_time_old[stopped]).all()
    groups = {"saved_sl": stopped & pairs.reason_old.eq("sl"),
              "lost_tp": stopped & pairs.reason_old.eq("high_tp"),
              "session": stopped & pairs.reason_old.isin(["flatten", "fallback"]),
              "added": pairs._merge.eq("right_only"), "skipped": pairs._merge.eq("left_only")}
    row = dict(net_change=protected.net.sum() - original.net.sum())
    for name, mask in groups.items():
        row[name] = mask.sum()
        row[name + "_delta"] = delta[mask].sum()
    np.testing.assert_allclose(sum(row[k + "_delta"] for k in groups), row["net_change"], atol=1e-8)
    return row


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    chart = pd.DataFrame({k: bars[k] for k in "hc"}).groupby(minutes // 30).agg({"h": "max", "c": "last"})
    cutoffs = engine.load_cutoffs()
    for tag, period in zip(("early", "recent"), study.MAIN):
        check_leg(ledger(tag), "RTL", period)
    periods = {p: study.PERIODS[p] for p in study.MAIN}
    periods["2016-Dec 2026"] = ("2016-01-01", "2026-12-05")
    periods.update({str(y): (f"{y}-01-01", f"{y+1}-01-01") for y in range(2016, 2027)})
    OUT.mkdir(exist_ok=True, parents=True)
    rows, changes, stop_changes = [], [], []
    for rule, rr in ((EARLY, 0.1), (RTL, 1.0)):
        modes = [("close", None)]
        for limit in ("high", "through"):
            modes.append((limit, None))
            modes.extend((f"{limit}_be{ticks}", ticks) for ticks in (0, 1, 3))
        for mode, ticks in modes:
            print(rule, mode, flush=True)
            be = ticks is not None
            through = mode.startswith("through")
            t = replay(bars, quotes, rule, cutoffs, high_tp=mode != "close",
                       require_trade_through=through, high_tp_be_ticks=ticks)
            t["net"] = t.gross - 2 * FEE / 100
            if mode == "close":
                check_control(t, load_control(rr))
                base = t
            else:
                audit(t, rr, through, minutes, quotes, chart, ticks)
                if not be:
                    original = t
            t.to_csv(OUT / f"rtl_{rr}_{mode}.csv", index=False, float_format="%.2f")
            for label, (start, end) in periods.items():
                sample = t.loc[t.session.ge(start) & t.session.lt(end)]
                row = metrics(label, rule, sample, minutes, quotes)
                row["exit"] = mode
                if mode != "close":
                    armed = sample.loc[sample.tp_time.notna()]
                    tp = armed.reason.eq("high_tp")
                    row.update(orders=len(armed), immediate=(tp & armed.tp_time.eq(armed.exit_time)).sum(),
                               fills=tp.sum(), stops=armed.reason.isin(STOPS).sum(),
                               be_gaps=armed.reason.eq("breakeven_gap").sum(),
                               session_exits=armed.reason.isin(["flatten", "fallback"]).sum())
                    control = base.loc[base.session.ge(start) & base.session.lt(end)]
                    changes.append(dict(period=label, strategy=rule, exit=mode, **attribute(control, sample)))
                    if be:
                        prior = original.loc[original.session.ge(start) & original.session.lt(end)]
                        stop_changes.append(dict(period=label, strategy=rule, exit=mode,
                                                 **compare_stops(prior, sample)))
                rows.append(row)
    for name, records in (("summary", rows), ("attribution", changes), ("stop_changes", stop_changes)):
        result = pd.DataFrame(records)
        result.round(6).to_csv(OUT / f"{name}.csv", index=False)
        print(result.loc[result.period.str.contains("-")].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
