# GG midpoint buy limit after a high pierce

From January 2016 through September 2026, the midpoint entry lost **$19,280.45** with a resting 1R target. Using GG’s usual M30 close exit lost **$16,623.25**. The archived GG high breakout earned **$42,951.05** on the same history and cost basis. Both midpoint variants lost money after costs in each of the three non-overlapping periods.

## Results for one MNQ contract

Net profit includes $1.05 per completed trade. Drawdown measures peak to trough in the daily closed balance. Sessions use the date of order submission.

| Period | GG breakout net | Midpoint, resting 1R net | Midpoint, M30 close ≥1R net |
|---|---:|---:|---:|
| June 2010–2015 | −$5,108.25 | −$9,069.95 | −$8,257.90 |
| 2016–2019 | +$3,635.60 | −$5,347.20 | −$2,355.55 |
| 2020–September 2026 | +$39,315.45 | −$13,933.25 | −$14,267.70 |
| **2016–September 2026** | **+$42,951.05** | **−$19,280.45** | **−$16,623.25** |

| 2016–September 2026 | Trades | Net win rate | Net profit factor | Max daily-close drawdown |
|---|---:|---:|---:|---:|
| GG high breakout, M30 close ≥1R | 17,569 | 43.30% | 1.078 | $4,881.60 |
| Midpoint, resting 1R | 17,109 | 49.16% | 0.919 | $19,537.40 |
| Midpoint, M30 close ≥1R | 15,195 | 34.04% | 0.939 | $17,109.55 |

The resting-target strategy filled 17,109 of 44,817 activated limits (38.2%) in the pooled period. Trading P&L before fees was −$1,316.00 and round-trip costs totaled $17,964.45. The M30 close variant also had negative trading P&L before fees (−$668.50).

## Execution and verification

- The signal was a completed green M30 candle while flat in the standard ungated GG entry window. The first subsequent bid strictly above its high activated a buy limit at the high-low midpoint, including wicks. Half-tick midpoints rounded up to the next tradable 0.25-point tick. An ask at or below the limit on a later modeled quote filled at the limit price.
- A new eligible green signal replaced the prior unfilled setup. Red candles and dojis left the setup active. The usual GG session cutoff, early-close calendar, and flatten fallback applied. Only one contract could be open.
- The stop was the signal low. The resting target was the fill plus the distance from fill to stop. The second version closed at the next available quote after an M30 close at or above that same threshold. Both retained the session flatten.
- The native MT5 tester used the project's continuous NQ history with MNQ economics ($2 per point), a one-tick spread, and modeled one-minute OHLC quotes. Intraminute ordering follows the tester model. Actual historical tick order and limit-order queue position are unavailable in this test.
- Across the full tester runs, the minute-data check verified 66,061 resting-target and 59,066 close-exit activations against their green candles and first high pierces. All 24,518 and 21,943 fills respectively were checked against later eligible quotes. This included 887 and 802 fills within the activation minute. Both runs had zero trade request failures and reconciled to their native deal counts and P&L. Period tables end September 30, 2026.

[Tester expert](../../../mt5/experts/GG_midpoint_retest.mq5) · [Study preparation](../../../python/prepare_gg_midpoint_retest.py) · [Verification and analysis](../../../python/analyze_gg_midpoint_retest.py) · [Local comparison CSV](../../../Reports/gg_midpoint_retest_20261208/comparison.csv)
