# GG 1R with a red candle immediately before the green signal

**From January 2020 through December 4, 2026, the filter cut net profit by
$10,254.92 and increased maximum equity drawdown by $1,373.21.** It improved
net profit by just $20.98 in 2016–19, when drawdown fell by $210.42.
The original GG settings remain unchanged.

| Period | GG signals | Trades | Net profit | Max equity drawdown | Net / DD | Win rate | Profit factor | Net / trade |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2016–19 | All eligible greens | 6,388 | $3,827.24 | $1,753.74 | 2.18 | 43.44% | 1.050 | $0.60 |
| 2016–19 | Green after red | 5,289 | $3,848.22 | $1,543.32 | 2.49 | 43.45% | 1.061 | $0.73 |
| 2020–Dec 4, 2026 | All eligible greens | 11,499 | $32,578.52 | $6,638.02 | 4.91 | 42.99% | 1.065 | $2.83 |
| 2020–Dec 4, 2026 | Green after red | 9,645 | $22,323.60 | $8,011.23 | 2.79 | 42.69% | 1.052 | $2.31 |

The two runs shared 8,564 identical trades in the recent period. The 2,935
trades unique to the original earned $12,922.80. Skipping signals freed GG
to take 1,081 different trades that earned $2,667.88. The filter earned more
in 2022 and 2023 and less in each of the other five years. The largest
shortfall was in 2024, when net profit fell from $6,733.22 to $1,751.24.

## Rules and checks

Use the [current GG settings](../rtl-gg-continuation/MT5.md) on their own.
The two most recently completed M30 chart candles must close below and then
above their respective opens. A doji fails either test. A new green cancels
any unfilled GG order as usual. Only a qualifying green can place a replacement.
The previous candle is checked at signal time, even across a session break.

Both runs use one MNQ contract, a buy stop at the green high, a stop at its
low, the 200-point signal range cap and a 1R close-confirmed exit. Entry
windows, session flattening and early closes stay the same. Costs are $0.51
per side. Equity drawdown includes open positions marked on the modeled
one-minute OHLC path. Each period starts flat.

The Python replay matched all 17,887 original GG trades in the saved MT5
exports for the two periods by submission, entry and exit minute, prices,
stop, exit reason and profit. The filtered run used the same replay engine.
An independent aggregation of the minutes verified the candle pair, fill
and stop for every filtered trade. The filtered run has no native MT5 test.

Run [analyze_gg_after_red.py](../../../python/analyze_gg_after_red.py)
from the project root with the December 5 minute data and December 13 native
exports available locally. It writes both ledgers and a summary including
annual results and the earlier June 2010–2015 history to `Reports/gg_after_red/`.
