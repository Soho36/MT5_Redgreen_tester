# Third RTL leg after two stops on the same red candle

The third long added $13,000.25 over June 2010–September 2026. All of that gain came after 2019. It added $17,745.60 from January 2020 and lost $4,745.35 across the two earlier periods.

**Review (December 9, 2026).** Per unit of risk the third long is the original RTL trade again: +0.065R per trade before costs in January 2016–September 2026, against +0.075R for the original long. Its year-to-year differences are no larger than chance produces around one constant edge, and $12,482.65 of its $17,745.60 since 2020 came in the 12 months to September 2026. Measured as maximum drawdown in months of average profit, it adds no smoothing: two and three accounts both stand at 14.7 months since 2016, against 17.4 for the original alone. The reversal short provides that improvement, mostly in three declines during 2025–26, and brings long losing stretches of its own. See [Combined equity](#combined-equity) and [Quality per unit of risk](#quality-per-unit-of-risk).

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

For January 2016–September 2026, the sum of daily realized net P&L across three accounts was $68,228.35, compared with $51,092.55 across the first two. Maximum daily-close drawdown rose from $5,844.55 to $7,776.30. The third long gained during four of Original's five largest peak-to-trough declines in that window, including $2,807.35 during the January 29–March 27, 2026 decline. Two 2026 declines supplied $6,938.15, more than its $6,438.45 total across the five. Full-history combined maximum drawdown rose from $20,638.40 to $25,644.55. Each window measures drawdown from its own starting balance.

## Combined equity

![Cumulative net P&L and daily-close drawdown for one, two and three RTL accounts since 2016](equity_combined_2016_onward.png)

Each curve adds one account to the one before: the original long, then the reversal short, then the third long. Every account trades one MNQ. The shaded intervals are the original long's five largest declines. *DD in months of profit* divides the maximum daily-close drawdown by the window's average monthly net, so it does not grow with the number of accounts.

| Window | Accounts | Net | Max daily-close DD | DD in months of profit | Losing months | Longest below a high | Worst month |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2016–Sep 2026 | 1 | $42,817 | $5,781 | 17.4 | 31.8% | 906 days | −$3,575 |
| | 2 | $51,093 | $5,845 | 14.7 | 48.1% | 1,431 days | −$4,565 |
| | 3 | $68,228 | $7,776 | 14.7 | 48.1% | 1,577 days | −$2,919 |
| 2020–Sep 2026 | 1 | $38,400 | $5,781 | 12.2 | 32.1% | 283 days | −$3,575 |
| | 2 | $50,822 | $5,845 | 9.3 | 42.0% | 477 days | −$4,565 |
| | 3 | $68,568 | $7,776 | 9.2 | 43.2% | 475 days | −$2,919 |
| June 2010–Sep 2026 | 1 | $35,320 | $8,803 | 48.8 | 51.0% | 3,737 days | −$3,575 |
| | 2 | $34,872 | $20,638 | 115.8 | 63.3% | 5,186 days | −$4,565 |
| | 3 | $47,872 | $25,645 | 104.8 | 63.3% | 5,260 days | −$2,919 |

Since 2016 the added accounts lower drawdown relative to profit from 17.4 to 14.7 months, and all of that comes from the reversal short. They also lose more often: 48% of months were negative with two or three accounts, against 32% for the original alone, and the longest spell below a previous high grew from 906 to 1,577 days. The third account leaves the drawdown measure unchanged but softens the worst month. In February 2026, the original's worst month at −$3,574.60, the third long gained $2,209.80.

Since 2016 the daily P&L correlation with the original is −0.17 for the short and +0.15 for the third long. By calendar month both are positive, +0.12 and +0.07. The short's offset is mostly same-day: shorts open when longs stop.

### During the original's deepest declines

Change from each peak close to the trough close, rounded to dollars. The June 2026 decline had not recovered by September 30.

| Original peak | Trough | Original | Reversal short | Third long | Three accounts |
|---|---|---:|---:|---:|---:|
| 2026-01-29 | 2026-03-27 | −$5,781 | +$1,089 | +$2,807 | −$1,885 |
| 2025-02-24 | 2025-04-04 | −$4,455 | +$6,163 | +$459 | +$2,166 |
| 2020-02-10 | 2020-03-17 | −$3,934 | −$370 | +$151 | −$4,153 |
| 2026-06-15 | 2026-09-10 | −$3,610 | +$4,190 | +$4,131 | +$4,710 |
| 2022-04-21 | 2022-06-16 | −$3,447 | +$1,792 | −$1,110 | −$2,764 |
| 2021-01-08 | 2021-03-04 | −$3,031 | +$2,693 | −$904 | −$1,241 |
| 2025-05-26 | 2025-08-01 | −$2,733 | −$1,764 | +$699 | −$3,798 |
| 2021-11-22 | 2022-01-07 | −$2,534 | −$42 | −$166 | −$2,742 |
| 2024-07-12 | 2024-07-25 | −$2,409 | −$1,131 | +$10 | −$3,530 |
| 2018-11-07 | 2018-12-24 | −$2,143 | −$680 | −$548 | −$3,371 |

Across these ten declines the original lost $34,077.95. The short gained $11,939.70 and the third long $5,529.70, and three accounts fell less than the original alone in five of the ten. Three declines supplied the gains: February–April 2025, January–March 2026 and June–September 2026 added $11,441.40 from the short and $7,397.05 from the third long. In the other seven the two added accounts lost $1,369.05 together, with the short up $498.30 and the third long down $1,867.35. The 2020 crash was not offset.

### Declines the added accounts bring

The three-account book's five deepest declines since 2016:

| Peak | Trough | Original | Reversal short | Third long | Three accounts |
|---|---|---:|---:|---:|---:|
| 2023-03-09 | 2023-11-27 | +$295 | −$5,839 | −$2,232 | −$7,776 |
| 2016-01-12 | 2018-05-31 | −$366 | −$4,064 | −$1,055 | −$5,485 |
| 2026-08-07 | 2026-09-04 | −$1,849 | −$2,282 | −$731 | −$4,862 |
| 2020-09-14 | 2021-03-02 | −$1,449 | −$2,071 | −$1,300 | −$4,820 |
| 2026-02-11 | 2026-02-19 | −$2,436 | −$1,967 | −$281 | −$4,683 |

The deepest, March 9–November 27, 2023, came while the original gained $294.90: the short lost $5,839.45 and the third long $2,231.75.

### Full history

![Cumulative net P&L and daily-close drawdown for one, two and three RTL accounts since June 2010](equity_combined_full.png)

Before 2016 the added accounts deepened the original's decline instead of filling it. From the June 16, 2010 peak to the November 4, 2016 trough the original fell $8,802.95, the short $10,576.25 and the third long $4,422.35, so three accounts fell $23,801.55.

### Slippage

Every leg enters with a stop order, and most exits are stops. Charging one tick (0.25 points, $0.50 per MNQ) on each stop-order fill cuts 2016–September 2026 net from $42,816.60 to $29,987.10 for the original and from $68,228.35 to $44,040.85 for three accounts. The three-account maximum drawdown rises from $7,776.30 to $13,994.65, against $5,994.65 for the original: 41.0 against 25.8 months of profit. The short is the most sensitive leg; its net falls from $8,275.95 to $1,118.45. Since January 2020 three accounts keep a slightly better ratio with slippage, 14.7 against 16.0 months.

## Quality per unit of risk

R is the price move from entry to exit divided by the signal candle's range, before the $1.05 fee. Intervals are 95% and count each exit day once, because trades on the same day move together.

| Period | Original long | Reversal short | Third long | Fee ÷ third-long median risk |
|---|---:|---:|---:|---:|
| June 2010–2015 | +0.006R | −0.130R | −0.057R | 17.5% |
| 2016–2019 | +0.081R | −0.010R | +0.052R | 8.4% |
| 2020–Sep 2026 | +0.072R | +0.043R | +0.073R | 2.1% |
| 2016–Sep 2026 | +0.075R (+0.055 to +0.095) | +0.023R (−0.009 to +0.055) | +0.065R (+0.023 to +0.106) | 3.3% |

Since 2016 the third long earns about what the original earns per unit of risk: it is another buy stop at the same red high. In June 2010–2015 it lost before costs (interval −0.107 to −0.008). The fee took 8–18% of a typical third-long risk before 2020 and about 2% after, so its small 2016–19 gross gain did not survive costs.

| Year | Third trades | Third net | Third R | Original net |
|---|---:|---:|---:|---:|
| 2016 | 563 | −$313.65 | −0.002 | −$972.15 |
| 2017 | 489 | −$256.95 | +0.082 | $761.20 |
| 2018 | 473 | $67.85 | +0.045 | $273.50 |
| 2019 | 481 | −$107.05 | +0.089 | $4,354.10 |
| 2020 | 495 | $3,516.25 | +0.105 | $3,401.85 |
| 2021 | 470 | $980.00 | +0.057 | $311.05 |
| 2022 | 491 | −$1,596.55 | +0.005 | $3,682.65 |
| 2023 | 561 | −$1,454.05 | −0.028 | $4,661.05 |
| 2024 | 471 | $1,643.45 | +0.077 | $9,661.95 |
| 2025 | 472 | $4,172.90 | +0.114 | $7,422.65 |
| Jan–Sep 2026 | 358 | $10,483.60 | +0.238 | $9,258.75 |

A heterogeneity test finds these yearly R values consistent with one constant edge of about +0.07R (p = 0.45). Even 2026 is within the usual spread for about 500 trades a year. At the 2016–September 2026 average of +0.065R, the same trades with their actual risk would have made $10,260.69 in 2020–September 2026 and $2,586.95 in the 12 months to September 2026, not $17,745.60 and $12,482.65. The independent [every-red](../rtl-retest-scale-in/EVERY_RED.md) trades, the same buy stop on other red candles, earned their extra profit mostly in 2022 and 2024 and lost in 2025 and 2026.

With one tick on each stop-order fill the third long's 2016–September 2026 net falls from $17,135.80 to $12,935.30. Stacking is rare: 386 of the 5,324 third longs since 2016 (7.3%) entered while another was open, and they earned $1,298.70.

## MT5 Strategy Tester

Select `CodexResearch\RTL_third_leg`, M30, a netting account and **1 minute OHLC** for the reference run. Under **Inputs**, `RiskReward` sets the third long's close target in units of its entry-to-stop distance. The default is 1.0. With a signal high of 110, low of 100 and `RiskReward=1.5`, the EA sells at the first bid of the bar after an eligible M30 close at or above 125. Both virtual legs use 1R. Visual mode lists waiting buy stops and open third-leg targets.

The native MT5 runs at 1R and 1.5R both opened 8,615 longs from June 2010 through September 2026. Every entry matched the reference signal, timestamp and price. All exit prices, exit minutes and reasons matched the corresponding replay. Net after $1.05 per round trip was $13,000.25 at 1R and $11,164.25 at 1.5R. [EA source](../../../mt5/experts/RTL_third_leg.mq5) · [Native runner](../../../python/run_rtl_third_leg.py) · [Deal verifier](../../../python/verify_rtl_third_leg.py)

## Reproduction

Run `python python/rtl_third_leg.py` with the existing independent long and native short ledgers and the reference minute data. The script checks the high, low and colour of the source M30 candle, matches each short entry to a stopped original, and checks for a quote at each native short-stop timestamp that reached the third entry price. Run `python python/test_rtl_third_leg.py` for quote-order and cutoff cases.

Outputs in `Reports/rtl_third_leg_20261209/` include `third_leg_trades.csv` with linked parent trades and three-leg sequence P&L, `summary.csv`, `daily_pnl.csv`, and `equity.png`.

For the review, run `python python/rtl_third_leg_review.py` afterwards. It reads the saved ledgers, writes `review_r_per_trade.csv`, `review_by_year.csv`, `review_slippage.csv`, `review_smoothing.csv` and the decline tables to the same folder, and draws both combined equity charts in this folder.
