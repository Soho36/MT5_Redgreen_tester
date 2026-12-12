# Does RTL's continuation come from the next GG breakout?

December 13, 2026 · Exploratory study · One MNQ, M30 · [Baseline studies](../README.md)

**RTL and GG often participate in the same rally.** From January 2020 through December 4,
2026, RTL earned 71% of its gross 1R profit by the time the 0.1R rule would have closed
the same entries. Of the additional $12,016.50 from holding, $8,954.50 came after the
qualifying green candle's high broke. The two strategies were both long for 73.6% of
the remaining holding time.

RTL enters at the earlier red high and keeps its original stop and target. GG enters
higher and measures risk from a different candle. On 1,124 paired trades in the immediate
red-to-green sequence, RTL won while GG lost 241 times. The reverse happened six times.

## What RTL earns by holding

Start with all 10,764 RTL 1R entries. On each trade, compare the ordinary 1R exit with
the first exit the 0.1R rule would have allowed. Keep the original entry schedule so
that changing the exit cannot admit another trade. The [unrestricted 0.1R run](../small-targets/RESULTS.md)
took 14,324 trades and earned $41,660 gross because it could trade again sooner.

| Same 10,764 entries | Gross profit | Mean return per entry |
|---|---:|---:|
| Exit at 0.1R | $28,966.50 | +0.0463R |
| Hold to 1R | $40,983.00 | +0.0675R |
| Additional return from holding | **$12,016.50** | **+0.0212R** |

One R is the distance from entry to the initial stop. Both exits require a completed
M30 close at or above the threshold. Execution is at the next bar's first quote. A single
close can clear both thresholds. Only **5,928** trades had a strictly earlier 0.1R exit.
The other 4,836 contribute zero to the difference. One contract incurs the same round-trip
commission under either exit on this fixed schedule, so the difference also holds after
a fixed per-side fee.

## The red-to-green sequence

The immediate sequence begins with a completed red candle. The next M30 candle breaks
its high, fills RTL and closes green above the 0.1R threshold while the 1R trade remains
open. The green high now defines a potential GG buy stop. This happened **2,636** times.
The broader sample also includes delayed RTL fills and trades that first qualified for
an early exit on a later candle.

For each opportunity, allow an independent GG order even when the ordinary GG strategy
is occupied. Use only the green candle that produced the early exit. A trigger counts
if its order fills before RTL exits. Keep RTL's original exit throughout.

| Period and sample | Opportunities | GG triggers | Before trigger, including misses | After trigger | Total added by holding | Share after trigger |
|---|---:|---:|---:|---:|---:|---:|
| 2020–Dec 4, 2026 · Immediate | 2,636 | 1,981 | $13.50 | $4,103.50 | $4,117.00 | 99.7% |
| 2020–Dec 4, 2026 · All | 5,928 | 4,459 | $3,062.00 | $8,954.50 | $12,016.50 | 74.5% |
| 2016–19 · Immediate | 1,362 | 954 | $215.00 | $1,780.00 | $1,995.00 | 89.2% |
| 2016–19 · All | 3,304 | 2,340 | $1,760.00 | $4,521.50 | $6,281.50 | 72.0% |

**Why only $13.50 before the breakout?** On the 1,981 immediate sequences that triggered,
RTL earned $26,251.50 between its possible early exit and the GG fill. The 655 other
sequences lost $26,238.00 through their final RTL exits. Those amounts almost cancelled.
The 99.7% is a share of aggregate incremental dollars. It says little about the odds
that any particular trade will continue.

For a trigger, the amount after the breakout equals $2 times the difference between
the final RTL exit price and the GG fill price. For a miss, the entire change goes in
the before column. This measures where RTL earned its profit. A new GG trade would
have its own stop, exit, commission and position constraints.

## What the two single-position runs actually traded

Matching the ordinary GG 1R ledger to the 5,928 RTL continuations gives a different
count from independently testing every green high. Each strategy can hold one position.

