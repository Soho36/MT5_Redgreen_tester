# M15 substitution when an M30 signal exceeds 100 points

November 28, 2026. Exploratory comparison on continuous NQ minute bars, June 7, 2010 through November 13, 2026. The split reduced the worst individual loss to $201.05 for both strategies in the replay. Full-history net fell $9,929.45 for RTL and $7,555.85 for GG.

## Rule tested

RTL buys a break of a red candle's high. GG buys a break of a green candle's high. Each strategy runs separately with one position at a time. An M30 high-low range of 100 points or less uses the ordinary setup. For a larger signal, wait for the M30 close. Use the high and low of its final clock-aligned M15 candle for the buy stop and protective stop only when that half contains all 15 minute bars, has the parent signal's color and spans at most 100 points. Otherwise cancel the setup. A new signal replaces an older pending order according to baseline rules. The buy stop must still be above the quote at submission. Each parent yields at most one entry.

The usual exit checks for a completed M30 close at or above the fill plus one initial risk, then exits on the next bar's opening quote. Session cutoffs and early closes follow the ordinary strategy. Economics use one MNQ equivalent at $2 per index point and $1.05 per round trip. The minute OHLC replay uses MT5 tester-style entry and stop fills at the order level, without a separate slippage allowance.

## Results

Dollar figures are after costs. Each pair reads baseline → split. Drawdown is maximum peak-to-trough loss on the closed-trade balance, calculated separately within each period from a zero starting P&L. Periods use the order submission date.

| Strategy | Period | Trades | Net $ | Closed-trade drawdown $ |
|---|---|---:|---:|---:|
| RTL | Full history | 26,054 → 26,243 | 32,462.80 → 22,533.35 | 8,802.95 → 8,802.95 |
| RTL | 2010–15 | 9,182 → 9,182 | −7,548.10 → −7,548.10 | 8,254.05 → 8,254.05 |
| RTL | 2016–19 | 6,167 → 6,166 | 4,416.65 → 4,633.20 | 2,175.90 → 1,923.85 |
| RTL | 2020–Sep 2026 | 10,501 → 10,678 | 38,399.95 → 30,955.10 | 5,781.15 → 6,159.95 |
| RTL | Oct 2026 | 149 → 162 | −3,162.95 → −5,258.10 | 4,670.00 → 6,803.65 |
| RTL | Nov 2–13, 2026 | 55 → 55 | 357.25 → −248.75 | 2,018.65 → 854.25 |
| GG | Full history | 26,715 → 26,972 | 36,021.75 → 28,465.90 | 6,344.80 → 6,526.90 |
| GG | 2010–15 | 8,952 → 8,952 | −5,150.60 → −5,277.60 | 5,848.20 → 5,975.20 |
| GG | 2016–19 | 6,388 → 6,389 | 3,635.60 → 3,612.55 | 1,708.35 → 1,658.80 |
| GG | 2020–Sep 2026 | 11,181 → 11,432 | 39,315.45 → 30,798.90 | 5,316.10 → 5,134.95 |
| GG | Oct 2026 | 131 → 139 | −2,098.05 → −2,933.45 | 2,968.35 → 3,436.30 |
| GG | Nov 2–13, 2026 | 63 → 60 | 319.35 → 2,265.50 | 1,897.85 → 837.80 |

From 2020 through September 2026, filled RTL trades arising from parents over 100 points earned $12,923.80 on baseline and $4,475.95 on the split. For GG, the same comparison was +$7,958.70 and −$3,486.70. The two policies also filled different ordinary M30 signals because pending orders and time in position changed. Both strategies had slightly more total trades and lower win rates in that period.

During the ten available November sessions, the worst individual loss fell from $1,190.55 to $195.05 for RTL and from $993.55 to $200.05 for GG. November had 14 RTL and 21 GG M15 fills. These dates motivated the rule and provide a short descriptive comparison.

