"""Cross the original far-below VWAP filter with the 3x first-green cancellation."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_gg_after_red import metrics
from analyze_rtl_first_green_decline import OUT as DECLINE, decline, paired_months
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import EARLY, FEE, RTL, check_control, load_control, replay
from build_rtl_vwap_features import OUT as VWAP

OUT = study.ROOT / "Reports/rtl_decline_vwap"


def features(bars, minutes):
    # Check source minutes against the replay cache before attaching exchange volume.
    parts = []
    offset = 0
    for raw in pd.read_csv(study.SOURCE, sep="\t", chunksize=500000):
        stop = offset + len(raw)
        times = pd.to_datetime(raw["<DATE>"] + " " + raw["<TIME>"], format="%Y.%m.%d %H:%M:%S")
        np.testing.assert_array_equal(study.minutes(times), minutes[offset:stop])
        for k, name in zip("ohlc", ("OPEN", "HIGH", "LOW", "CLOSE")):
            np.testing.assert_array_equal(raw[f"<{name}>"], bars[k][offset:stop])
        parts.append(raw["<VOL>"].to_numpy())
        offset = stop
    volume = np.concatenate(parts)
    assert len(volume) == len(minutes) and (volume > 0).all()
    first = np.flatnonzero(np.r_[True, np.diff(minutes // 30) != 0])
    chart = pd.DataFrame({k: bars[k] for k in "ohlc"}).groupby(minutes // 30).agg(
        {"o": "first", "h": "max", "l": "min", "c": "last"})
    dates = bars["date"][first]
    switches = engine.roll_switches(dates[-1], study.SOURCE.with_name(engine.ROLLS.name))
    switch = np.isin(dates, switches) & np.r_[True, np.diff(dates) != 0]
    assert switch.sum() == len(switches)
    chart["drop6"] = decline(chart, switch)
    pv = (bars["h"] + bars["l"] + bars["c"]) / 3 * volume
    sums = pd.DataFrame({"pv": np.add.reduceat(pv, first),
                         "vol": np.add.reduceat(volume, first)}, index=chart.index).groupby(dates).cumsum()
    chart["vwap"] = sums.pv / sums.vol
    prev = chart.c.shift()
    tr = np.maximum(chart.h, prev) - np.minimum(chart.l, prev)
    chart["a20"] = tr.rolling(20).mean()
    chart["far"] = (chart.c < chart.vwap - chart.a20) & chart.a20.gt(0)
    # First quote of the next chart bar is the decision time. No stale VWAP across dates.
    chart["block"] = chart.far & np.r_[dates[1:] == dates[:-1], False]
    old = pd.read_csv(VWAP / "features_full_hlc3.csv", parse_dates=["bar_time"],
                      usecols=["bar_time", "vwap", "a20", "distance"])
    ref = chart.loc[study.minutes(old.bar_time) // 30]
    for col in ("vwap", "a20"):
        np.testing.assert_allclose(ref[col], old[col], atol=1e-8, rtol=0)
    np.testing.assert_array_equal(ref.far, old.distance.eq("far_below"))
    print(f"Matched {len(old)} archived M30 observations", flush=True)
    return chart


def decisions(log, chart):
    events = pd.DataFrame(log, columns=["submitted", "cancelled"])
    idx = chart.index.get_indexer(study.minutes(events.submitted) // 30)
    assert (idx >= 1).all() and events.submitted.is_unique
    red, green = chart.iloc[idx - 1], chart.iloc[idx]
    assert (red.o > red.c).all() and (green.c > green.o).all()
    assert red.drop6.ge(3).all() and (green.h.to_numpy() < red.h.to_numpy()).all()
    events["blocked"] = red.block.to_numpy()
    events["session"] = events.submitted.dt.normalize()
    return events


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    chart = features(bars, minutes)
    quotes = replay_quotes(bars)
    cutoffs = engine.load_cutoffs()
    steep = set(chart.index[chart.drop6.ge(3)])
    far = set(chart.index[chart.block])
    OUT.mkdir(exist_ok=True, parents=True)
    rows, overlaps = [], []
    for rule, rr in ((EARLY, 0.1), (RTL, 1.0)):
        for use_vwap in (False, True):
            for cancel in (False, True):
                log = []
                arm = ("VWAP" if use_vwap else "Original") + (" + cancel" if cancel else "")
                t = replay(bars, quotes, rule, cutoffs, lower_on_green=cancel, cancel_only=cancel,
                           lower_red_slots=steep if cancel else None,
                           blocked_red_slots=far if use_vwap else (), cancellation_log=log)
                t["net"] = t.gross - 2 * FEE / 100
                idx = chart.index.get_indexer(study.minutes(t.submitted) // 30)
                assert (idx >= 1).all()
                t["blocked"] = chart.block.to_numpy()[idx - 1]
                if use_vwap:
                    assert not t.blocked.any()
                else:
                    ref = pd.read_csv(DECLINE / f"rtl_{rr}_drop_cancel_3.csv",
                                      parse_dates=["session", "submitted", "entry_time", "exit_time"]) if cancel else load_control(rr)
                    check_control(t, ref)
                if cancel:
                    events = decisions(log, chart)
                    if use_vwap:
                        assert not events.blocked.any()
                    events.to_csv(OUT / f"cancel_{rr}_vwap_{int(use_vwap)}.csv", index=False)
                else:
                    base = t
                for period in study.MAIN:
                    sample, ref = study.period(t, period), study.period(base, period)
                    row = metrics(period, rule, sample, minutes, quotes)
                    row["arm"] = arm
                    if cancel:
                        row["delta"] = sample.net.sum() - ref.net.sum()
                        row["low"], row["high"] = paired_months(ref, sample, *study.PERIODS[period])
                        e = study.period(events, period)
                        hits = ref.merge(e, on="submitted", validate="1:1", suffixes=("", "_cancel"))
                        assert (hits.entry_time > hits.cancelled).all()
                        assert (hits.blocked == hits.blocked_cancel).all()
                        overlaps.append(dict(period=period, strategy=rule, vwap=use_vwap,
                                             cancelled=len(e), overlap=e.blocked.sum(),
                                             would_fill=len(hits), fill_overlap=hits.blocked.sum(),
                                             all_far_fills=ref.blocked.sum(), far_net=hits.loc[hits.blocked, "net"].sum(),
                                             other_net=hits.loc[~hits.blocked, "net"].sum()))
                    rows.append(row)
                print(rule, arm, "complete", flush=True)
    for name, items in (("summary", rows), ("overlap", overlaps)):
        data = pd.DataFrame(items)
        data.round(6).to_csv(OUT / f"{name}.csv", index=False)
        print(data.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
