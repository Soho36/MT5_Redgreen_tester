# RTL stop-and-reverse at the signal low

December 9, 2026 · Python replay of continuous NQ minute bars · One MNQ at $2 per point and $1.05 per completed leg.

The exact-close reversal added $1,502 in 2020–September 2026. Over 2016–September 2026 it reduced net profit by $1,327 and increased maximum daily-close drawdown by $439. Execution timing changed the sign of the pooled profit difference.

## Trading rules

- Use standard RTL. A red M30 signal arms a buy stop at its high. If the long hits its stop at the signal low, close the long and sell one contract at that same price and time. Only a stopped long triggers a reversal.
- The short's stop is the signal high. Its risk in points is the high minus the low. Cover on the first subsequent M30 close at or below the low minus that risk. The reversal bar counts when its closing quote follows entry. For example, with a high of 110 and low of 100, a low of 87 followed by a close of 92 keeps the short open. A later close of 88 buys it back at 88 in the exact-close run.
- One position at a time. While the short is open, skip new long setups. A short that stops out ends the sequence. Standard session flatten, early-close calendar, and fallback apply to both sides.
- The exact-close run assumes a fill at the qualifying bid candle close. The next-ask run observes the same close and buys at the next bar's first bid plus one tick (0.25 points), subject to the stop and session flatten. With an exact-close exit, RTL may arm a long at the following bar open. With a next-ask exit, RTL uses that opening decision to close the short and can arm again at a later bar. Both runs use the project's modeled one-minute OHLC quote sequence and fills at stop levels, including gaps.

## Net profit after costs

| Period | Original RTL | Reverse, exact close | Change | Reverse, next ask | Change |
|---|---:|---:|---:|---:|---:|
| June 2010–2015 | −$7,496.20 | −$11,355.25 | −$3,859.05 | −$12,056.00 | −$4,559.80 |
| 2016–2019 | $4,416.65 | $1,587.15 | −$2,829.50 | $1,760.40 | −$2,656.25 |
| 2020–Sep 2026 | $38,399.95 | $39,902.30 | +$1,502.35 | $43,173.65 | +$4,773.70 |
| 2016–Sep 2026 | $42,816.60 | $41,489.45 | −$1,327.15 | $44,934.05 | +$2,117.45 |

## What happened after a stop

In 2016–September 2026, the exact-close arm took 7,518 shorts. Of these, 2,617 reached the close target (34.8%), 4,451 hit the original long entry (59.2%), and 450 closed at the session cutoff (6.0%). A total of 2,213 sequences (29.4%) recovered the stopped long's entire loss and both round-trip costs. A short that covers at exactly 1R breaks even on price across both legs and leaves $2.10 in costs.

| 2016–Sep 2026 | Original RTL | Reverse, exact close | Reverse, next ask |
|---|---:|---:|---:|
| Long trades | 16,668 | 13,923 | 13,644 |
| Short trades | 0 | 7,518 | 7,365 |
| Net from shorts | — | $2,838.60 | $1,999.75 |
| Net change from longs vs original | — | −$4,165.75 | +$117.70 |
| Maximum daily-close drawdown | $5,781.15 | $6,220.05 | $6,233.85 |
| Maximum closed-trade drawdown | $5,781.15 | $6,417.55 | $6,383.60 |

The exact-close run missed 3,678 baseline longs worth $11,884.60 and took 933 different longs worth $7,718.85. The 12,990 longs common to both runs produced identical net P&L. This change in which setups traded outweighed the profit on the shorts.

## Reproduction

Run `python python/rtl_stop_reversal.py` from the project root using the research environment and original data paths. The script checks the hashes of the raw minutes and native reference report, verifies the cached minutes against the raw source, and writes ledgers and `comparison.csv` in `Reports/rtl_stop_reversal_20261209/`. The long-only replay matched all 25,833 native baseline trades on entry and exit minute, requested price, entry, stop, and exit price. Both reversal ledgers passed the one-to-one pairing and position overlap checks. Run `python python/test_rtl_stop_reversal.py` for the synthetic quote-order and exit tests.

The reversal results are simulated from minute OHLC. The exact-close price is an idealized fill. The next-ask comparison includes both the change in fill price and the resulting change in subsequent trading opportunities.
