# Moving the close target after a pullback to the midpoint

December 9, 2026 · Exploratory, Python minute replay · [Midpoint entries](CLOSE_TARGETS.md) · [Baseline studies](../README.md)

## Question

The user's idea: you can't know at entry that a breakout trade will pull back. But once price is back at
the signal candle's midpoint, the original target is three times farther away than the stop. So
recompute the close-confirmed target from the midpoint, and still exit on an M30 close.

## Answer

Keep the original target. The closer the new target, the higher the win rate and the lower the profit.
Bringing the target back to the signal high (1:1 from the midpoint) halves GG's profit and takes a fifth
of RTL's. It earns less in every period and raises daily-close drawdown in every period. A 2:1 target
also earns less in 5 of the 6 strategy periods. Cutting the trade at the midpoint is worst.

## Rules

GG and RTL baselines as usual: one MNQ, $1.05 per round trip, buy stop at the signal high, stop at the
signal low, session cutoffs and early closes. The pullback is the first quote with the ask at or below
the midpoint (bid plus one tick), as in the pullback table in [CLOSE_TARGETS.md](CLOSE_TARGETS.md).
Midpoints round half-ticks up. After the pullback, only M30 closes from that bar on use the new
threshold. The exit is still on the next bar's first quote.

| Arm | Close threshold after the pullback |
|---|---|
| Original | unchanged: high + (high − low) |
| 2:1 from the midpoint | midpoint + (high − low) |
| 1:1 from the midpoint | midpoint + (midpoint − low), which is the signal high |
| Cut at the midpoint (reference) | a sell stop at the midpoint from the fill; original target kept |

An earlier exit frees the single position, so the replay takes later signals the baseline skipped.

## Results

Net after costs, one MNQ.

| Strategy | Arm | June 2010–2015 | 2016–2019 | 2020–Sep 2026 | 2016–Sep 2026 |
|---|---|---:|---:|---:|---:|
| GG | Original | −$5,108 | +$3,636 | +$39,315 | +$42,951 |
| GG | 2:1 | −$5,407 | +$540 | +$36,143 | +$36,682 |
| GG | 1:1 | −$7,039 | +$1,567 | +$19,768 | +$21,334 |
| GG | Cut | −$10,346 | −$3,450 | +$13,764 | +$10,314 |
| RTL | Original | −$7,496 | +$4,417 | +$38,400 | +$42,817 |
| RTL | 2:1 | −$7,697 | +$4,785 | +$32,569 | +$37,354 |
| RTL | 1:1 | −$8,473 | +$2,879 | +$31,398 | +$34,277 |
| RTL | Cut | −$12,632 | −$708 | +$22,357 | +$21,650 |

2016–September 2026:

| Strategy | Arm | Trades | Net win rate | Profit factor | Max daily-close drawdown |
|---|---|---:|---:|---:|---:|
| GG | Original | 17,569 | 43.3% | 1.08 | $4,882 |
| GG | 2:1 | 18,605 | 46.2% | 1.07 | $4,756 |
| GG | 1:1 | 19,986 | 49.9% | 1.04 | $6,691 |
| GG | Cut | 23,833 | 27.2% | 1.02 | $5,858 |
| RTL | Original | 16,668 | 42.9% | 1.09 | $5,781 |
| RTL | 2:1 | 17,389 | 46.0% | 1.08 | $5,255 |
| RTL | 1:1 | 18,307 | 49.2% | 1.08 | $6,064 |
| RTL | Cut | 21,107 | 27.4% | 1.05 | $5,976 |

- About 68% of trades pull back to the midpoint in every period. The cut arm records none, because its
  stop fires first.
- The only gain is RTL 2:1 in 2016–19: +$368, with a lower drawdown. Its drawdown is also lower in
  2020–26 ($5,255 against $5,781), but net is $5,831 lower, so net per dollar of drawdown falls.
- A stop at the midpoint does not even lower the drawdown, in any period: many more trades, most of
  them small losses at the midpoint.

Where the 1:1 loss comes from, 2016–September 2026:

| | GG | RTL |
|---|---:|---:|
| Trades both runs took | −$18,133 (16,595 trades) | −$11,037 (16,534 trades) |
| New trades in the freed time | −$5,559 (3,391 trades) | +$2,537 (1,773 trades) |
| Baseline trades no longer taken | +$2,075 (974 trades) | −$41 (134 trades) |
| Change in net | −$21,617 | −$8,540 |

Most of the loss is on the same trades. The freed time adds trades, but they make up little or nothing.

## Why

With a fair coin, moving the target changes only how often you win and by how much. From the midpoint a
1:1 target wins about half the time and the original target about a quarter, and both are worth zero.
The strategy's profit comes from the small upward tilt over the time a trade is held, and from winners
that run past the threshold because the exit waits for a bar close (the average winner is about +1.6R in
the [trade-paths study](../trade-paths/RESULTS.md)). A closer target holds for less time and caps the
trades that recover: a pulled-back trade that would have gone on to the original target now leaves near
its entry. The trade-paths study saw the same from the other side: at −0.5R, holding on is still worth
about +0.05R.

## Checks and limits

- The original arm is `rtl_weekly_engine.simulate_m30_ea`'s own replay, trade for trade. It matches
  every native GG and RTL baseline trade in `Reports/ym_baselines_20261023` from MT5's history start to
  its last entry: entry and exit minute, requested price, stop, fill and exit price. It reproduces the
  breakout figures in [RESULTS.md](RESULTS.md) and [CLOSE_TARGETS.md](CLOSE_TARGETS.md) to the cent.
- The other arms are Python replays in the MT5 one-minute OHLC model, not native MT5 runs.
- Same 2010–2026 NQ history as every other study here. The idea came from that history.

## Reproduction

```powershell
.\venv\Scripts\python.exe python/compare_pullback_targets.py
```

The script checks the minute file and both tester reports against their frozen hashes. It writes one
trade file per arm, `comparison.csv` and `decomposition.csv` to `Reports/pullback_targets_20261209/` and
prints both tables. [Script](../../../python/compare_pullback_targets.py)
