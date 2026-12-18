# GG with a green engulfing candle

December 18, 2026 · [Replay script](../../../python/analyze_gg_engulfing.py) · [Earlier MT5 study](RESULTS.md)

**Keep regular GG as the baseline.** From January 2020 through December 4, 2026, requiring a green candle to engulf the previous candle cut net profit by 92.3% and maximum equity drawdown by 20.0%. The filtered run earned money in 2021 and 2025 and lost money in the other five calendar years, including partial 2026.

## Signal and execution

On the last completed M30 candle require all three conditions together.

- Close > open
- High > previous high
- Low < previous low

The comparison uses the full range of the immediately preceding available candle, including wicks. Red, green and doji predecessors all qualify. A tie at either extreme fails. There is no minimum overhang or body-size condition.

Both runs use one MNQ on continuous NQ history with the current 200-point signal cap, a buy stop at the signal high after the candle closes, a protective stop at its low and the usual 1R close-confirmed exit. The session window and flatten rules are unchanged. Each run manages one position independently. A rejected green signal cancels any older pending buy stop. Commissions are $0.51 per side. Drawdown includes open profit and loss and fees at each modeled quote, starting from flat for each period.

## Results

| Period | GG rule | Trades | Net | Max equity drawdown | Net/DD | Win rate | Profit factor | Net/trade |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Jun 2010–2015 | Regular | 8,952 | −$4,881.54 | $5,610.98 | −0.87 | 41.05% | 0.914 | −$0.55 |
| Jun 2010–2015 | Engulfing | 1,605 | −$1,700.60 | $2,093.56 | −0.81 | 41.56% | 0.875 | −$1.06 |
| 2016–2019 | Regular | 6,388 | $3,827.24 | $1,753.74 | 2.18 | 43.44% | 1.050 | $0.60 |
| 2016–2019 | Engulfing | 1,314 | $2,294.22 | $991.02 | 2.32 | 46.96% | 1.118 | $1.75 |
| 2020–Dec 4, 2026 | Regular | 11,499 | $32,578.52 | $6,638.02 | 4.91 | 42.99% | 1.065 | $2.83 |
| 2020–Dec 4, 2026 | Engulfing | 2,547 | $2,524.06 | $5,307.94 | 0.48 | 44.09% | 1.019 | $0.99 |

In 2016–19 the filter improved profit per trade and net/DD, but that advantage disappeared in the recent period. Since 2020 the average initial stop distance rose from 41.89 to 53.68 points. The slightly higher win rate left only $0.99 per trade after fees.

Of the recent engulfing trades, 1,219 also occurred in regular GG and earned $7,903.62. The other 1,328 lost $5,379.56. Selecting only matching trades from the regular ledger would miss these losses.

Grouped by the previous candle, red preceded 1,703 trades (+$4,071.94), green preceded 810 (−$921.20), and doji preceded 34 (−$626.68). This is a descriptive split of the same run. Testing a new colour restriction would require another replay.

## Checks and reproduction

Run `venv/Scripts/python.exe python/analyze_gg_engulfing.py` from the project root using the December 5 minute build and the saved GG control under `Reports/small_targets_20261210/`. Summary, yearly totals and both ledgers go to `Reports/gg_engulfing_20261218/`.

The regular replay matched all 17,887 GG trades from 2016 onward in the [MT5 controls](../rtl-gg-continuation/MT5.md) by submission, entry and exit minute, fill, stop, exit price, reason and gross profit. Every filtered fill and stop was checked against the signal and its predecessor. Ten synthetic signal cases and ten existing small-target tests passed.

The [October screen](RESULTS.md) used no cap, $1.05 per trade and a shorter dataset. An uncapped cross-check recovered all 3,842 historical entry minutes and signal ranges. The first 3,841 exits and profits matched. The last trade closed at the old data boundary and ran longer on the extended history. The new rule also accepts a zero-range predecessor, producing one extra uncapped trade on March 18, 2020. Its 294.5-point signal exceeds the current cap. The capped engulfing run lost $3,964.40 from October 1 through December 4, 2026.

This is an exploratory Python replay using one-minute OHLC paths. Actual tick order and slippage may change fills. No trading defaults changed.