| Exposure between the possible 0.1R exit and the actual RTL 1R exit | Result |
|---|---:|
| GG was already long and continued holding at the start | 3,398 |
| A fresh GG trade from that exact candle filled before RTL exited | 1,298 |
| Any GG position overlapped the continuation, including later signals | 5,238 (88.4%) |
| Share of elapsed continuation time with both strategies long | 73.6% |

The first two rows are included in the overlap count. The time share divides the
sum of intersecting holding intervals by total continuation time. It weights long
trades more heavily than short ones.

Of the 1,298 fresh GG fills, **1,124** came from the immediate sequence. GG entered
a median 15.5 points above RTL. Its 1R threshold was higher on 1,074 pairs (95.6%),
with a median difference of 23.75 points across the pairs.

| Gross outcome on paired trades | GG won | GG lost |
|---|---:|---:|
| RTL won | 498 | 241 |
| RTL lost | 6 | 378 |
| RTL broke even | 0 | 1 |

Pairing requires RTL to survive long enough for a later GG fill. That selects positions
already moving in RTL's favour. The 241-to-6 imbalance describes the selected sequence
and cannot be used to rank the full strategies at entry.

### May 20, 2025

![RTL buys at 21,440 and GG at 21,452. The 08:00 candle closes above RTL's 21,460 threshold but below GG's 21,478 threshold. RTL earns $72.50 and GG loses $52.](rtl-gg-sequence.png)

The 08:00 candle traded above both targets intrabar. Its close of 21,475.50 qualified
only RTL. RTL sold at 21,476.25 at 08:30 and GG stayed open through the reversal.

## How stable is the result?

The immediate sequence earned more from holding in three of seven recent calendar
years. Its 2023 and 2024 gains together exceeded the entire seven-year gain.
The broader sample gained in five of seven years.

| Year | Immediate, before trigger including misses | Immediate, after trigger | Immediate, total | All continuations, total |
|---|---:|---:|---:|---:|
| 2020 | −$292.00 | −$182.00 | −$474.00 | −$1,205.00 |
| 2021 | −$779.50 | $519.00 | −$260.50 | $1,383.50 |
| 2022 | −$774.00 | −$2,170.00 | −$2,944.00 | $758.50 |
| 2023 | $1,047.50 | $2,498.50 | $3,546.00 | $3,763.50 |
| 2024 | −$773.50 | $4,068.50 | $3,295.00 | $6,189.00 |
| 2025 | −$642.50 | −$180.00 | −$822.50 | $2,301.00 |
| 2026 through Dec 4 | $2,227.50 | −$450.50 | $1,777.00 | −$1,174.00 |

Resampling whole calendar months 20,000 times gave a 95% interval of **−$2.64 to +$5.59**
around the immediate sequence's mean additional $1.56 per opportunity. Across all
5,928 continuations the mean was $2.03, with an interval of **−$1.01 to +$5.03**.
Both intervals include zero. The timing overlap is clear in this history. Whether
continued holding reliably adds dollars remains an open question.

## Reproduction

The [analysis script](../../../python/analyze_rtl_gg_continuation.py) reads the
[small-target replay](../small-targets/RESULTS.md#reproduction) in
`Reports/small_targets_20261210/`. It uses the two 1R trade files, the December 5
minute cache and the archived GG 1R export. With those local inputs, run from the project root.

```powershell
.\venv\Scripts\python.exe python\analyze_rtl_gg_continuation.py
```

The one-minute OHLC replay uses the 200-point candle cap, 01:00–23:30 chart-time
entry window, early-close calendar and session flatten fallback. A new green signal
replaces an unfilled GG order. An invalid range or session cutoff cancels it. The
tester checks resting orders on the opening quote before processing the new bar.
Intraminute ordering follows the tester model.

The script checks the GG ledger against native fills and matches the independent
green orders to actual GG entry times, prices and stops. It reuses the
[verified RTL split-exit calculation](../small-targets/RTL_SPLIT_EXITS.md) and
reconciles the continuation totals to the difference between the two RTL exit schedules.
