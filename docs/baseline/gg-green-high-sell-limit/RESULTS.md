# Selling the green candle high when the seven-close M30 regression falls

**The short lost money before and after costs in each period.** From 2020 through September 2026 it lost $18,526 before costs and $26,447.20 after costs at one MNQ-equivalent. The slope filter reduced exposure. Recent after-cost profit factor moved from 0.911 without the filter to 0.913 with it.

## Native results

The control sells the same green candle high with identical order and exit rules and every slope allowed. Each row reports after-cost closed-trade drawdown from a zero starting balance within that period. Gross excludes the $1.05 round-turn charge. Win rate counts positive after-cost trades, including session exits.

| Period | Rule | Trades | Gross | Net | Win rate | Net profit factor | Max drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Jun 2010–2015 | All slopes | 10,672 | −$3,256 | −$14,461.60 | 48.6% | 0.781 | $14,521.20 |
| | Falling slope | 5,852 | −$3,232 | −$9,376.60 | 47.3% | 0.737 | $9,708.40 |
| 2016–2019 | All slopes | 7,581 | −$12,304 | −$20,264.05 | 46.5% | 0.785 | $20,783.40 |
| | Falling slope | 4,362 | −$4,417 | −$8,997.10 | 47.2% | 0.823 | $9,600.35 |
| 2020–Sep 2026 | All slopes | 13,272 | −$35,687 | −$49,622.60 | 47.8% | 0.911 | $53,551.80 |
| | Falling slope | 7,544 | −$18,526 | −$26,447.20 | 48.2% | 0.913 | $28,782.45 |
| Full period | All slopes | 31,525 | −$51,247 | −$84,348.25 | 47.8% | 0.883 | $87,746.40 |
| | Falling slope | 17,758 | −$26,175 | −$44,820.90 | 47.6% | 0.885 | $46,012.55 |

In the recent filtered run, 3,433 trades reached the green candle's low, 3,628 hit the stop and 483 exited at session flatten. Average after-cost result was −0.052 R per trade, measured against the signal candle's range. The average dollar loss was $3.51 per trade after costs ($3.74 without the gate).

## Execution and checks

The native MT5 M30 chart used continuous NQ history, M1 OHLC modeling and one MNQ-equivalent at $2 per point. The EA used the seven completed M30 closes through the green signal candle, in chronological order across session breaks. Any strictly negative slope qualified. While flat it placed the sell limit at the high, stop one range above the high and fixed take profit at the low. It skipped a limit already at or below the bid. Each new green candle canceled the previous pending order before the slope check. Intervening red and doji bars left the pending order working. The normal trade windows and regular/early session flatten applied. The gate was evaluated at submission.

Both native trade reports reconciled with the EA ledgers and price-based profits. An independent calculation verified the slope on 45,984 control and 70,125 filtered candidate decisions, and matched every reported fill with its green candle, entry, stop and target. The filtered run blocked 44,911 candidate submissions. From the session after MT5 startup, the independent minute replay matched all 31,516 control and 17,755 filtered fills through September in submission, entry and exit minute, prices and exit reason. Period returns include the first trading session and exclude the partial October 1 endpoint. This historical OHLC model assumes a resting limit can fill on a touch.

[Protocol](PROTOCOL.md) · [Preparation](../../../python/prepare_gg_green_high_short.py) · [Verification](../../../python/analyze_gg_green_high_short.py) · [Period totals](../../../Reports/gg_green_high_sell_limit_20261125/summary.csv)
