# Which strategy pairs better with RTL 0.1R?

December 13, 2026 · M30 · Two MNQ contracts maximum · [Continuation study](RESULTS.md) · [Test rules](MERGE_PROTOCOL.md) · [Run the independent pair in MT5](MT5.md)

**GG 1R was the better partner since 2020.** Replacing RTL 1R with GG 1R alongside
RTL 0.1R increased net profit by $2,574.80 and reduced maximum equity drawdown by
$2,706.74 (27.9%). In 2016–19, the two RTL runs together earned $774.42 more
than the mixed pair but had $377.72 more drawdown. Both lost money in that period
with one additional tick of costs.

**No candidate beat RTL 1R + GG 1R on profit per dollar of drawdown in both periods
at both cost levels.** This includes the two order rules tested after the
cross-market check. Keep the baseline for comparison.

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

### Why the early period changes the ranking

Keep GG 1R unchanged and switch RTL from 1R to 0.1R. In 2016–19 the switch cost
$6,492.60 net. Gross fell $4,269 and 2,180 extra trades cost another $2,223.60.
On fixed entries alone, exiting early gave up $6,281.50. Letting RTL trade again
recovered $2,012.50 gross. Since 2020, earlier re-entry more than offset the
$12,016.50 given up on fixed entries. Gross rose $677, but 3,560 extra trades cost
$3,631.20. The net reduction was $2,954.20.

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
recent standalone gross equity drawdowns in MT5. The [cross-market script](../../../python/check_gg_rtl_cross.py)
uses native deal times. The [merge replay](../../../python/analyze_rtl_gg_merges.py)
recovers the original 16,931 RTL 1R, 22,671 RTL 0.1R and 17,887 GG 1R trades
across both periods, including each order, fill, stop, exit, reason and gross result.
The [native MT5 EA](MT5.md) reproduced the independent RTL 0.1R + GG 1R combination
in a single netting tester account, including the fee-adjusted drawdowns in both
periods. The gated GG and hand-off tests remain Python simulations. These tests
use one-minute OHLC quotes. Live fill quality and order latency remain untested.
