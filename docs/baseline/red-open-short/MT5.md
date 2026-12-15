# Red open short in MT5 and the M1 ambiguity audit

16 December 2026 · [EA source](../../../mt5/experts/Red_open_short.mq5) · [Audit preset](Red_open_short_audit.set) · [Python audit](../../../python/red_open_ambiguity.py)

## Run a points test

1. Open Strategy Tester with Ctrl+R. Choose Single, **CodexResearch → Red_open_short**, symbol **MNQcontDTBNT20261205**, M30, **1 minute OHLC**, no delay. The EA is tester-only. Refresh Expert Advisors if needed.
2. For the recent comparison use 2020.01.01 through **To 2026.12.05** (exclusive). The earlier run uses 2016.01.01 to 2020.01.01. Use the project's Chicago + 8 clock. Entry bars start at 01:00 and end by 23:30, respecting the shared early closes.
3. In Inputs load **Red_open_short_audit.set** or set **NativeOrders=false**. Change **MinRisePoints** in whole index points or fractions, e.g. 5, 7.5, 10 or 15. The minimum rounds up to the nearest entry tick. Keep EntryTick at 0.25, Lots at 1 and FeePerSide at 0.51. Leave AuditFile blank or give each single run a different TSV name under Common/Files.
4. Read **M1 audit** and **M1 filtered** in Journal. **OnTester result** is filtered net after fees. For optimization choose the custom max criterion. With NativeOrders off there are no broker deals and the standard balance stays flat. The filtered values still appear.
5. For a short check run from 2026.11.30 to 2026.12.05. At 10 points expect 29 retained trades and −$60.58. At 5 points expect 10 and −$134.20.

## Resting Sell Stop comparison

Use [Red_open_short_native.set](Red_open_short_native.set) or **NativeOrders=true** for the standard MT5 report. Version 1.10 places a Sell Stop at the M30 open minus 0.25 after a qualifying rise. Each higher bid updates the protective stop until entry. The stop freezes at entry. There is one attempt per candle. A surviving short closes on the next M30 candle's first quote.

The custom symbol uses good-till-canceled orders. A timer requests cancellation 100 ms before the next M30 boundary, after the final generated M1 quote. The EA uses specified expiration on symbols that support it. Check the Journal for **Sell stops** and **native errors**. The 10-point run placed 46,456 orders, updated stops 131,625 times and canceled 20,070 orders. It recorded zero late fills, outstanding orders or errors.

### Reading the chart arrows

The EA places the resting order while the M30 candle is green. It triggers one tick below the open. A subsequent recovery can leave a green candle on the chart. The existing rule allows earlier dips before the qualifying rise. At least 17,214 entries had already traded below the open in an earlier minute before the order was submitted. Requiring the candle's first move below the open to occur after the rise would be a different test.

On 8 January 2020 the 19:00 candle opened at 8926.00 and dipped to 8925.75 in its first minute. The 19:05 high of 8937.25 qualified the setup. The 19:14 low of 8925.50 triggered the short at 8925.75. The stop was hit at 8937.25 in the 19:23 minute. The half hour closed at 8938.00. The minute bars separate these events. A completed candle's color is only known at the end of the half hour.

### Matched native tests

Both tests used 1 January 2020 through 4 December 2026 inclusive, one contract, 1 minute OHLC and no execution delay. The custom symbol uses continuous NQ minute data with MNQ economics. MT5 charged zero commissions. The comparison deducts $0.51 per side separately.

| Metric | Previous market sell | Resting Sell Stop |
|---|---:|---:|
| Trades | 26,386 | 26,386 |
| At the trigger | 1,688 | 26,386 |
| MT5 profit before fees | −$243,336.00 | +$56,716.00 |
| MT5 win rate | 32.10% | 38.06% |
| MT5 profit factor | 0.64 | 1.12 |
| MT5 maximum balance drawdown | $244,462.00 | $4,118.50 |
| Net after fees | −$270,249.72 | +$29,802.28 |
| Maximum realized drawdown after fees | $271,345.12 | $6,658.06 |

All entry times, protective stops, exit times and exit prices matched. Both runs used the same generated M1 quotes. The earlier market sell took the simulated bid on the crossing tick, while the resting order received the trigger level. The $300,052 difference measures how MT5 priced those orders. It cannot establish an execution advantage in the market. MT5 filled every triggered Sell Stop at the requested level, including 82 instances where the opening quote of the entry minute was lower. The result is sensitive to fill assumptions. Deducting one additional tick per side ($1 round trip) reduces the new net to $3,416.28. This is a cost sensitivity calculation with trades held fixed.

| Classification of new native trades | Trades | Net after fees |
|---|---:|---:|
| Ambiguous minute sequence | 13,206 | +$44,495.38 |
| Retained by M1 audit | 13,077 | −$15,337.54 |
| Outside the audit sample | 103 | +$644.44 |

