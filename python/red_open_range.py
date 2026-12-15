"""M30 open recross short with a volatility-scaled minimum rise."""
import numpy as np
import pandas as pd

import red_open_short as base

RUN = base.RUN / "range20"
WINDOW = 20
PCTS = (5, 10, 15, 20, 25, 30, 40, 50, 75, 100)
FIXED = "10pt"


def rolling_range(t, prices):
    """Use every completed chart bar including bars outside the entry window."""
    slots = t // 1800
    i = np.flatnonzero(np.r_[True, np.diff(slots) != 0])
    high = np.maximum.reduceat(prices[:, 1], i)
    low = np.minimum.reduceat(prices[:, 2], i)
    bar_ticks = np.rint((high - low) / base.TICK).astype(np.int64)
    return pd.Series(bar_ticks, index=i).shift().rolling(WINDOW).sum()


def thresholds(tick_sum):
    # Integer ceiling avoids rounding an exact tick up through floating point error.
    div = WINDOW * 100
    levels = {f"{p}%": max(1, (p * tick_sum + div - 1) // div) * base.TICK for p in PCTS}
    return {FIXED: 10.0, **levels, "30%_floor5": max(5.0, levels["30%"])}


def prepare(t, prices, since):
    bars = base.candles(t, prices)
    bars["tick_sum"] = rolling_range(t, prices).reindex(bars["first"]).to_numpy()
    bars = bars.loc[bars.start.ge(since) & bars.tick_sum.notna()].reset_index(drop=True)
    bars["tick_sum"] = bars.tick_sum.astype(int)
    bars["avg_range"] = bars.tick_sum * base.TICK / WINDOW
    return bars


def run(t, prices, bars, mode):
    nodes = base.path(prices, mode)
    rows = []
    for start, a, b, tick_sum, avg in bars.itertuples(index=False, name=None):
        levels = thresholds(tick_sum)
        for row in base.replay(nodes[a:b].ravel().tolist(), levels):
            rule, minimum, opening, high, offset, entry, early, stopped, hit, exit_px, exit_1r, _ = row
            rows.append((start, t[a + offset], avg, rule, minimum, opening, high, entry, early,
                         stopped, hit, exit_px, exit_1r))
    x = pd.DataFrame(rows, columns="start time avg_range rule minimum open high entry earlier_red "
                     "stopped hit_1r exit exit_1r".split())
    x["time"] = pd.to_datetime(x.time, unit="s")
    x["risk"] = x.high - x.entry
    x["net"] = (x.entry-x.exit) * base.POINT - base.FEE
    x["net_1r"] = (x.entry-x.exit_1r) * base.POINT - base.FEE
    assert (x.high-x.open >= x.minimum).all() and (x.entry <= x.open - base.TICK).all()
    assert not x.duplicated(["start", "rule"]).any()
    return x


def check_fixed(name, x, bars):
    """Match the original fixed ledger on the identical post-warmup opportunities."""
    path = base.RUN / f"{name}_trades.csv"
    if not path.exists():
        return
    cols = ["start", "time", "open", "high", "entry", "exit", "earlier_red", "net", "net_1r"]
    old = pd.read_csv(path, usecols=cols+["rule"], parse_dates=["start", "time"])
    old = old.loc[old.rule.eq("10") & old.start.isin(bars.start), cols]
    new = x.loc[x.rule.eq(FIXED), cols]
    pd.testing.assert_frame_equal(old.reset_index(drop=True), new.reset_index(drop=True), check_dtype=False)
    print("Fixed ledger matched", len(new), flush=True)


def scores(g, n_bars, n_days):
    pnl = g.net.to_numpy()
    cumul = np.r_[0., pnl.cumsum()]
    return dict(bars=n_bars, sessions=n_days, trades=len(g), participation=100*len(g)/n_bars,
                mean_risk=g.risk.mean(), stop_pct=g.stopped.mean()*100, win_pct=100*g.net.gt(0).mean(),
                net_avg=pnl.mean(), net=pnl.sum(), per_day=pnl.sum()/n_days,
                net_r=(g.net/(g.risk*base.POINT)).mean(), dd=(np.maximum.accumulate(cumul)-cumul).max(),
                extra_tick=pnl.sum()-base.TICK*base.POINT*len(g), net_1r=g.net_1r.sum())


def compare(frame, bars, subset, bootstrap):
    """Sample pairs of complete dates, including days with no trade for either rule."""
    dates = bars.start.dt.normalize().unique()
    if subset == "recross":
        frame = frame[frame.earlier_red]
    elif subset == "first_red":
        frame = frame[~frame.earlier_red]
    daily = frame.groupby([frame.start.dt.normalize(), "rule"]).net.sum().unstack(fill_value=0)
    daily = daily.reindex(index=dates, columns=list(thresholds(0)), fill_value=0)
    if bootstrap:
        draw = np.random.default_rng(42).integers(len(dates), size=(10000, len(dates)))
    for rule, g in frame.groupby("rule", sort=False):
        delta = daily[rule].to_numpy() - daily[FIXED].to_numpy()
        info = dict(subset=subset, rule=rule, delta=delta.sum(), delta_day=delta.mean(),
                    **scores(g, len(bars), len(dates)))
        if bootstrap:
            info["lo_day"], info["hi_day"] = np.percentile(delta[draw].mean(axis=1), [2.5, 97.5])
        yield info


def describe(bars):
    """Typical minimum over all eligible candles, before conditioning on an entry."""
    avg = bars.avg_range
    # Retain flat lookbacks in the replay. A relative percentage is undefined for them.
    positive = avg[avg > 0]
    levels = pd.DataFrame([thresholds(v) for v in bars.tick_sum])
    return dict(median_range=avg.median(), mean_range=avg.mean(), fixed_pct=1000/avg.median(),
                defined_pct_bars=len(positive), mean_fixed_pct=(1000/positive).mean(), pct_of_mean=1000/avg.mean(),
                floor_raised=int((levels["30%"] < 5).sum()),
                floor_raised_pct=100*(levels["30%"] < 5).mean(),
                **{f"min_{p}": levels[f"{p}%"].median() for p in (10, 20, 25, 30)})


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    stats, scales = [], []
    for name in ("MNQ_1s", "MNQ_1m", "NQ_1m"):
        if name == "MNQ_1s":
            t, prices = base.seconds()
        elif name == "MNQ_1m":
            t, prices = base.coarsen(t, prices)
        else:
            t, prices = base.minutes()
        bars = prepare(t, prices, "2016-01-01")
        print(name, len(bars), bars.start.min(), bars.start.max(), flush=True)
        if name == "MNQ_1s":
            ref = bars.copy()
        if name == "MNQ_1m":
            pd.testing.assert_frame_equal(bars[["start", "tick_sum"]], ref[["start", "tick_sum"]])
        periods = {"full": bars}
        if name == "NQ_1m":
            periods.update({"2016-19": bars[bars.start.dt.year < 2020],
                            "2020+": bars[bars.start.dt.year >= 2020]})
            periods.update({str(year): group for year, group in bars.groupby(bars.start.dt.year)})
        for period, group in periods.items():
            scales.append(dict(data=name, period=period, bars=len(group), **describe(group)))
        if name == "NQ_1m":
            pd.DataFrame(scales).to_csv(RUN / "scales.csv", index=False, float_format="%.6f")
        for mode in ("directional", "low_first", "high_first"):
            x = run(t, prices, bars, mode)
            if mode == "directional":
                check_fixed(name, x, bars)
                x.to_csv(RUN / f"{name}_trades.csv", index=False, float_format="%.5f")
            for period, group in periods.items():
                frame = x.loc[x.start.between(group.start.iloc[0], group.start.iloc[-1])]
                for subset in ("all", "recross", "first_red"):
                    for row in compare(frame, group, subset, name == "MNQ_1s"):
                        stats.append(dict(data=name, mode=mode, period=period, **row))
            print(mode, len(x), flush=True)
    pd.DataFrame(stats).to_csv(RUN / "summary.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
