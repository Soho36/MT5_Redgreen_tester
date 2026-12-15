"""Audit M30 shorts for path ambiguity using only M1 OHLC or one-second OHLC."""
import argparse

import numpy as np
import pandas as pd

import red_open_range as rr
import red_open_short as base

RUN = rr.RUN / "path_audit"


def classify(p, minimum, step=base.TICK):
    """First possible signal sub-bar. Keep only a forced entry and a known stop sequence.

    Level fills within sub-bars and worse fills on opening gaps, as in base.replay.
    Extra visits to the extremes are allowed. Entry/exit times are sub-bar indices.
    """
    peak = p[0][0]
    arm, trigger = peak + minimum, peak - step
    for i, (o, h, low, c) in enumerate(p):
        known = max(peak, o)
        peak = max(known, h)
        if peak < arm or low > trigger:
            continue
        if known < arm:
            return "rise_and_cross", i
        if o <= trigger:
            return "entry_at_open", i
        if h > known:
            return "new_high", i
        if h == known and c < known:
            return "possible_retouch", i
        # A close at the known stop forces a stop after the cross.
        return ("forced_stop" if h == known else "separate"), i
    return "none", -1


AMBIGUOUS = {"rise_and_cross", "new_high", "possible_retouch"}


def signature(row):
    if row is None:
        return None
    return row[4], row[5], row[3], row[7], row[9]


def audit(t, prices, bars, points):
    paths = [base.path(prices, m) for m in ("directional", "high_first", "low_first")]
    rows = []
    for start, a, b, tick_sum, avg in bars.itertuples(index=False, name=None):
        levels = rr.thresholds(tick_sum)
        levels = {"fixed": points, "30%": levels["30%"], "floor5": levels["30%_floor5"]}
        p = prices[a:b].tolist()
        if max(x[1] for x in p) < p[0][0] + min(levels.values()):
            continue
        runs = [{r[0]: r for r in base.replay(path[a:b].ravel().tolist(), levels)} for path in paths]
        for rule, minimum in levels.items():
            kind, i = classify(p, minimum)
            d, h, low = [run.get(rule) for run in runs]
            if kind == "none":
                assert d is h is low is None
                continue
            assert h is not None and h[4] == i
            ambiguous = kind in AMBIGUOUS
            different = signature(h) != signature(low)
            if not ambiguous:
                assert signature(d) == signature(h) == signature(low)
            rows.append((start, rule, minimum, kind, ambiguous, different, low is None,
                         d is not None, pd.Timestamp(t[a+i], unit="s"),
                         d[5] if d else None, d[3] if d else None, d[7] if d else None,
                         d[9] if d else None, (d[5]-d[9])*base.POINT-base.FEE if d else None))
    return pd.DataFrame(rows, columns="start rule minimum reason ambiguous two_paths_differ "
                        "entry_optional baseline possible_time entry stop stopped exit net".split())


def measure(x, bars):
    d = x[x.baseline]
    clean = x[~x.ambiguous]
    assert len(clean) + d.ambiguous.sum() == len(d)
    return dict(bars=len(bars), possible=len(x), ambiguous_possible=x.ambiguous.sum(),
                optional=x.entry_optional.sum(), baseline=len(d), baseline_net=d.net.sum(),
                order_diff=d.two_paths_differ.sum(), ambiguous=d.ambiguous.sum(),
                ambiguous_pct=d.ambiguous.mean()*100, ambiguous_net=d[d.ambiguous].net.sum(),
                **{k: int(d.reason.eq(k).sum()) for k in sorted(AMBIGUOUS)},
                retained=len(clean), retained_net=clean.net.sum(), retained_avg=clean.net.mean(),
                retained_stopped=clean.stopped.sum(), retained_wins=(clean.net > 0).sum())


def main(points):
    out = RUN / f"points_{points:g}"
    out.mkdir(parents=True, exist_ok=True)
    stats = []
    for name in ("NQ_1m", "MNQ_1s", "MNQ_1m"):
        if name == "NQ_1m":
            t, p = base.minutes()
        elif name == "MNQ_1s":
            t, p = base.seconds()
        else:
            t, p = base.coarsen(t, p)
        bars = rr.prepare(t, p, "2016-01-01")
        x = audit(t, p, bars, points)
        if points == 10:
            original = pd.read_csv(rr.RUN / f"{name}_trades.csv", parse_dates=["start"],
                                   usecols=["rule", "start", "entry", "high", "exit", "net"])
            for rule, prior in [("fixed", "10pt"), ("30%", "30%"), ("floor5", "30%_floor5")]:
                old = original[original.rule == prior].rename(columns={"high": "stop"})
                new = x[(x.rule == rule) & x.baseline]
                cols = ["start", "entry", "stop", "exit", "net"]
                pd.testing.assert_frame_equal(old[cols].reset_index(drop=True), new[cols].reset_index(drop=True),
                                              check_dtype=False)
        x.to_csv(out / f"{name}_events.csv", index=False, float_format="%.4f")
        x[~x.ambiguous].to_csv(out / f"{name}_filtered.csv", index=False, float_format="%.4f")
        groups = {"full": bars}
        if name == "NQ_1m":
            groups.update({"2016-19": bars[bars.start.dt.year < 2020], "2020+": bars[bars.start.dt.year >= 2020]})
            groups.update({str(year): g for year, g in bars.groupby(bars.start.dt.year)})
        for period, group in groups.items():
            for rule, g in x[x.start.between(group.start.iloc[0], group.start.iloc[-1])].groupby("rule"):
                stats.append(dict(data=name, period=period, rule=rule, **measure(g, group)))
        pd.DataFrame(stats).to_csv(out / "summary.csv", index=False, float_format="%.6f")
        print(name, "verified", len(x), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--points", type=float, default=10.)
    value = parser.parse_args().points
    if not np.isfinite(value) or value <= 0 or value % base.TICK:
        parser.error("Use a positive multiple of 0.25")
    main(value)
