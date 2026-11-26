# RTL buy limit after a confirmed breakout

From 2020 through September 2026, waiting for confirmation and a retest earned **$11,063** after costs versus **$38,400** for the baseline buy stop. Maximum closed-trade drawdown fell from **$5,781 to $2,716**. The retest retained 29% of the profit with 47% of the drawdown. Recent net profit per dollar of drawdown fell from 6.64 to 4.07.

| Period | Baseline trades | Retest trades | Baseline net | Retest net | Baseline max drawdown | Retest max drawdown |
|---|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | 9,164 | 2,269 | −$7,496.20 | −$3,225.45 | $8,254.05 | $3,458.95 |
| 2016–2019 | 6,167 | 1,638 | $4,416.65 | $1,116.60 | $2,175.90 | $762.95 |
| 2020–Sep 2026 | 10,501 | 2,957 | $38,399.95 | $11,063.15 | $5,781.15 | $2,715.90 |
| 2016–Sep 2026 | 16,668 | 4,595 | $42,816.60 | $12,179.75 | $5,781.15 | $2,757.70 |
| Full period | 25,832 | 6,864 | $35,320.40 | $8,954.30 | $8,802.95 | $4,854.10 |

In the recent period, 2,957 of 6,441 submitted buy limits filled (45.9%). The retest earned $3.74 per trade against $3.66 for baseline RTL. Net profit factor was 1.101 versus 1.090, and win rate was 40.3% versus 42.7%. Waiting for the retest produced far fewer entries and a small increase in average trade profit. Requiring the ask to trade one extra tick through the limit reduced recent retest net to $9,256 and increased its drawdown to $3,373.

## Entry and exits

The first M30 candle to trade above the signal red high establishes the breakout. The very next M30 candle must close strictly above that high. Only then does the strategy place a buy limit at the original red high. The stop is the original red low. After a fill, an M30 close at or above 1R triggers an exit at the next opening bid. Baseline trading hours, session flattening and early closes apply.

A fresh red signal normally replaces an unfilled limit. During a breakout or successful confirmation the original level takes priority. If the first ask after confirmation is already at or below the high, the setup is skipped. This happened 60 times across the native run. [Full rules](PROTOCOL.md)

## Verification

Native MT5 Strategy Tester, M30 signals, M1 OHLC prices on continuous NQ, one MNQ-equivalent contract at $2 per point, and $1.05 per completed trade. The baseline comes from the archived native RTL control on the same data. Periods use order submission dates. Each drawdown starts with a fresh balance and measures the largest peak-to-trough decline after costs at trade exits.

The independent minute replay matched all 6,864 native trades on submission, entry and exit minute, requested and filled price, original stop, exit price, and stop-exit classification. It also reproduced the native totals of 15,254 placed limits and 60 skipped openings. One unfilled limit from October 1 is outside the table. Five focused tests cover timing, equality, missing confirmation bars, marketable openings, and session cutoff. MT5 generated intraminute quotes from M1 OHLC. The one-extra-tick result is a separate replay of the full strategy.

[Research EA](../../../mt5/experts/RTL_confirmed_retest.mq5) · [Verification script](../../../python/analyze_rtl_confirmed_retest.py) · [Comparison CSV](../../../Reports/rtl_confirmed_retest_20261126_final/comparison.csv)
