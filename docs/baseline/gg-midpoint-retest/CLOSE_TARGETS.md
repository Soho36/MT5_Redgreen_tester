# GG and RTL midpoint entries with M30 close exits

On continuous NQ history with one MNQ contract, keeping the original breakout target improved net profit for both midpoint entries during January 2016–September 2026. GG earned $6,840.20 and RTL earned $725.60 after $1.05 per round trip. Both earned less than their original breakout baselines. Both midpoint entries with the higher target lost money during 2016–2019 and made money during 2020–September 2026.

## Rules

GG uses a completed green M30 signal candle and RTL uses a completed red M30 signal candle. A subsequent bid strictly above its high activates a buy limit halfway between its high and low, including wicks. Half-tick midpoints round up to the next tick. A newer eligible signal of the same strategy replaces an unfilled setup. The stop stays at the signal low. The single-position limit, session windows, cutoff and early closes apply to every run.

Write H for the signal high, L for its low and E for the midpoint fill. The two thresholds are E + (E − L) and H + (H − L). With a low of 100, a high of 110 and a fill of 105, the thresholds are 110 and 120. Each run checks the first M30 close after the fill and every later close while the trade is open. At the first close at or above its threshold, the strategy sells at market on the next bar’s first available quote. Stops remain active intrabar and the session cutoff can close a position earlier.

## January 2016–September 2026

| Strategy | Entry | Target reference | Trades | Net wins | Exited on target close | Stopped | Session flatten | Net P&L | Max daily-close drawdown |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| GG | Midpoint | Midpoint | 15,195 | 34.04% | 32.52% | 65.19% | 2.29% | −$16,623.25 | $17,109.55 |
| GG | Midpoint | Signal high | 13,546 | 22.35% | 17.47% | 76.75% | 5.78% | +$6,840.20 | $4,298.05 |
| GG | High breakout | Signal high | 17,569 | 43.30% | | | | +$42,951.05 | $4,881.60 |
| RTL | Midpoint | Midpoint | 12,768 | 32.95% | 31.54% | 66.34% | 2.12% | −$5,204.40 | $9,097.90 |
| RTL | Midpoint | Signal high | 11,878 | 21.52% | 17.75% | 77.65% | 4.61% | +$725.60 | $8,022.20 |
| RTL | High breakout | Signal high | 16,668 | 42.88% | | | | +$42,816.60 | $5,781.15 |

The exit-reason percentages use all trades for that row. Net win rate counts profitable trades after costs, including profitable session exits.

| Midpoint entry | Target reference | June 2010–2015 net | 2016–2019 net | 2020–September 2026 net |
|---|---|---:|---:|---:|
| GG | Midpoint | −$8,260.40 | −$2,355.55 | −$14,267.70 |
| GG | Signal high | −$8,197.55 | −$1,734.25 | +$8,574.45 |
| RTL | Midpoint | −$8,002.45 | −$5,541.20 | +$336.80 |
| RTL | Signal high | −$7,100.45 | −$4,163.70 | +$4,889.30 |

## Identical fills

Holding for the higher target changes availability for later signals. Matching the same signal, order time, fill time, entry price and stop isolates the exit-rule difference for trades both runs took.

| Strategy, 2016–September 2026 | Identical fills | Midpoint target net | Signal-high target net | Difference |
|---|---:|---:|---:|---:|
| GG | 13,451 | −$15,350.05 | +$6,021.95 | +$21,372.00 |
| RTL | 11,865 | −$5,029.75 | +$731.25 | +$5,761.00 |

## Probability of a net loss after the pullback

Among the identical midpoint fills above, GG lost on 8,868 trades (65.9%) with the entry-based target and 10,447 (77.7%) with the signal-high target. For RTL the counts were 7,948 (67.0%) and 9,313 (78.5%). Each loss includes round-trip costs.

For trades already entered at the breakout high, the denominator changes. The first loss rate below includes every original breakout trade that strictly pierced the signal high. The remaining percentages use the subset where a later ask reached the rounded midpoint while the original trade was still open and the bid was above the stop. Price paths end at the original trade exit.

| Original breakout strategy | High pierces | Net loss after pierce | Qualifying pullbacks | Net loss after pullback | Eventually stopped | High reached first after pullback | Low reached first | Neither reached |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GG | 17,201 | 55.8% | 11,589 | 77.8% | 74.4% | 52.0% | 46.7% | 1.3% |
| RTL | 16,308 | 56.2% | 10,867 | 78.5% | 75.2% | 51.8% | 47.0% | 1.2% |

To regenerate this table from the repository root, run:

```powershell
.\venv\Scripts\python.exe python/report_breakout_pullbacks.py
```

The script prints the Markdown table. It reads the original GG and RTL NQ tester reports in `Reports/ym_baselines_20261023` and the continuous NQ one-minute OHLCV file in `F:\DATABENTO\MNQ_16_YEARS`. It verifies all three input hashes, reconstructs the modeled quotes in time order, and counts the first bid to reach either boundary after a qualifying pullback. The original exit quote is included when checking the final boundary. [Pullback table script](../../../python/report_breakout_pullbacks.py)

Revisiting the signal high brings the breakout entry back to breakeven before fees. The original target still requires a qualifying M30 close one signal-candle range above the high.

## Verification

The four native MT5 runs used the same modeled M1 OHLC prices and one-tick spread. Each arm reconciled to its native trade count and gross P&L with zero trade request failures. The minute-data audit checked signal color and levels, strict pierce before limit submission, later fill, original stop, threshold, and the first qualifying M30 close or session flatten for market exits. The two breakout references used checksum-verified native reports.

The GG midpoint-target run reproduced all entries in the earlier GG close-exit study. Requiring the candle to close after entry changed three exits during 2010–2013 where a limit filled on a new bar’s opening quote. Net profit for June 2010–2015 decreased by $2.50. Every GG midpoint-target trade from 2016 through September 2026 matched the earlier close-exit run.

[Study preparation](../../../python/prepare_midpoint_close_targets.py) · [Verification and analysis](../../../python/analyze_midpoint_close_targets.py) · [Full comparison CSV](../../../Reports/midpoint_close_targets_20261208/comparison.csv) · [Identical fills summary](../../../Reports/midpoint_close_targets_20261208/matched_entries.csv)
