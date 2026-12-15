# A five-point floor on 30% of the previous 20 M30 ranges

Follow-up to [the percentage sweep](RANGE20.md). Use the larger of 5 points and 30% of the average high minus low of the last 20 completed M30 chart candles, rounded up to a tick. The original 30% rule already rounds up, so the floor changes the required rise only when the rounded threshold would be 4.75 points or less.

**The floor mainly reduced losses in 2016–19. It changed no trades in the short MNQ second sample.** All figures use one MNQ equivalent, $1.02 round-trip fees, no additional slippage, one trade per candle, a stop at the high known on entry, and the same candle's close for survivors. Earlier dips are allowed unless otherwise indicated.

## How large was 10 points?

From January 2020 through 4 December 2026, 10 points averaged **33.18%** of the previous 20 bars' average range. This averages the individual percentages across 79,615 eligible candles. One additional candle on 16 March 2020 at 16:30 on the project clock had a zero lookback range. It stays in the simulation and is excluded only from this ratio.

- The median percentage was 28.05%.
- The average across the 26,283 candles that triggered the fixed entry was 24.81%.
- Dividing 10 by the overall mean range of 42.54 points gives 23.51%. This gives more weight to volatile periods than averaging each candle's ratio equally.

## Where the floor mattered

| Sample | Eligible bars where the floor raised the minimum | 30% trades | Hybrid trades | 30% net | Hybrid net | Fixed 10 net |
|---|---:|---:|---:|---:|---:|---:|
| NQ minutes 2016–19 | 35,378 of 44,149 (80.13%) | 13,030 | 5,724 | −$11,447.10 | −$2,335.48 | −$423.34 |
| NQ minutes 2020–4 Dec 2026 | 6,865 of 79,616 (8.62%) | 23,884 | 23,187 | $10,224.32 | $10,142.76 | $37,776.84 |
| MNQ seconds 24 Dec 2025–23 Mar 2026 UTC | 18 of 2,749 (0.65%) | 860 | 860 | $3,028.80 | $3,028.80 | $3,282.62 |

In 2016–19 the floor removed 7,306 trades that had lost $4,957.62 combined. On 532 other candles the entry or stop changed, adding $4,154.00. The total improvement was $9,111.62. In 2020–26 it removed 697 trades that had earned $1,408.06, and changes on 178 other candles recovered $1,326.50, leaving an $81.56 reduction. With one extra tick per round trip the recent hybrid lost $1,450.74.

On the one-second data the hybrid and 30% rules had identical trades. Requiring an earlier dip below open produced 822 trades and $3,512.56 net for both, against $3,401.54 fixed. In the 2020–26 minute replay this restriction left the hybrid at −$5,356.46 and 30% at −$5,309.24.

## Which period changed sign?

Net under three assumptions about the order of the high and low inside each minute. The default models the low first on rising minutes and the high first on falling minutes, with the original flat-minute convention. The two fixed orders are sensitivity tests.

| Period | Rule | Default | Always low first | Always high first |
|---|---|---:|---:|---:|
| 2016–19 | 10 points | −$423 | −$1,533 | −$12,858 |
| 2016–19 | 30% | −$11,447 | −$14,514 | −$52,444 |
| 2016–19 | 30% with floor | −$2,335 | −$3,876 | −$30,697 |
| 2020–4 Dec 2026 | 10 points | $37,777 | −$5,680 | −$351,949 |
| 2020–4 Dec 2026 | 30% | $10,224 | −$16,372 | −$276,909 |
| 2020–4 Dec 2026 | 30% with floor | $10,143 | −$16,079 | −$274,433 |

The sign reversal occurred in 2020–26. All three rules lost under all three orders in 2016–19. In the much shorter MNQ one-second sample the hybrid remained positive under all three orders, ranging from $2,718.70 to $3,034.80. Those dates overlap the minute study. The long-term profit figures depend too heavily on the assumed price sequence to establish an edge.

## Checks and files

All 28,911 hybrid NQ entries and all 860 MNQ second entries matched an independent combination of the original 5-point and 30% ledgers by candle, including stop, entry time, exit price and net. Eleven tests passed. Run the [updated script](../../../python/red_open_range.py) as described in [the original study](RANGE20.md). The hybrid appears as `30%_floor5` in the local summary and trade ledgers. In `scales.csv`, `mean_fixed_pct` is the mean of the per-candle percentages and `pct_of_mean` uses the overall mean as denominator.
