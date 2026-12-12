"""Short red M30 closes on the December continuous NQ build, sized as one MNQ."""
import numpy as np
import pandas as pd

from compare_small_targets import CACHE, PERIODS, POINT, SOURCE, TICK
from project_paths import PROJECT_ROOT
from rtl_weekly_engine import CUTOFF, load_cutoffs, load_minutes, low_first

OUT = PROJECT_ROOT / "Reports/red_close_short_20261211"
FEE = 1.02  # $0.51 per side


def replay(bars, cutoffs):
    date, day, minute = (bars[key] for key in ("date", "day", "minute"))
    o, h, l, c = (bars[key] for key in "ohlc")
    time = day * 1440 + minute
    assert (np.diff(time) > 0).all()
    first = np.flatnonzero(np.r_[True, np.diff(time // 30) != 0])
    last = np.r_[first[1:] - 1, len(time) - 1]
    high, low = np.maximum.reduceat(h, first), np.minimum.reduceat(l, first)
    lowfirst = low_first(o, c)
    trades = []
    skipped_zero = 0
    busy = 0
    last_exit = -1
    for start, end, stop, target in zip(first, last, high, low):
        boundary = minute[start] // 30 * 30 + 30
        cutoff = cutoffs.get(date[end], CUTOFF)
        entry = c[end]
        if (minute[end] != boundary - 1 or boundary < 60 or boundary >= cutoff
                or entry >= o[start] or end + 1 == len(time)):
            continue
        if entry == target:
            skipped_zero += 1
            continue
        if end < last_exit:
            busy += 1
            continue
        # A previous bracket or cutoff fills before a new sell at this minute's close.
        for j in range(end + 1, len(time)):
            ask = o[j] + TICK
            ambiguous = False
            if ask >= stop:
                price, reason = ask, "stop"
            elif ask <= target:
                price, reason = ask, "target"
            elif date[j] != date[end] or minute[j] >= cutoff:
                price, reason = ask, "session"
            else:
                hit_stop = h[j] + TICK >= stop
                hit_target = l[j] + TICK <= target
                ambiguous = hit_stop and hit_target
                if hit_target and (not hit_stop or lowfirst[j]):
                    price, reason = target, "target"
                elif hit_stop:
                    price, reason = stop, "stop"
                elif j == len(time) - 1:
                    price, reason = c[j] + TICK, "end_of_data"
                else:
                    continue
            gross = (entry - price) * POINT
            trades.append((time[end], time[j], entry, stop, target, price, reason,
                           ambiguous, gross, gross - FEE))
            last_exit = j
            break
    frame = pd.DataFrame(trades, columns=["entry_minute", "exit_minute", "entry", "stop",
                          "target", "exit", "reason", "ambiguous", "gross", "net"])
    for col in ("entry_minute", "exit_minute"):
        frame[col] = pd.to_datetime(frame[col], unit="m")
    return frame, skipped_zero, busy


def main():
    bars = load_minutes(cache=CACHE, source=SOURCE)
    frame, zero, busy = replay(bars, load_cutoffs())
    assert (frame.target < frame.entry).all() and (frame.entry < frame.stop).all()
    assert (frame.exit_minute > frame.entry_minute).all()
    assert (frame.entry_minute.iloc[1:].to_numpy() >= frame.exit_minute.iloc[:-1].to_numpy()).all()
    rows = []
    for period, (start, end) in PERIODS.items():
        t = frame[(frame.entry_minute >= start) & (frame.entry_minute < end)]
        wins, losses = t.net[t.net > 0], t.net[t.net < 0]
        equity = np.r_[0, t.net.cumsum()]
        rows.append(dict(period=period, trades=len(t), gross=t.gross.sum(), net=t.net.sum(),
                         win_pct=100 * len(wins) / len(t), mean_win=wins.mean(),
                         mean_loss=losses.mean(), profit_factor=wins.sum() / -losses.sum(),
                         realized_dd=max(np.maximum.accumulate(equity) - equity),
                         ambiguous=int(t.ambiguous.sum())))
    result = pd.DataFrame(rows)
    assert result.trades.sum() == len(frame)
    OUT.mkdir(exist_ok=True, parents=True)
    frame.to_csv(OUT / "trades.csv", index=False, float_format="%.2f")
    result.to_csv(OUT / "summary.csv", index=False, float_format="%.4f")
    print(result.round(3).to_string(index=False))
    print("Zero target distance:", zero, "eligible signals skipped while busy:", busy)
    print(frame.reason.value_counts().to_string())


if __name__ == "__main__":
    main()
