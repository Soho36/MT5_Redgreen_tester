# Shorting an M30 candle as it turns red

Exploratory replay, 15 December 2026

**The first move below the open lost money at every minimum tested.** The promising version lets the candle trade below the open, rally at least 10 points above it, then turn red again. That sequence earned $2.62 per trade after fees. The sample is too short to establish an edge.

## How far does price rise first?

Across 2,769 eligible half hours on 63 MNQ session dates, 2,669 rose at least one tick and then traded one tick below the open. The high available at that crossing averaged **3.86 points above the open**, with a **1.50-point median**. For the 1,302 that had never been red earlier, it averaged 2.95 points with a 1-point median.

A fixed 4-point minimum and the rolling average both lost money. Bigger minimums reduced stop-outs, but the percentage of candles closing red stayed near 50%. Even among candles that finished red, 83% hit the one-tick version's stop first. With a 10-point minimum that fell to 29%.

## One-second MNQ replay

Each minimum is a separate strategy. Earlier dips are allowed in this table. One MNQ at $2 per index point, $0.51 per side, no additional slippage. Each trade exits at the frozen stop or the same M30 close. The final column adds a take-profit one initial risk below entry, with the same time limit.

| Minimum rise (points) | Trades | Stopped | Net wins | Net/trade | Total net | Reached 1R before stop | Net/trade with 1R target |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 2,669 | 90.4% | 8.5% | −$0.32 | −$843 | 57.6% | −$0.37 |
| 2 | 2,426 | 79.8% | 16.9% | +$0.20 | +$497 | 48.5% | −$0.44 |
| 4 | 2,117 | 70.7% | 22.9% | −$0.86 | −$1,816 | 45.8% | −$0.12 |
| 5 | 1,984 | 67.3% | 25.1% | −$0.79 | −$1,575 | 44.8% | +$0.003 |
| 10 | 1,369 | 50.3% | 35.1% | +$2.40 | +$3,283 | 42.2% | +$1.64 |
| 20 | 677 | 36.5% | 42.2% | +$2.24 | +$1,517 | 34.4% | +$0.13 |
| Prior 20 sessions | 1,511 | 74.7% | 20.7% | −$0.43 | −$648 | 47.7% | +$0.50 |

The rolling minimum uses the trade-weighted mean rise for one-tick signals in the preceding 20 session dates, rounded up to a tick. It averaged 3.94 points over the trades it took. It has only 43 dates after warm-up. On those dates the one-tick rule averaged −$0.85, 4 points −$0.66, 10 points +$2.63 and 20 points +$3.48. The 4-point comparison was added after measuring the full-sample mean.

## First turn red or any qualifying turn?

| Minimum | First turn only | Net/trade | Already red earlier | Net/trade |
|---|---:|---:|---:|---:|
| 0.25 | 1,302 | −$0.41 | 1,367 | −$0.22 |
| 2 | 443 | −$0.58 | 1,983 | +$0.38 |
| 4 | 227 | −$2.69 | 1,890 | −$0.64 |
| 5 | 175 | −$3.13 | 1,809 | −$0.57 |
| 10 | 71 | −$1.67 | 1,298 | +$2.62 |
| 20 | 29 | −$5.07 | 648 | +$2.57 |
| Prior 20 sessions | 200 | −$2.52 | 1,311 | −$0.11 |

At 10 points, 94.8% of signals were later turns. Across all 1,369 trades the median entry came 5 minutes 43 seconds into the bar. The high averaged 20.30 points above the open, so the actual average risk was 20.60 points. Winners averaged +$65.36 and losses −$31.60. One extra tick of round-trip friction lowers the average from +$2.40 to +$1.90. Removing the best session leaves +$2,509 total.

Resampling entire sessions 10,000 times gives a 95% interval of **−$0.77 to +$5.65** per trade for the 10-point rule. For later crossings alone the interval is −$0.60 to +$6.05. These intervals include zero and make no adjustment for comparing several filters. The useful follow-up would be an independent tick replay with the 10-point rule fixed in advance.

## Replay details and limits

- Read MNQ one-second trades aggregated to OHLC from 24 December 2025 through 23 March 2026 UTC. The project clock is Chicago plus eight hours, ending here on 24 March. Use MNQH6 then MNQM6 from the 17 March session per the project's NQ roll. Use half hours from 01:00 to 23:30 with the project's early closes and prints in both first and last minute. The first and last session dates are partial.
- Track the running high from the open. Once it reaches the required distance, sell the first crossing of open minus 0.25. Freeze the high then. A return to that high stops the short, including an exact touch. One entry per candle per rule. The final candle color never determines eligibility. Stop and entry orders fill at their levels or at a worse sub-bar open on gaps. The close is a mark at the last trade and an assumed fill. Bid/ask, latency and queue position are unavailable.
- Use the project's low-first path on rising seconds and high-first on falling seconds, with flat seconds following the opposite order of the last directional second. One-second bars still hide tick order. Assuming high first on every second gave +$1.60 per trade at 10 points. Low first gave +$2.38. These are sensitivity checks, not bounds.
- Compressing the same MNQ data to minutes turned the one-tick result from −$0.32 into +$5.04 per trade. At 10 points the minute replay gave +$3.21, ranging from −$13.24 to +$0.65 under the two fixed orders. Minute bars can miss early stop-outs and change which trades qualify.
- The project's longer NQ minute history at MNQ economics gave −$0.22 per trade at 10 points in 2016–19 and +$1.44 from 2020 through 4 December 2026. In the latter period the two fixed minute orders gave −$11.68 and −$0.22. That history cannot confirm the one-second result.

## Reproduce

Run `venv\Scripts\python.exe python\red_open_short.py` from the project root using the local Databento MNQ seconds file and the December 5 NQ minute build. Run `venv\Scripts\python.exe python\test_red_open_short.py` for six checks, including 300 simulated tick paths. The implementation is in [red_open_short.py](../../../python/red_open_short.py).

`Reports/red_open_short_20261215/` holds the directional trade ledgers, `summary.csv` for every path assumption, and `diagnostics.csv` for the one-second first-turn split and bootstrap. These files stay local.
