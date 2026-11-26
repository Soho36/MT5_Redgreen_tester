# Scaling into the original RTL breakout on a retest

From 2020 through September 2026, adding one contract at the original red high increased net profit by **$7,135.75** and maximum closed-trade drawdown by **$1,655.00**. Profit rose 18.6% and drawdown rose 28.6%. Profit per dollar of drawdown fell from 6.64 to 6.12. In 2016–19, the same measure improved from 2.03 to 2.63.

| Period | Baseline net | Net with add | Second contract net | Baseline max drawdown | Max drawdown with add | Adds filled / placed |
|---|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | −$7,496.20 | −$9,319.40 | −$1,823.20 | $8,254.05 | $10,352.80 | 1,684 / 2,438 |
| 2016–2019 | $4,416.65 | $6,420.70 | +$2,004.05 | $2,175.90 | $2,441.95 | 1,289 / 1,905 |
| 2020–Sep 2026 | $38,399.95 | $45,535.70 | +$7,135.75 | $5,781.15 | $7,436.15 | 2,395 / 3,449 |
| 2016–Sep 2026 | $42,816.60 | $51,956.40 | +$9,139.80 | $5,781.15 | $7,436.15 | 3,684 / 5,354 |
| Full period | $35,320.40 | $42,637.00 | +$7,316.60 | $8,802.95 | $11,156.25 | 5,368 / 7,792 |

In the recent period, the second contract filled on 22.8% of the 10,501 original trades and earned an average of $2.98 per fill. Combined after-cost profit factor moved from 1.090 to 1.086. The second contract lost $3,976.80 in 2020, earned $4,832.05 in 2025 and lost $736.90 in January–September 2026.

## What qualifies for a second contract

The first contract enters on the baseline buy stop. The M30 bar immediately following the fill bar must close above the red signal high and below 1R. If the position is still open, submit one buy limit at the original red high and keep it until a fill or the original exit. An opening ask at or below the limit skips placement. Both contracts share the original stop at the red low and the original 1R close-based exit. Normal session and holiday flattening apply. On a filled add the planned dollar risk doubles.

The primary rule uses the baseline definition of reaching 1R, an M30 close at or above target. A second native test also skipped the add if the confirmation candle had touched 1R intrabar and closed back below it. That stricter rule produced 1,959 recent fills, **$43,761.00** combined net and **$7,081.85** maximum drawdown. In 2016–19 it produced $6,702.40 net and $2,493.60 maximum drawdown.

## Execution and verification

The native MT5 runs used continuous NQ with M1 OHLC-generated quotes, M30 signals and one MNQ equivalent per leg. Costs are $1.05 per filled contract round trip. Drawdown is the largest peak-to-trough decline in after-cost balance at completed positions, measured separately for each period. Periods use the original order submission date.

Across both runs, all 25,833 original legs reproduced the archived baseline entry and exit times, prices, stops and profit. One October 1 trade falls outside the reported periods. Independent minute-data checks reproduced every add placement or skip and every fill minute. Both native ledgers reconciled to tester gross profit and exit counts. On 34 occasions in the primary run, MT5 processed the parent stop and the add on the same generated quote. The EA immediately closed the resulting second position. Its actual execution and costs are included, for a total second-leg loss of $1,386.70 across those cases. The historical data cannot resolve real intraminute order-book priority.

[Protocol](PROTOCOL.md) · [Entry logic](../../../mt5/experts/rtl_retest_scale_in.mqh) · [Preparation](../../../python/prepare_rtl_retest_scale_in.py) · [Verification](../../../python/analyze_rtl_retest_scale_in.py) · [Comparison CSV](../../../Reports/rtl_retest_scale_in_20261126/comparison.csv)
