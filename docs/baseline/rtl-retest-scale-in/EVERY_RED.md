# One independent RTL trade per red-candle breakout

Every-red RTL earned **$50,507** after costs in 2020–September 2026, up **$12,107.05** from single-position RTL. Maximum closed-trade drawdown increased by **$2,594.65**. Profit rose 31.5% and drawdown rose 44.9%. The additional trades earned $2,972.75 in 2016–19 and lost $4,664.05 in the early period.

| Period | Single-position trades | Independent trades | Single-position net | Independent net | Single-position DD | Independent DD |
|---|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | 9,164 | 13,325 | −$7,496.20 | −$12,160.25 | $8,254.05 | $12,787.25 |
| 2016–2019 | 6,167 | 9,532 | $4,416.65 | $7,389.40 | $2,175.90 | $2,537.90 |
| 2020–Sep 2026 | 10,501 | 16,020 | $38,399.95 | $50,507.00 | $5,781.15 | $8,375.80 |
| Full period | 25,832 | 38,877 | $35,320.40 | $45,736.15 | $8,802.95 | $14,660.90 |

Of the 16,020 recent fills, 5,590 (34.9%) occurred with another contract open. At entry, 4,483 became the second contract, 971 the third, 127 the fourth and nine the fifth. Separately, 5,519 trades were additional signals compared with the baseline. Overlap counts describe exposure at the instant of entry. Additional-signal counts match entries across the two strategies. All original baseline trades were present. Extra trades added $6,123.40 in 2022 and $4,642.65 in 2024, while 2025 and January–September 2026 contributed −$483.80 and −$593.95 respectively.

## Isolating the earlier filters

Holding the previous limit of one filled add per original trade and its shared target fixed, removing the low-above-entry and remaining-reward checks increased recent adds from **259 to 3,032** out of 10,501 parents (2.47% to 28.87%). Incremental net rose from $741.05 to $7,753.90. Combined net and closed-position drawdown were $46,153.85 and $7,930.80. The independent-trade run additionally lets further breakouts enter and lets each trade exit on its own schedule.

## Test rules

On a single netting account, every eligible completed red M30 candle may submit a one-contract buy stop at its high, including while earlier trades are open. Use baseline replacement of an unfilled buy stop on a new red signal and the normal time window, opening-price check and early-close schedule. Every filled trade gets its own sell stop at its red candle's low. Its own 1R target is its entry plus the signal range. A completed M30 close at or above that price exits just that contract on the next opening bid. Closing the first trade does not close the others. Session flatten closes all remaining contracts. Use one MNQ equivalent per fill, $2 per point and $1.05 per completed contract.

Compare with single-position RTL on the same continuous NQ history, using time-ordered after-cost realized exits for drawdown. Record peak simultaneous contracts and the contribution of the extra signals. A separate two-contract comparison isolates the effect of removing the prior entry geometry while keeping the earlier shared-target rule.

## Verification

The single-account MT5 run compiled cleanly, recorded zero order errors, placed 87,557 buy stops and closed all 38,877 one-contract fills. A separate M1 OHLC replay matched every signal, entry and exit price, entry and exit minute, and exit reason. All 25,832 baseline fills matched the original native entries and exits to the second and price. The two-contract control also matched the minute replay for all 7,121 adds. These tests use generated intraminute quotes.

Net and drawdown in the table pair each contract with its own entry and charge $1.05 at exit. Drawdown groups exits on the same timestamp. MT5 books netting-account exits at the averaged entry and rounds to cents per deal. Account-level gross was $86,557.53 against $86,557.00 from the individual contracts over the full period. Using the booked per-deal P&L gives recent realized drawdown of $8,375.79. The comparison measures trading exposure and realized P&L, without prop-account routing, payouts, or a trailing liquidation floor.

[Native independent-leg EA](../../../mt5/experts/RTL_every_red.mq5) · [Native runner](../../../python/run_rtl_every_red.py) · [Minute replay and reconciliation](../../../python/analyze_rtl_every_red.py) · [Period summary](../../../Reports/rtl_every_red_independent_20261126/comparison.csv) · [Two-contract control](../../../Reports/rtl_every_red_add_20261126/comparison.csv)
