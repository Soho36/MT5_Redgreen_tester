# Which strategy pairs better with RTL 0.1R?

December 13, 2026 · M30 · Two MNQ contracts maximum · [Continuation study](RESULTS.md) · [Test rules](MERGE_PROTOCOL.md) · [Run the independent pair in MT5](MT5.md)

**Since 2020, GG 1R was a better partner for RTL 0.1R than a second RTL 0.1R
contract. Its lead over RTL 1R as partner comes from 2026.** Replacing RTL 1R
with GG 1R alongside RTL 0.1R increased net profit by $2,574.80 and reduced
maximum equity drawdown by $2,706.74 (27.9%). Through 2025 the two partners were
level on net per dollar of drawdown (8.65 against 8.63). Two RTL 0.1R contracts
scored 7.44 over the whole period and 6.27 through 2025. In 2016–19, the two RTL
runs together earned $774.42 more than the mixed pair but had $377.72 more
drawdown. Both lost money in that period with one additional tick of costs.

**Next to GG, RTL 0.1R had a smaller drawdown than RTL 1R in every year since 2020.**
Starting each year flat, its decline was 12% to 42% smaller, and it earned more in
4 of 7 years. Over the whole recent period it earned 4.7% less with 41.6% less
drawdown. It earned less in all four years of 2016–19. With a full tick of slippage
on each side, the 1R pair has the better ratio through 2025 ([year by year](#year-by-year)).

**No candidate beat RTL 1R + GG 1R on profit per dollar of drawdown in both periods
at both cost levels.** This includes the two order rules tested after the
cross-market check. Keep the baseline for comparison. Native MT5 runs of each single
strategy and both GG pairs since 2020, and of RTL 0.1R + GG 1R in 2016–19, match
these figures to the cent ([MT5 checks](MT5.md#verified-native-results)).

## Independent portfolios

Each strategy runs its full trade list with one contract, free to re-enter while
the other is still holding. In particular, RTL 0.1R + RTL 1R can take new red signals
after an early exit. The [partial exit with a runner](../small-targets/RTL_SPLIT_EXITS.md)
blocks those entries. Its earlier report also measures realized balance drawdown.

| Period | Independent strategies | Net profit | Max equity DD | Net / DD | Net with extra tick | DD with extra tick | Net / DD with extra tick |
|---|---|---:|---:|---:|---:|---:|---:|
| 2016–19 | RTL 1R + GG 1R | $8,428.90 | $3,991.45 | **2.11** | $2,151.40 | $5,705.18 | **0.38** |
| 2016–19 | RTL 0.1R + GG 1R | $1,936.30 | $4,708.66 | 0.41 | −$5,431.20 | $10,062.66 | −0.54 |
| 2016–19 | RTL 0.1R + RTL 1R | $2,710.72 | $5,086.38 | 0.53 | −$4,546.28 | $10,258.38 | −0.44 |
| 2020–Dec 4, 2026 | RTL 1R + GG 1R | $62,582.24 | $11,986.30 | 5.22 | $51,450.74 | $12,693.80 | 4.05 |
| 2020–Dec 4, 2026 | RTL 0.1R + GG 1R | $59,628.04 | $7,002.39 | **8.52** | $46,716.54 | $7,610.26 | **6.14** |
| 2020–Dec 4, 2026 | RTL 0.1R + RTL 1R | $57,053.24 | $9,709.13 | 5.88 | $44,509.24 | $10,106.36 | 4.40 |

Charge $0.51 per side per contract. The extra tick adds $0.50 per round trip, split
equally between entry and exit, with fills held fixed. All rows use maximum **equity**
drawdown. Start at zero, add realized and open profit from both strategies on each
modeled quote, charge each side when it trades, then find the largest drop from an
earlier combined peak. Different portfolios can have different peak and trough dates.

Two contracts of one strategy double its profit and its drawdown, so they keep its
single-contract ratio. They are the control for "a second strategy".

| Period | Two contracts of | Net profit | Max equity DD | Net / DD | Net / DD with extra tick |
|---|---|---:|---:|---:|---:|
| 2016–19 | RTL 1R | $9,203.32 | $4,685.52 | 1.96 | 0.51 |
| 2016–19 | GG 1R | $7,654.48 | $3,507.48 | 2.18 | 0.21 |
| 2016–19 | RTL 0.1R | −$3,781.88 | $8,712.96 | −0.43 | −0.83 |
| 2020–Dec 4, 2026 | RTL 1R | $60,007.44 | $15,125.04 | 3.97 | 3.12 |
| 2020–Dec 4, 2026 | GG 1R | $65,157.04 | $13,276.04 | 4.91 | 3.81 |
| 2020–Dec 4, 2026 | RTL 0.1R | $54,099.04 | $7,271.00 | 7.44 | 4.57 |

Since 2020 each pair beat two contracts of either of its strategies, except
RTL 0.1R + RTL 1R. It fell below two RTL 0.1R contracts (5.88 against 7.44).
In 2016–19 every pair landed between its two doubled strategies.

### Why the second strategy matters

Since 2020, **10,717 of 10,764 RTL 1R trades** had the same entry time, price and
initial stop as an RTL 0.1R trade. Daily net profit for RTL 0.1R had correlation
+0.72 with RTL 1R and +0.43 with GG 1R. In 2016–19 the corresponding correlations
were +0.77 and +0.48. Daily totals use the order submission date, with zero for a
strategy on days when only its partner traded.

The two RTL strategies had their worst joint decline from January 27 to March 23,
2026. Comparing both alternatives over **that exact interval** shows where GG helped.

| Strategy | Equity change over the two RTL strategies' worst decline |
|---|---:|
| RTL 0.1R, common to both | −$3,370.19 |
| RTL 1R | −$6,338.94 |
| GG 1R | −$1,610.60 |
| RTL 0.1R + RTL 1R | **−$9,709.13** |
| RTL 0.1R + GG 1R | **−$4,980.79** |

The mixed pair's own maximum decline was $7,002.39 from January 29 to March 31.
GG also earned $3,324.50 more gross than RTL 1R over the full recent period. Its
735 additional trades cost $749.70, leaving $2,574.80 more net.

### With and without 2026

All three pairs had their largest recent decline in 2026. Each part below starts flat.

| Portfolio | 2020–2025 net | Max equity DD | Net / DD | 2026 through Dec 4 net | Max equity DD | Net / DD |
|---|---:|---:|---:|---:|---:|---:|
| RTL 1R + GG 1R | $61,515.50 | $7,877.14 | 7.81 | $1,066.74 | $11,986.30 | 0.09 |
| RTL 0.1R + GG 1R | $57,095.54 | $6,599.11 | **8.65** | $2,532.50 | $7,002.39 | 0.36 |
| RTL 0.1R + RTL 1R | $49,990.88 | $5,793.07 | 8.63 | $7,062.36 | $9,709.13 | 0.73 |
| Two RTL 0.1R | $45,570.92 | $7,271.00 | 6.27 | $8,528.12 | $7,049.92 | 1.21 |
| Two RTL 1R | $54,410.84 | $8,413.76 | 6.47 | $5,596.60 | $15,125.04 | 0.37 |
| Two GG 1R | $68,620.16 | $10,881.84 | 6.31 | −$3,463.12 | $13,276.04 | −0.26 |

Through 2025, GG and RTL 1R were equally good partners for RTL 0.1R, and every pair
beat two contracts of either of its strategies. In 2026, RTL 0.1R + RTL 1R earned
$4,529.86 more than RTL 0.1R + GG 1R but fell further from January to March. One
decline decides the full-period ranking of the two partners.

### Year by year

A whole-period ratio can rest on one good or bad stretch. Restarting each year
from flat shows whether a lead repeats. Figures are rounded to the dollar. 2026
runs through December 4.

| Year | RTL 1R + GG 1R net | Max equity DD | RTL 0.1R + GG 1R net | Max equity DD | RTL 0.1R + RTL 1R net | Max equity DD | DD of RTL 0.1R + GG 1R against RTL 1R + GG 1R |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2016 | −$1,372 | $2,254 | −$1,724 | $2,298 | −$2,202 | $2,878 | +2% |
| 2017 | $800 | $730 | −$604 | $948 | $210 | $930 | +30% |
| 2018 | $1,687 | $3,991 | −$282 | $3,772 | −$1,332 | $4,254 | −5% |
| 2019 | $7,314 | $2,212 | $4,546 | $1,538 | $6,034 | $1,519 | −30% |
| 2020 | $12,147 | $4,758 | $13,320 | $3,481 | $8,588 | $5,529 | −27% |
| 2021 | $5,074 | $4,278 | $4,272 | $3,394 | $307 | $5,439 | −21% |
| 2022 | $4,059 | $7,877 | $5,581 | $6,599 | $9,626 | $4,897 | −16% |
| 2023 | $11,795 | $3,995 | $8,242 | $3,508 | $5,113 | $4,556 | −12% |
| 2024 | $15,819 | $6,275 | $12,263 | $5,370 | $14,616 | $3,698 | −14% |
| 2025 | $12,621 | $6,133 | $13,417 | $4,027 | $11,742 | $5,090 | −34% |
| 2026 | $1,067 | $11,986 | $2,533 | $7,002 | $7,062 | $9,709 | −42% |

Since 2020, RTL 0.1R in place of RTL 1R next to GG lowered the drawdown in all
7 years, by 12% to 42%, and raised profit in 4 (2020, 2022, 2025 and 2026). In
2016–19 it lowered profit in all 4 years and the drawdown in 2.

**The yearly lead shrinks when costs rise.** With a full tick of slippage on each
side, $1.00 more per round trip, the drawdown was still smaller in 5 of 7 years
since 2020. It was larger in 2021 (+5%) and 2023 (+3%). Profit was higher in 4 of
7 years. In 2016–19 the drawdown was smaller only in 2019. Over 2020–2025 as a
whole, RTL 1R + GG 1R then had the better ratio, 4.84 against 4.61. With 2026
included, RTL 0.1R + GG 1R led, 4.00 against 3.01.

As RTL 0.1R's partner, GG gave a higher yearly ratio than RTL 1R in 4 of 7 years
since 2020 and 2 of 4 before, at both cost levels.

### Why the early period changes the ranking

Keep GG 1R unchanged and switch RTL from 1R to 0.1R. In 2016–19 the switch cost
$6,492.60 net. Gross fell $4,269 and 2,180 extra trades cost another $2,223.60.
On fixed entries alone, exiting early gave up $6,281.50. Letting RTL trade again
recovered $2,012.50 gross. Since 2020, earlier re-entry more than offset the
$12,016.50 given up on fixed entries. Gross rose $677, but 3,560 extra trades cost
$3,631.20. The net reduction was $2,954.20.

**The fixed fee weighed far more in 2016–19.** The fee is $0.51 per side whatever
the price, while a signal candle grows with the index. For RTL 0.1R, a candle
covered a similar share of the price in 2016, 2019 and 2024, about 0.17%. NQ
traded at 4,600–7,600 in 2016–19, against 19,200 in 2024 and 27,900 in 2026.
Measured in units of initial risk (R), the round trip cost RTL 0.1R 0.06R to 0.14R
per trade in 2016–19 and 0.012R in 2026. Its gross gain was 0.025R to 0.075R per
trade in every year. In 2016–19, fees took 129% of RTL 0.1R's gross profit, 58% of
RTL 1R's and 63% of GG's. Since 2020 they took 35%, 27% and 26%. A fixed fee costs
most where trades are many and targets small.

| RTL 0.1R | Trades | Mean gross R | Mean fee R | Mean candle, points | Candle, % of price | Mean fill |
|---|---:|---:|---:|---:|---:|---:|
| 2016 | 2,142 | 0.0252 | 0.1200 | 7.6 | 0.170% | 4,559 |
| 2017 | 2,076 | 0.0478 | 0.1415 | 5.9 | 0.102% | 5,757 |
| 2018 | 2,048 | 0.0378 | 0.0582 | 15.2 | 0.220% | 7,001 |
| 2019 | 2,081 | 0.0695 | 0.0629 | 12.4 | 0.165% | 7,642 |
| 2020 | 2,059 | 0.0723 | 0.0272 | 31.9 | 0.327% | 10,288 |
| 2021 | 2,058 | 0.0282 | 0.0306 | 27.6 | 0.194% | 14,466 |
| 2022 | 2,097 | 0.0515 | 0.0200 | 39.7 | 0.312% | 12,771 |
| 2023 | 2,071 | 0.0368 | 0.0322 | 25.8 | 0.184% | 14,311 |
| 2024 | 2,068 | 0.0751 | 0.0259 | 32.9 | 0.172% | 19,214 |
| 2025 | 2,074 | 0.0531 | 0.0188 | 43.5 | 0.198% | 22,703 |
| 2026 | 1,897 | 0.0294 | 0.0118 | 60.0 | 0.216% | 27,899 |

**A rough what-if: scale the fee to the index level.** The 2016–19 mean fill was
0.223 of the 2026 mean. Charging 11 cents per side instead of 51 asks how the
early period would have looked with the fee at the same share of the price as in
2026. It is not a real cost level.

| 2016–19 | Net / DD at $0.51 per side | At $0.11 per side | Before any fee |
|---|---:|---:|---:|
| RTL 1R + GG 1R | 2.11 | 5.03 | 5.92 |
| RTL 0.1R + GG 1R | 0.41 | 4.29 | 5.47 |
| RTL 0.1R + RTL 1R | 0.53 | 3.67 | 4.60 |
| Two GG 1R | 2.18 | 5.81 | 6.93 |
| Two RTL 1R | 1.96 | 4.35 | 5.06 |
| Two RTL 0.1R | −0.43 | 2.74 | 3.97 |

With the scaled fee, RTL 0.1R + GG 1R would have earned $13,724 with a $3,202
drawdown, against $18,473 and $3,673 for RTL 1R + GG 1R. The price level explains
why the early-exit pairs lost money, not the whole gap. Before any fee, the early
exit gave up 20% of the pair's gross profit in 2016–19 for 14% less drawdown.
Since 2020 it gave up nothing gross (+$677) and cut the drawdown by 38%.

## Does the October result travel?

The [October study](../signal-colour/RESULTS.md#is-the-combined-curve-smoother-2026-10-13)
already identified a two-way split. GG earned more gross R when an independent
RTL trade was open at the GG fill. The [protocol](MERGE_PROTOCOL.md) specified a
positive difference in two of three other markets. The screen passed narrowly.

| Market | GG fills with RTL open / flat | Mean R open / flat | Open minus flat at fill, 95% interval | At submission, 95% interval |
|---|---:|---:|---:|---:|
| ES | 8,145 / 9,396 | −0.0317 / −0.0180 | −0.0137 [−0.0468, +0.0185] | −0.0112 [−0.0456, +0.0229] |
| YM | 8,325 / 9,246 | +0.0211 / +0.0186 | +0.0025 [−0.0365, +0.0414] | −0.0114 [−0.0501, +0.0271] |
| RTY | 6,462 / 7,624 | +0.0463 / −0.0187 | +0.0650 [+0.0164, +0.1137] | +0.0577 [+0.0139, +0.1018] |

Only RTY had a positive difference at both times. YM's small positive fill-time
difference reversed at submission. The markets share shocks and have all been used
in other research, so the two positive signs offer limited confirmation.

The screen uses 49,198 GG fills from uncapped native M30 1R baselines through
September 2026, starting in 2016 for ES and YM and 2018 for RTY. Each observation
is gross price change divided by GG's initial risk. Classify RTL as open from its
entry timestamp up to, but excluding, its exit. Both columns use the original GG
fills. The interval resamples whole calendar months jointly across the two groups
20,000 times. All six MT5 reports reconcile to tester totals. The ES GG log omitted
one $10 loss and misreported two initial ranges. We used the native orders and
deals for all six runs and checked the three discrepancies explicitly.

## Two order rules on NQ

A **gated GG** order requires an open RTL 1R position at submission. A pending
order expires when RTL exits, after checking the exit quote. Filled GG trades
manage their own exits. The **hand-off** holds two identical contracts in one
position at a time. After RTL exits on a 0.1R close, only that completed green
candle may supply the next GG buy stop. Waiting for or holding GG blocks RTL.
The [protocol](MERGE_PROTOCOL.md) specifies order priority and cancellation.

| Period | Rule | Net profit | Max equity DD | Net / DD | Net with extra tick | DD with extra tick | Net / DD with extra tick |
|---|---|---:|---:|---:|---:|---:|---:|
| 2016–19 | RTL 1R + gated GG | $8,235.34 | $2,628.19 | 3.13 | $3,206.34 | $4,780.28 | 0.67 |
| 2016–19 | Hand-off | $4,820.88 | $4,990.04 | 0.97 | −$3,607.12 | $10,635.72 | −0.34 |
| 2020–Dec 4, 2026 | RTL 1R + gated GG | $43,017.90 | $11,915.74 | 3.61 | $34,190.40 | $12,434.24 | 2.75 |
| 2020–Dec 4, 2026 | Hand-off | $59,646.32 | $11,545.12 | 5.17 | $44,879.32 | $12,373.12 | 3.63 |

**Why the gate disappointed.** Since 2020, 5,242 independent GG trades filled
while RTL was open and earned $28,119.16 net. Of those, 1,113 were submitted
while RTL was still flat and earned $11,160.24. The gate cannot submit those orders.
Skipping trades changes which later signals can be taken.

| GG trades since 2020 | Trades | Net at $1.02 per round trip |
|---|---:|---:|
| Original fills during RTL retained by the gate | 3,430 | $13,247.40 |
| Newly admitted GG trades | 3,461 | −$233.22 |
| **Actual gated GG leg** | **6,891** | **$13,014.18** |

The gate beat the baseline in 2016–19 only. Since 2020 it gave up $19,564.34 of
profit for just $70.56 less drawdown. The hand-off trailed the baseline on net/DD
in all four comparisons. Its recent net was just $18.28 above the independent
RTL 0.1R + GG 1R pair, with $4,542.73 more drawdown.

## Reproduction

Run from the project root using the [small-target inputs](../small-targets/RESULTS.md#reproduction)
and the native reports, ledgers, settings and completion records in
`Reports/ym_baselines_20261023` and `Reports/rty_baselines_20261023`.

```powershell
.\venv\Scripts\python.exe python\analyze_rtl_gg_portfolios.py
.\venv\Scripts\python.exe python\check_gg_rtl_cross.py
.\venv\Scripts\python.exe python\analyze_rtl_gg_merges.py
```

The [portfolio script](../../../python/analyze_rtl_gg_portfolios.py) matches the three
recent standalone gross equity drawdowns in MT5. It also prints the doubled strategies,
the recent period with and without 2026, each year from flat at both cost levels, the
fee in R by year and the scaled-fee what-if. The [cross-market script](../../../python/check_gg_rtl_cross.py)
uses native deal times. The [merge replay](../../../python/analyze_rtl_gg_merges.py)
recovers the original 16,931 RTL 1R, 22,671 RTL 0.1R and 17,887 GG 1R trades
across both periods, including each order, fill, stop, exit, reason and gross result.
The [native MT5 EA](MT5.md) reproduced the independent RTL 0.1R + GG 1R combination
in a single netting tester account, including the fee-adjusted drawdowns in both
periods. Manual runs added RTL 1R + GG 1R and RTL 1R alone since 2020. When the
local December 13 tester-log excerpt and saved reports are present, the portfolio
script checks every completed run against the replay. The gated GG and hand-off tests remain Python simulations. These tests
use one-minute OHLC quotes. Live fill quality and order latency remain untested.
