"""Lower an unfilled RTL order to the first green high after its red signal."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_gg_after_red import metrics
from analyze_rtl_gg_continuation import quote_indices, replay_quotes
from analyze_rtl_gg_merges import EARLY, FEE, RTL, check_control, load_control, replay
from verify_rtl_gg_independent import check_leg, ledger

OUT = study.ROOT / "Reports/rtl_first_green"


def annotate(t, chart, minutes, quotes):
    """Identify replacements independently from the signal bars and verify levels."""
    j = chart.index.get_indexer(study.minutes(t.submitted) // 30)
    assert (j >= 2).all()
    signal, prior = chart.iloc[j - 1], chart.iloc[j - 2]
    green = (signal.c > signal.o).to_numpy()
    np.testing.assert_array_equal(signal.h, t.fill)
    np.testing.assert_array_equal(signal.l, t.sl)
    assert (signal.c != signal.o).all()
    assert (prior.c < prior.o).to_numpy()[green].all()
    assert (prior.h.to_numpy()[green] > signal.h.to_numpy()[green]).all()
    assert (chart.o.to_numpy()[j] < signal.h.to_numpy()).all()
    t["net"] = t.gross - 2 * FEE / 100
    t["green"] = green
    t["red_high"] = np.where(green, prior.h, signal.h)
    # A trade completed before the high was reached can still be followed by
    # a later RTL entry. This flag only describes the life of this position.
    g = t.loc[green]
    enter = quote_indices(minutes, g.entry_time)
    leave = quote_indices(minutes, g.exit_time)
    below = np.zeros(len(t), dtype=bool)
    below[green] = [
        quotes[a:b + 1].max() < high for a, b, high in zip(enter, leave, g.red_high)]
    t["below_red_through_exit"] = below


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    chart = pd.DataFrame({k: bars[k] for k in "ohlc"}).groupby(minutes // 30).agg(
        {"o": "first", "h": "max", "l": "min", "c": "last"})
    cutoffs = engine.load_cutoffs()
    for tag, period in zip(("early", "recent"), study.MAIN):
        check_leg(ledger(tag), "RTL", period)
    periods = {p: study.PERIODS[p] for p in study.MAIN}
    periods["2016-Dec 2026"] = ("2016-01-01", "2026-12-05")
    periods.update({str(y): (f"{y}-01-01", f"{y+1}-01-01") for y in range(2016, 2027)})
    OUT.mkdir(exist_ok=True, parents=True)
    rows = []
    for rule, rr in ((EARLY, 0.1), (RTL, 1.0)):
        for lower in (False, True):
            arm = rule + (" first green" if lower else "")
            t = replay(bars, quotes, rule, cutoffs, lower_on_green=lower)
            if not lower:
                check_control(t, load_control(rr))
            annotate(t, chart, minutes, quotes)
            assert t.green.any() == lower
            t.to_csv(OUT / f"rtl_{rr}_{'green' if lower else 'control'}.csv", index=False,
                     float_format="%.2f")
            for label, (start, end) in periods.items():
                sample = t.loc[t.session.ge(start) & t.session.lt(end)]
                row = metrics(label, arm, sample, minutes, quotes)
                green = sample.loc[sample.green]
                below = green.loc[green.below_red_through_exit.eq(True)]
                row.update(green_fills=len(green), green_net=green.net.sum(),
                           below_red=len(below), below_red_wins=below.net.gt(0).sum())
                rows.append(row)
    summary = pd.DataFrame(rows)
    summary.round(6).to_csv(OUT / "summary.csv", index=False)
    print(summary.loc[summary.period.str.contains("-")].round(3).to_string(index=False))
    print(summary.pivot(index="period", columns="strategy", values="net").round(2).to_string())


if __name__ == "__main__":
    main()
