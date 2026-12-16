# RTL entry at the first green high after a red candle

**Lowering the entry reduced 0.1R net profit in 10 of 11 years.** With a
1R exit it added $135.12 over the full 2016–December 4, 2026 history, with
$447.86 more maximum equity drawdown and 2,694 more trades.

## The order change

Start with ordinary RTL. If the red candle's buy stop remains unfilled
after the very next M30 candle closes green, check the opening quote.
When the green high is lower than the red high and still above that quote,
replace the buy stop with one at the green high and move the protective
stop to the green low. Use the resulting risk for the usual M30 close exit.
A 01:30 signal candle can first place this order at 02:00.

Resting orders execute before the decision. A gap to the green high leaves
an unfilled red order working. A doji breaks the pattern. No second green
adjustment, extra contract or independent GG leg. The normal red signals,
200-point cap, trading hours, early closes and flattening still apply.
The times in the example illustrate the setup. All eligible hours were tested.

## Results for one MNQ after $0.51 per side

| Period | Exit | Entry | Trades | Net | Max equity DD | Net / DD |
|---|---|---|---:|---:|---:|---:|
| 2016–19 | 0.1R | Original | 8,347 | −$1,890.94 | $4,356.48 | −0.43 |
| 2016–19 | 0.1R | First green allowed | 9,602 | −$4,386.04 | $5,705.60 | −0.77 |
| 2016–19 | 1R | Original | 6,167 | $4,601.66 | $2,342.76 | 1.96 |
| 2016–19 | 1R | First green allowed | 7,190 | $3,528.70 | $2,141.40 | 1.65 |
| 2020–Dec 4, 2026 | 0.1R | Original | 14,324 | $27,049.52 | $3,635.50 | 7.44 |
| 2020–Dec 4, 2026 | 0.1R | First green allowed | 16,459 | $20,644.32 | $4,905.62 | 4.21 |
| 2020–Dec 4, 2026 | 1R | Original | 10,764 | $30,003.72 | $7,562.52 | 3.97 |
| 2020–Dec 4, 2026 | 1R | First green allowed | 12,435 | $31,211.80 | $8,010.38 | 3.90 |

## What the lower entry caught

At 0.1R since 2020, 2,648 of the 6,204 green entries exited while the
original red high remained untouched. Of those, 1,121 were profitable.
This describes the price path after entry and cannot be used to select trades
in advance. On September 18, 2026, the 01:30 green set a 29,689 entry and
29,674 stop. The order filled in the 02:00 minute and exited at 29,697.25
at 03:00 for $15.48 net. The red high was 29,728.50.

Matching the two 0.1R runs by order submission time gives 9,880 identical
trades. The 4,444 original trades that disappeared earned $8,408.12.
The green entries earned $676.42 and 375 other new red entries earned
$1,326.50. The difference is −$6,405.20.

## Reproduction

Run [the study](../../../python/analyze_rtl_first_green.py) with the December 5
minute data, small-target ledgers and December 13 tester exports. The Python
replay checks both original trade lists and verifies the 22,671 original 0.1R
trades against MT5. It rebuilds the M30 signals and checks entry and stop levels.
Drawdown includes open equity on the one-minute OHLC quote path. The variants
are simulations. The history ends before December 16.

[Order tests](../../../python/test_rtl_first_green.py) cover gaps, a doji,
missing orders, a second green and both exit thresholds.
The four ledgers and yearly summary are in `Reports/rtl_first_green/`.