## Reproduction and checks

Run `python/compare_m30_m15_split.py` with the project interpreter. It writes the four full trade ledgers and `comparison.csv` to `Reports/m30_m15_split_100_20261128/`. The script checks the requested entry and stop of each completed trade against the prior observed parent or its final M15. It verifies that every split trade risks at most 100 points in the execution model. From 2016 through September 2026, the two controls reproduced the entry, stop, fill and exit prices as well as submission, fill and exit times to the minute for all 16,668 RTL and 17,569 GG trades in the archived native MT5 reference. The M15 variants and October–November extension use the Python minute replay. The 36 existing engine, candle and session regression tests passed.

## Other entry and stop experiments

The [M15 candle examples](candle-examples.png) show the two possible M15 entries and the M30 fallback for both RTL and GG. With a matching M15 from either half and the M30 fallback, full-history net reached $34,665.90 on RTL and $38,761.80 on GG. Since a fallback uses the full M30 stop, it can still realize the largest baseline loss. [Fallback comparisons](fallback_comparison.csv) and [baseline mixed-color trades](baseline_mixed_candles.csv).

Running every signal and close-confirmed exit on M15 yielded $3,744.25 RTL and -$17,044.75 GG after costs. Keeping the M30 entry and tightening only the stop to the higher valid M15 low when the parent spanned at least 100 points yielded $30,154.75 RTL and $33,088.00 GG. [Timeframe comparison](timeframe_comparison.csv) and [stop comparison](stop_comparison.csv).

The range breakdown groups fills by their original M30 high minus low. Range drawdown uses just the trades in that band. The final column gives the band's signed net contribution during the entire strategy's maximum closed-trade drawdown. [Range profit and drawdown table](range_profit_breakdown.csv).

## Sub-10-point signals across market periods

The minimum-range replay rejects an otherwise qualifying red or green M30 signal when its range is strictly below 10 index points. A rejected replacement cancels the previous pending order. Signals of exactly 10 points remain eligible. Entry, stop, 1R close-confirmed exit, session clock, one MNQ size and $1.05 round-trip cost follow the original M30 baseline. Each strategy was replayed continuously from June 7, 2010 through November 13, 2026. Periods classify trades by submission date. Candle counts include all observed M30 bars, including dojis and partial bars, whether eligible for trading or not.

| Period | M30 bars under 10 / all | RTL baseline net → filtered | GG baseline net → filtered |
|---|---:|---:|---:|
| June 2010 through Dec 2016 | 64,224 / 76,716 | -$8,520.25 → $374.85 | -$5,646.30 → -$160.65 |
| 2020 through Nov 13, 2026 | 5,884 / 81,200 | $35,594.25 → $34,504.95 | $37,536.75 → $38,330.70 |
| 2025 alone | 225 / 11,755 | $7,422.65 → $7,559.30 | $4,170.70 → $3,781.40 |
| 2026 through Nov 13 | 10 / 10,333 | $6,453.05 → $6,413.10 | $4,438.15 → $4,438.15 |
| Nov 2–13, 2026 | 0 / 460 | $357.25 → $357.25 | $319.35 → $319.35 |

In 2010–16 inclusive, 9,201 small RTL fills made $773.00 gross and lost $8,888.05 after commissions. The 8,730 small GG fills made $1,529.50 gross and lost $7,637.00 net. Excluding those signals brought both strategies close to break-even. Different order replacements and holding times mean the filtered path can also change fills from larger signals.

Across 2026 to November 13 the filter removed one RTL winner ($39.95 net), with the same maximum closed-trade drawdown. The GG trade ledger matched the baseline for the year. Both strategies had identical November ledgers. The threshold was suggested by examining this history. The full-history gain primarily reflects earlier market conditions.

Reproduce these results with `python/compare_sub10_filter.py` after the baseline replay. [Counts, costs, net profit and drawdown by period and year](sub10_comparison.csv).
