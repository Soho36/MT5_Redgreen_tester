# Third RTL leg after two stops on the same red candle

The third long added $13,000.25 over June 2010–September 2026. All of that gain came after 2019. It added $17,745.60 from January 2020 and lost $4,745.35 across the two earlier periods.

## Rules

Each leg has a separate account. Original RTL buys the breakout of a red M30 candle's high. If the long stops at the low, the second account sells there. If that short stops at the high, the third account buys there immediately. Its stop is the same candle's low, and its profit threshold is one candle range above the high. The first subsequent M30 close at or above the threshold triggers a sale at the next bar's first bid. The entry candle can qualify when its closing quote follows entry.

All three legs use 1R close confirmation. The second account uses the [verified native short fills](INDEPENDENT.md#native-mt5-short-only-ea). Leg three uses a Python minute-OHLC replay of the tester quote sequence. The stop order fills at its level, the normal session cutoff and early closes apply, and a stop on the opening quote takes precedence over a market exit. Each eligible sequence gets one third-leg trade. Multiple sequences can overlap, with one MNQ per trade and $1.05 per round trip.

## Results by account

![Equity and daily-close drawdown for each of the three RTL accounts since 2016](equity_third_leg.png)

| Period | Original long net | Reversal short net | Third long net | Third trades | Third win rate | Third profit factor | Third max daily-close DD |
|---|---:|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | −$7,496.20 | −$8,724.45 | −$4,135.55 | 3,291 | 34.67% | 0.77 | $4,241.90 |
| 2016–2019 | $4,416.65 | −$4,146.35 | −$609.80 | 2,006 | 38.48% | 0.97 | $1,258.25 |
| 2020–Sep 2026 | $38,399.95 | $12,422.30 | $17,745.60 | 3,318 | 40.30% | 1.15 | $4,512.55 |
| 2016–Sep 2026 | $42,816.60 | $8,275.95 | $17,135.80 | 5,324 | 39.61% | 1.12 | $4,512.55 |
| Full history | $35,320.40 | −$448.50 | $13,000.25 | 8,615 | 37.72% | 1.08 | $6,065.20 |

Across the full history, 2,943 third longs exited on a qualifying close, 5,135 stopped, and 537 flattened. There were up to four third longs open at once. Of the 8,615 sequences that reached leg three, 502 (5.83%) earned back both earlier losses and all three round-trip costs. A third long that gains exactly 1R offsets one of the two prior 1R losses before costs.

For January 2016–September 2026, the sum of daily realized net P&L across three accounts was $68,228.35, compared with $51,092.55 across the first two. Maximum daily-close drawdown rose from $5,844.55 to $7,776.30. The third long gained during four of Original's five largest peak-to-trough declines in that window, including $2,807.35 during the January 29–March 27, 2026 decline. Full-history combined maximum drawdown rose from $20,638.40 to $25,644.55. Each window measures drawdown from its own starting balance.

## Reproduction

Run `python python/rtl_third_leg.py` with the existing independent long and native short ledgers and the reference minute data. The script checks the high, low and colour of the source M30 candle, matches each short entry to a stopped original, and checks for a quote at each native short-stop timestamp that reached the third entry price. Run `python python/test_rtl_third_leg.py` for quote-order and cutoff cases.

Outputs in `Reports/rtl_third_leg_20261209/` include `third_leg_trades.csv` with linked parent trades and three-leg sequence P&L, `summary.csv`, `daily_pnl.csv`, and `equity.png`.