The native tester acts on simulated quotes and cannot know the remainder of an entry minute. Excluding ambiguous trades is a retrospective check. The separate **OnTester** result remained −$10,317.54 for the 13,077 retained trades. Its ledger matched the previous run byte for byte. It uses the M30 closing trade for survivors and opening prices on gaps. On those same bars the native entries contributed $34 more and exits $5,054 less than the audit. Resolving the ambiguous sequences requires finer data.

Run `venv\Scripts\python.exe python\compare_red_open_resting.py` with the local reports in `Reports/red_open_short_20261215/`. The original files are in `mt5_20261216/`. The new EA, configuration, report, filtered ledger, `annual.csv` and `matched_trades.csv` are in `resting_20261216/`. The script adds the sequence classification when the 10-point Python event ledger is present.

The M1 audit always uses completed minute bars, including if native execution uses a finer tester model. It marks survivors at the last trade of the M30 candle. It requires prints in the opening and closing minutes. The audit processes a completed M30 at the first quote of the next bar, so allow a subsequent quote for the final eligible candle. A fresh installation needs early_closes.mqh alongside the EA.

## What counts as an unknown sequence?

Each candle can enter once after a rise above its open, on a cross one tick below the open. Earlier dips are allowed. The stop freezes at the high known on entry. Fills are assumed at the level inside a minute or at a worse opening price on gaps. No target is used.

Find the first minute where the running high can qualify and the low can reach the trigger. Reject the entire candle if the entry or stop sequence could depend on an unseen move. Do not retry later. The following counts are among the 26,283 original 10-point entries in 2020–26.

| Reason | Excluded |
|---|---:|
| The rise first qualifies after the minute opens and that minute also reaches the entry | 12,886 |
| Already qualified, then a new high and a cross in the same minute can change the frozen stop | 282 |
| A return to the exact stop may have occurred before or after entry | 38 |
| Total | 13,206 |

An already armed order crossed at the minute open has known entry order. A minute closing at the previously known high with no higher print forces a stop after an intraminute cross. Those cases are retained. The test allows repeat visits to extremes. Simply comparing open-high-low-close against open-low-high-close changes 10,973 original trades, missing another 2,233 with potential hidden reversals. The classification concerns the modeled entry, stop and exit, and cannot resolve exact timestamps or bid/ask execution.

The MT5 audit starts from **all possible signals**. Of 79,616 eligible candles in 2020–26, 30,140 could have entered on some path. Of those, 17,063 were ambiguous, including 3,857 absent from the original directional replay. The remaining 13,077 are identical under either denominator. Excluding ambiguous candles is a retrospective measurement. It selects a different population and cannot serve as a real-time filter at the original entry price.

## Net at one MNQ equivalent and $1.02 round trip

| NQ minute sample | Rule | Original trades | Excluded | Retained | Original net | Retained net |
|---|---|---:|---:|---:|---:|---:|
| 2016–19 | 10 points | 1,917 | 404 | 1,513 | −$423 | −$78 |
| 2016–19 | 30% | 13,030 | 4,160 | 8,870 | −$11,447 | −$10,139 |
| 2016–19 | 30% with 5-point floor | 5,724 | 1,547 | 4,177 | −$2,335 | −$2,848 |
| 2020–4 Dec 2026 | 10 points | 26,283 | 13,206 | 13,077 | $37,777 | −$10,318 |
| 2020–4 Dec 2026 | 30% | 23,884 | 8,625 | 15,259 | $10,224 | −$15,573 |
| 2020–4 Dec 2026 | 30% with 5-point floor | 23,187 | 8,216 | 14,971 | $10,143 | −$15,576 |

At 10 points, 2020–26, the excluded trades contributed $48,094.38 in the original model. The remainder lost $10,317.54 with $12,107.88 realized drawdown. It had 4,250 stops and 5,314 net winners. The EA reproduced every retained entry minute, entry price, stop, exit price, stop flag and net to the cent. The compiler reported zero errors and warnings. Both short manual-test windows also matched. The EA tests fixed points. The two percentage rules use the [Python range study](RANGE20.md) definitions.

For 24 Dec 2025–23 Mar 2026 UTC, compressing MNQ to minutes excluded 844 of 1,351 modeled 10-point entries. All 507 retained entries were also present on seconds, netting $1,677.86 on minutes and $1,673.36 on seconds. Applying the same ambiguity test at one-second resolution excluded only 65 of 1,369 second-based entries, leaving 1,304 and $4,668.92. This shorter, overlapping sample has different coverage and cannot validate the older minute results.

## Reproduce

Run `venv\Scripts\python.exe python\red_open_ambiguity.py --points 10` and `venv\Scripts\python.exe -m unittest discover -s python -p "test_red_open*.py"`. The 10-point run also checks the previous range study's ledgers. All 23 tests passed. The local folder `Reports/red_open_short_20261215/range20/path_audit/points_10/` holds the summary, all possible signals and filtered ledgers. The original market-order verification and compiled copy are under `Reports/red_open_short_20261215/mt5_20261216/`.
