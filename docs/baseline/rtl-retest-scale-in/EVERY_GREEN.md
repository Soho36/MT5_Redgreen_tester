# One independent GG trade per green-candle breakout

Every-green GG earned **$72,249.05** after costs in 2020–September 2026, up **$32,933.60** from single-position GG. Maximum closed-trade drawdown rose from $5,316.10 to **$16,150.80**. Profit rose 84% and drawdown roughly tripled. Net profit per dollar of drawdown fell from 7.40 to 4.47. In 2016–19 it went from 2.13 to 2.99. The additional trades lost $10,538.65 in the early period.

| Period | Single-position trades | Independent trades | Single-position net | Independent net | Single-position DD | Independent DD |
|---|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | 8,935 | 20,598 | −$5,108.25 | −$15,646.90 | $5,835.65 | $17,197.15 |
| 2016–2019 | 6,388 | 16,375 | $3,635.60 | $9,744.25 | $1,708.35 | $3,263.35 |
| 2020–Sep 2026 | 11,181 | 29,499 | $39,315.45 | $72,249.05 | $5,316.10 | $16,150.80 |
| Full period | 26,504 | 66,472 | $37,842.80 | $66,346.40 | $6,332.25 | $18,245.50 |

GG overlaps far more than RTL. Of the 29,499 recent fills, 20,303 (68.8%) entered with another contract open; for every-red it was 34.9%. At entry, 9,659 became the second contract, 6,528 the third, 2,996 the fourth, 902 the fifth and 218 the sixth to eighth. Exposure peaked at eight contracts, against five for every-red. The 18,318 additional signals earned $1.80 each after costs, against $3.52 for the single-position trades. They were positive in every recent year except 2022 (−$1,734.50). The additional RTL trades did best in 2022 (+$6,123.40).

Overlapping green breakouts come in runs inside one rally, so they tend to stop out together. That is why the drawdown grows faster than the profit. On RTL the same change cost much less: drawdown rose 45% for a 31% profit gain ([every red](EVERY_RED.md)).

## Every red and every green in one account

Holding both streams in one account (2020–September 2026) gives the sum of the two: 45,519 contracts and **$122,756.05** net. Closed-trade drawdown is **$19,941.85**, or $20,796.30 including open losses. Up to ten contracts were open at once. Net per dollar of drawdown is 6.16, against 6.03 for every-red and 4.47 for every-green alone. In 2016–19 the pair made $17,133.65 with $4,942.75 drawdown. Each contract was replayed on the tester's four-quote minute path to measure open losses across stacked contracts.

This is not quite every candle. An order fills only if price trades through the high before the next same-colour candle replaces it or the session flattens. Over the full history 44.4% of the 87,557 red buy stops filled, against 74.6% of the 89,134 green ones (60% of the 176,691 together). Red candles come in falling runs: 39.8% of red orders were replaced by the very next candle and 13.5% by a later red candle after a pause, while 2.4% expired at the flatten. A green order sits in the direction of the move, and 90% of green fills came in the candle right after the signal (72% for red). Gaps cause no misses, because the tester fills a buy stop at its level even when price gaps through it. No order is placed when the next candle already opens at or above the high; that skipped 379 red and 5,366 green signals, mostly green candles that closed at their high. Doji candles place none. Signals come from all 46 half-hour candles of the session, 01:00 to 23:30 chart time; the last candle's order is placed at the next session's open.

Splitting the same contracts over several one-contract accounts, each with its own trailing drawdown, was compared with holding them in one account. That comparison is kept with the account-management study, not in this repository.

## Test rules

The [every-red](EVERY_RED.md) rules with the colours swapped. On a single netting account, every completed green M30 candle (close above open) submits a one-contract buy stop at its high, including while earlier trades are open. A new green candle replaces an unfilled buy stop. Red and doji candles leave it working. The usual time window, opening-price check and early-close schedule apply. Each fill gets its own sell stop at its green candle's low and its own 1R target at entry plus the candle range. A completed M30 close at or above that target exits only that contract at the next opening bid. Session flatten closes everything. One MNQ equivalent per fill, $2 per point, $1.05 per completed contract.

The control is the archived unfiltered one-position NQ M30 GG run (all windows, no run cap), which matched the published GG baseline.

## Verification

The native run compiled cleanly, recorded zero order errors, placed 89,134 buy stops and closed all 66,472 one-contract fills. The every-red minute replay, given the green signal, matched every signal, entry and exit price, entry and exit minute, and exit reason. All 26,504 single-position GG fills appear in the independent run with the same entry and exit time, price and stop. Netting-account deals reconciled to the per-contract ledger whenever the account was flat. MT5 books partial exits at the averaged entry, so its recent realized drawdown is $15,430.60; the table pairs each contract with its own entry. The tester uses generated intraminute quotes.

[Native EA](../../../mt5/experts/GG_every_green.mq5) · [Native runner](../../../python/run_gg_every_green.py) · [Minute replay and reconciliation](../../../python/analyze_gg_every_green.py) · [Period summary](../../../Reports/gg_every_green_independent_20261126/comparison.csv)
