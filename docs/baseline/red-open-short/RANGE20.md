# Scaling the rise before a short by the last 20 M30 ranges

15 December 2026 · Follow-up to the [fixed minimum study](RESULTS.md)

**A percentage keeps entry frequency stable. No percentage clearly beat 10 points on profit and drawdown.** In the MNQ second replay, 30% came closest on total net, taking 37% fewer trades, with a larger average stop and a larger realized drawdown. The 20% comparison chosen before the replay earned much less at similar volume. The 30% result is exploratory because it was selected from the sweep.

## Rule

For each new half hour take the arithmetic mean of high minus low for the 20 previous chart candles. Include candles outside the entry window, carry across sessions, and exclude the current candle. Multiply by the chosen fraction and round up to a 0.25-point tick, minimum one tick. The minimum stays fixed for that candle. An average range of 50 points gives a 10-point minimum at 20% and a 15-point minimum at 30%.

After the required rise, sell at open minus one tick. Freeze the running high at entry as the stop. One trade per bar per rule. Mark any survivor at the M30 close. Earlier dips are allowed unless specified. The [original replay](RESULTS.md) describes the clock, session filters, gaps and OHLC path assumptions. One MNQ at $2 per point, $1.02 round-trip fee and no additional slippage unless shown. Drawdown uses closed trades only.

## MNQ one-second results

24 December 2025 to 23 March 2026 UTC, 63 session dates including partial dates. The common sample has 2,749 eligible candles after dropping 20 for warm-up. The median rolling average range was 54.41 points. The median 20% minimum was 11 points, and the median 30% minimum was 16.50.

| Rise | Trades | Stop hit | Mean risk in points | Net/trade | Net | Max drawdown | Net with one extra tick per round trip |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10 points | 1,369 | 50.3% | 20.60 | $2.40 | $3,283 | $1,677 | $2,598 |
| 5% | 2,319 | 75.6% | 9.54 | $0.51 | $1,175 | $1,891 | $15 |
| 10% | 1,944 | 63.3% | 14.27 | $0.36 | $704 | $2,172 | −$268 |
| 15% | 1,638 | 55.7% | 17.96 | −$0.68 | −$1,120 | $2,624 | −$1,939 |
| 20% | 1,342 | 47.4% | 21.49 | $0.69 | $921 | $1,932 | $250 |
| 25% | 1,079 | 41.1% | 25.25 | $1.90 | $2,053 | $1,594 | $1,513 |
| 30% | 860 | 36.5% | 28.39 | $3.52 | $3,029 | $1,876 | $2,599 |
| 40% | 555 | 30.6% | 34.62 | $3.53 | $1,962 | $1,957 | $1,684 |
| 50% | 350 | 30.3% | 41.02 | −$2.18 | −$762 | $2,340 | −$937 |
| 75% | 146 | 28.8% | 55.71 | −$2.63 | −$384 | $1,974 | −$457 |
| 100% | 71 | 32.4% | 70.69 | $1.87 | $133 | $1,303 | $98 |

Profit per session includes idle dates. A paired bootstrap of 10,000 draws of entire dates gives the following differences from 10 points. The intervals are unadjusted for testing multiple percentages.

| Rule | Net difference per session | 95% interval |
|---|---:|---:|
| 20% | −$37.49 | −$73.22 to −$5.09 |
| 30% | −$4.03 | −$68.15 to +$61.54 |
| 30%, earlier dip required for both rules | +$1.76 | −$59.69 to +$64.31 |

**Earlier dips matter.** Requiring a previous print below the open gave 822 trades at 30% for $3,512.56 net and $1,957.64 drawdown. The corresponding 10-point results were 1,298 trades, $3,401.54 net and $1,651.82 drawdown. The $111.02 gain cost $305.82 more drawdown. Taking only the first turn red lost $483.76 at 30% and $118.92 at 10 points.

With every second modeled high first, the 30% rule made $2,719 against $2,210 fixed. With every second low first, it made $3,035 against $3,257. The ordering can reverse even on seconds. A separate 1R target before the stop or candle close reduced the default 30% net to $668 against $2,243 fixed.

## Comparing 2016 and 2026

NQ minute replay, December 2015 warm-up, data through 4 December 2026. All rows use the same MNQ economics for comparison. The range column is the median of the rolling averages over all eligible candles. Entry columns are shares of those candles that triggered. These are modeled trade counts.

| Year | Range (pts) | 10 points / range | Fixed entries | 20% entries | 30% entries | Fixed net | 30% net |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2016 | 7.08 | 141% | 2.0% | 44.6% | 30.7% | $113 | −$3,279 |
| 2017 | 5.71 | 175% | 0.8% | 41.7% | 28.8% | −$88 | −$3,580 |
| 2018 | 13.50 | 74% | 8.8% | 43.1% | 29.8% | −$112 | −$2,610 |
| 2019 | 12.44 | 80% | 5.6% | 44.1% | 28.8% | −$336 | −$1,978 |
| 2020 | 29.46 | 34% | 26.8% | 45.2% | 29.6% | $2,413 | $2,371 |
| 2021 | 26.45 | 38% | 21.9% | 43.9% | 28.9% | $2,418 | $1,457 |
| 2022 | 42.69 | 23% | 37.5% | 44.4% | 30.3% | $9,601 | $4,263 |
| 2023 | 26.15 | 38% | 22.2% | 44.4% | 31.3% | −$2,629 | −$3,046 |
| 2024 | 32.90 | 30% | 28.4% | 43.2% | 29.7% | $2,001 | $1,769 |
| 2025 | 42.25 | 24% | 39.5% | 45.2% | 30.2% | $1,262 | −$4,868 |
| 2026 | 67.49 | 15% | 56.1% | 46.5% | 30.0% | $22,711 | $8,278 |

The 30% rule entered 13,030 times during 2016–19, averaging $0.14 gross and losing $0.88 after fees. Ten points triggered only 1,917 times and lost $0.22 per trade. Scaling increased exposure to small moves where the fee consumed the gross gain. All ten percentages lost after fees during that period.

From 2020 onward the default minute replay gave $10,224 net at 30%, $20,978 at 20% and $37,777 fixed. At 30%, forcing low first in every minute gave −$16,372, and high first gave −$276,909. Even the apparent $143,164 profit at 5% reversed to −$347,587 with high first. **Use the long sample to understand the scale of the thresholds. Minute OHLC cannot resolve the sequence reliably enough to validate profits.**

## Reproduce

Run `venv\Scripts\python.exe python\red_open_range.py` and `venv\Scripts\python.exe -m unittest discover -s python -p "test_red_open*.py"`. The [range script](../../../python/red_open_range.py) reuses the [base simulation](../../../python/red_open_short.py). All nine checks passed. Fixed trades matched the original ledgers on common bars for all three datasets, including 28,200 NQ trades. Coarsening the MNQ seconds to minutes preserved every rolling range.

The local `Reports/red_open_short_20261215/range20/` folder holds `scales.csv`, `summary.csv` and the directional ledgers. The summary distinguishes all qualified signals, prior dips and first turns for each assumed price order.
