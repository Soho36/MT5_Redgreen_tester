"""Short the first M30 open-minus-one-tick cross after a qualifying rise.

Run from the project root with the project venv. No terminal connection needed.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from compare_small_targets import CACHE, SOURCE
from project_paths import PROJECT_ROOT
from rtl_weekly_engine import load_cutoffs, load_minutes, low_first

RUN = PROJECT_ROOT / "Reports/red_open_short_20261215"
SECONDS = Path(r"F:\DATABENTO\1s\MNQ_ohlcv-1s.csv")
TICK = 0.25
POINT = 2.0
FEE = 1.02
FIXED = (0.25, 2, 4, 5, 10, 20)
WINDOW = 20


def seconds():
    cache = RUN / "mnq_seconds.npz"
    if cache.exists():
        with np.load(cache) as z:
            return z["time"], z["prices"]
    # Fixed March roll date from the project's prior-session NQ volume schedule.
    blocks = []
    for d in pd.read_csv(SECONDS, usecols=["ts_event", "open", "high", "low", "close", "symbol"],
                         chunksize=400_000):
        clock = pd.to_datetime(d.ts_event.str[:19], utc=True).dt.tz_convert("America/Chicago")
        s = clock.dt.tz_localize(None) + pd.Timedelta(hours=8)
        keep = d.symbol.eq(np.where(s < "2026-03-17", "MNQH6", "MNQM6"))
        x = d.loc[keep, ["open", "high", "low", "close"]].copy()
        x.index = s[keep]
        blocks.append(x)
    data = pd.concat(blocks)
    time = data.index.to_numpy(dtype="datetime64[s]").astype(np.int64)
    prices = data.to_numpy(dtype=float)
    np.savez(cache, time=time, prices=prices)
    return time, prices


def minutes():
    b = load_minutes(CACHE, SOURCE)
    start = np.searchsorted(b["date"], 20151201)
    t = (b["day"][start:] * 1440 + b["minute"][start:]) * 60
    return t, np.column_stack([b[k][start:] for k in "ohlc"])


def coarsen(t, prices):
    i = np.flatnonzero(np.r_[True, np.diff(t // 60) != 0])
    j = np.r_[i[1:] - 1, len(t) - 1]
    return t[i] // 60 * 60, np.column_stack([
        prices[i, 0], np.maximum.reduceat(prices[:, 1], i),
        np.minimum.reduceat(prices[:, 2], i), prices[j, 3]])


def candles(t, prices):
    """Eligible half hours with prints in the opening and closing minutes."""
    assert (np.diff(t) > 0).all() and (prices % TICK == 0).all()
    assert (prices[:, 1] == prices.max(axis=1)).all() and (prices[:, 2] == prices.min(axis=1)).all()
    slot = t // 1800
    i = np.flatnonzero(np.r_[True, np.diff(slot) != 0])
    j = np.r_[i[1:], len(slot)]
    start = pd.to_datetime(slot[i] * 1800, unit="s")
    cut = pd.Series(start.strftime("%Y%m%d").astype(int)).map(load_cutoffs()).fillna(1410).to_numpy()
    minute = slot[i] % 48 * 30
    ok = (minute >= 60) & (minute + 30 <= cut) & (t[i] % 1800 < 60) & (t[j-1] % 1800 >= 1740)
    return pd.DataFrame(dict(start=start[ok], first=i[ok], end=j[ok]))


def path(prices, mode):
    o, h, l, c = prices.T
    if mode == "directional":
        first = low_first(o, c)
        return np.column_stack((o, np.where(first, l, h), np.where(first, h, l), c))
    if mode == "high_first":
        return prices
    if mode == "low_first":
        return prices[:, [0, 2, 1, 3]]
    raise ValueError(mode)


def replay(p, levels):
    """Ordered OHLC nodes. Interpolate stops within a sub-bar, respect opening gaps."""
    opening = peak = p[0]
    trigger = opening - TICK
    pending = sorted((opening + value, key) for key, value in levels.items())[::-1]
    earlier_red = False
    for i, price in enumerate(p):
        if price > peak:
            peak = price
        if price > trigger:
            continue
        if peak >= pending[-1][0]:
            entry = price if i % 4 == 0 else trigger
            target = 2 * entry - peak
            stop, hit = None, price <= target  # trigger and target on the same downward leg
            for j in range(i + 1, len(p)):
                if p[j] >= peak:
                    stop = p[j] if j % 4 == 0 else peak
                    break
                if p[j] <= target:
                    hit = True
            exit_price = p[-1] if stop is None else stop
            while pending and peak >= pending[-1][0]:
                _, key = pending.pop()
                yield (key, levels[key], opening, peak, i // 4, entry, earlier_red,
                       stop is not None, hit, exit_price, target if hit else exit_price, p[-1])
            if not pending:
                return
        earlier_red = True


def prior_mean(daily):
    total = sum(n for _, n in daily)
    if len(daily) < WINDOW or not total:
        return None
    return np.ceil(sum(s for s, _ in daily) / total / TICK) * TICK


def study(t, prices, bars, mode):
    nodes = path(prices, mode)
    daily, rows = [], []
    for _, group in bars.groupby(bars.start.dt.date):
        levels = {str(f): f for f in FIXED}
        threshold = prior_mean(daily)
        if threshold is not None:
            levels["prior_mean"] = threshold
        total, count = 0, 0
        for start, a, b in group.itertuples(index=False, name=None):
            p = nodes[a:b].ravel().tolist()
            for row in replay(p, levels):
                if row[0] == "0.25":
                    total += row[3] - row[2]
                    count += 1
                rows.append((start, t[a + row[4]], threshold, *row))
        daily = (daily + [(total, count)])[-WINDOW:]
    df = pd.DataFrame(rows, columns="start time prior rule minimum open high offset entry earlier_red stopped "
                      "hit_1r exit exit_1r close".split())
    df["time"] = pd.to_datetime(df.time, unit="s")
    df["rise"] = df.high - df.open
    df["risk"] = df.high - df.entry
    df["gross"] = (df.entry - df.exit) * POINT
    df["net"] = df.gross - FEE
    df["net_1r"] = (df.entry - df.exit_1r) * POINT - FEE
    df["red"] = df.close < df.open
    assert (df.rise >= df.minimum).all() and (df.entry <= df.open - TICK).all()
    assert not df.duplicated(["start", "rule"]).any()
    return df.drop(columns="offset")


def summary(x):
    return dict(trades=len(x), sessions=x.start.dt.normalize().nunique(), mean_min=x.minimum.mean(),
                mean_rise=x.rise.mean(), median_rise=x.rise.median(), mean_risk=x.risk.mean(),
                median_seconds=(x.time-x.start).dt.total_seconds().median(),
                prior_red_pct=100*x.earlier_red.mean(), red_pct=100*x.red.mean(),
                stop_pct=100*x.stopped.mean(), hit_pct=100*x.hit_1r.mean(),
                win_pct=100*(x.net > 0).mean(), gross_avg=x.gross.mean(), net_avg=x.net.mean(),
                net=x.net.sum(), extra_tick_avg=x.net.mean()-POINT*TICK, net_1r_avg=x.net_1r.mean())


def diagnostics(x, dates):
    """Check first versus later crosses, concentration and session uncertainty."""
    rows = []
    for rule, g in x.groupby("rule"):
        for subset, z in [("all", g), ("first_red", g[~g.earlier_red]), ("recross", g[g.earlier_red])]:
            calendar = dates[WINDOW:] if rule == "prior_mean" else dates
            d = z.groupby(z.start.dt.normalize()).net.agg(["sum", "count"]).reindex(calendar, fill_value=0)
            n = len(d)
            draw = np.random.default_rng(42).integers(n, size=(10000, n))
            sample = d.to_numpy()[draw].sum(axis=1)
            valid = sample[:, 1] > 0
            lo, hi = np.percentile(sample[valid, 0] / sample[valid, 1], [2.5, 97.5])
            rows.append(dict(rule=rule, subset=subset, lo=lo, hi=hi,
                             stop_given_red_pct=100*z.loc[z.red, "stopped"].mean(),
                             best_day=d["sum"].max(), without_best_day=z.net.sum()-d["sum"].max(),
                             **summary(z)))
    pd.DataFrame(rows).to_csv(RUN / "diagnostics.csv", index=False, float_format="%.6f")


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    stats = []
    for name in ("MNQ_1s", "MNQ_1m", "NQ_1m"):
        if name == "MNQ_1s":
            t, prices = seconds()
        elif name == "MNQ_1m":
            t, prices = coarsen(t, prices)
        else:
            t, prices = minutes()
        bars = candles(t, prices)
        print(name, len(bars), bars.start.min(), bars.start.max(), flush=True)
        for mode in ("directional", "high_first", "low_first"):
            x = study(t, prices, bars, mode)
            if name == "NQ_1m":
                x = x[x.start >= "2016-01-01"]
            if mode == "directional":
                if name == "MNQ_1s":
                    diagnostics(x, bars.start.dt.normalize().unique())
                x.to_csv(RUN / f"{name}_trades.csv", index=False, float_format="%.4f")
            periods = {"full": x, "after_warmup": x[x.prior.notna()]}
            if name == "NQ_1m":
                periods = {"2016-19": x[x.start < "2020-01-01"], "2020+": x[x.start >= "2020-01-01"]}
            for period, frame in periods.items():
                for rule, trades in frame.groupby("rule"):
                    stats.append(dict(data=name, mode=mode, period=period, rule=rule, **summary(trades)))
            pd.DataFrame(stats).to_csv(RUN / "summary.csv", index=False, float_format="%.6f")
            print(mode, len(x), flush=True)


if __name__ == "__main__":
    main()
