# Does RTL's continuation come from the next GG breakout?

December 13, 2026 · Exploratory study · One MNQ, M30 · [Baseline studies](../README.md) · [Two-contract portfolios and merge tests](PORTFOLIOS.md)

**Revised the same day.** The first version of this page read the share of RTL's extra profit
earned after the GG breakout (74.5%, or 99.7% for the immediate sequence) as evidence of where
the continuation comes from. That share follows from how the trades are grouped. Fake levels
at similar heights split the dollars in a similar way. This version adds 2016–19, a
same-clock-time control and the fake-level check. It also separates the continuations that
could not have had a GG order.

## The question

Since 2020, RTL has earned about 70% of its 1R profit by its first M30 close at least 0.1R up, so
at entry its move looks more finished than GG's. Why is RTL still about as profitable as GG
when it holds to 1R? Is everything after that first close really a GG trade?

## Short answer

- **Holding added profit in both periods.** On the same entries, leaving at
  the 0.1R close earned +0.045R and +0.046R per entry. Holding to 1R added
  +0.036R in 2016–19 and +0.021R since 2020. That is 58% and 29% of RTL's gross 1R profit.
- **The same-clock benchmark earned about half as much.**
  RTL's continuations earned $1.90 each in 2016–19 and $2.03 since 2020. A long held over
  the same clock window on every session of the same year earned $0.88 and $1.10. In both periods the 95% interval
  of the difference includes zero.
- **The holding time is mostly shared with GG.** The actual GG 1R run was long during
  72.2% (2016–19) and 73.6% (since 2020) of it. At those same clock times on other
  dates, GG was long 56.6% and 55.9% of the time.
- **The split at the breakout is descriptive.** Most of the gain lands after the GG
  fill. Levels shuffled between trades produce a similar split.

The timing often overlaps. Whether RTL earns anything beyond market drift in the
extra holding period remains **unresolved**. The green high shows no special ability
to separate the gain into two phases. The [portfolio comparison](PORTFOLIOS.md)
tests whether the two strategies work better together under explicit order rules.

## What RTL earns by holding

Start with all RTL 1R entries. On each trade, compare the ordinary 1R exit with the first
exit the 0.1R rule would have allowed. Keep the original entry schedule so that changing
the exit cannot admit another trade. The [unrestricted 0.1R run](../small-targets/RESULTS.md)
took 14,324 trades since 2020 and earned $41,660 gross because it could trade again sooner.

| Same entries | Entries | Exit at 0.1R | Hold to 1R | Added by holding |
|---|---:|---:|---:|---:|
| 2016–19 | 6,167 | $4,610.50 (+0.0452R) | $10,892.00 (+0.0807R) | **$6,281.50 (+0.0355R)** |
| 2020–Dec 4, 2026 | 10,764 | $28,966.50 (+0.0463R) | $40,983.00 (+0.0675R) | **$12,016.50 (+0.0212R)** |

The table gives gross dollars for one MNQ and mean R per entry. One R is the distance from entry to the
initial stop. Both exits require a completed M30 close at or above the threshold, and
execution is at the next bar's first quote. A single close can clear both thresholds. Only
3,304 and 5,928 trades had a strictly earlier 0.1R exit. These are the **continuations**
below. The other trades contribute zero to the difference. One contract pays the same
round-trip commission under either exit on this fixed schedule, so the difference also holds
after a fixed fee.

## Is the extra just being long?

For each continuation, take the clock window it was open,
say 10:00 to 11:10. Then average the price change over that same window on every session of
the same calendar year.

| Continuations | Count | Median time held | RTL's continuation | Long at the same clock times | Difference |
|---|---:|---:|---:|---:|---:|
| 2016–19 | 3,304 | 76 min | +$1.90 | +$0.88 | +$1.02 (−$0.19 to +$2.14) |
| 2020–Dec 4, 2026 | 5,928 | 71 min | +$2.03 | +$1.10 | +$0.92 (−$2.05 to +$3.90) |

Dollars per continuation, one MNQ, gross. The intervals are 95%, from resampling whole
calendar months 20,000 times. On its own, RTL's continuation has an interval of +$0.69 to
+$3.03 in 2016–19 and −$1.01 to +$5.03 since 2020.

Holding beat the control in 7 of 11 years ([yearly table](#how-stable-is-the-result)).
The exit time is known only after the trade, so this comparison cannot identify
how much of the gain was caused by drift. It uses whole minutes through the start of
the exit minute, caps the one overnight control at midnight and holds the estimated
annual clock averages fixed during resampling. A roughly $1 difference in both
periods is weak evidence of stability. Signal candles averaged 10–12 points in
2016–19 and 37–42 points since 2020.

## Where GG comes in

Matching the ordinary GG 1R ledger to the continuations shows how often the two
single-position runs were long together.

| Between the possible 0.1R exit and RTL's 1R exit | 2016–19 | 2020–Dec 4, 2026 |
|---|---:|---:|
| GG was already long at the start | 1,911 | 3,398 |
| A fresh GG trade from that exact candle filled before RTL exited | 658 | 1,298 |
| Any GG position overlapped the continuation, including later signals | 2,897 (87.7%) | 5,238 (88.4%) |
| Share of continuation time with both strategies long | 72.2% | 73.6% |

The first two rows are included in the overlap count. The time share divides the sum of
intersecting holding intervals by total continuation time. In more than half of the
continuations, GG was already long from an earlier green candle. The rally had started
before RTL's first close in profit.

For comparison, move each intraday window to every other session date in its year
and average the seconds GG was long. Weight by elapsed time. The 3,304 early windows
had 72.23% overlap against 56.58% on other dates. The 5,927 recent intraday windows
had 73.57% against 55.92%. This excludes the one Thanksgiving window crossing midnight
from both sides. The full-sample overlap above includes it.

### Was RTL already open when GG placed the order?

The [October 13 signal-colour study](../signal-colour/RESULTS.md#is-the-combined-curve-smoother-2026-10-13)
found stronger GG trades during open RTL positions. The December lists reproduce
that two-way observation using the 200-point cap. The table shows the difference in
mean gross GG R per trade, RTL open minus RTL flat. Each row uses the same filled
GG trades classified at two different times.

| Period | At GG fill, 95% interval | At GG order submission, 95% interval |
|---|---:|---:|
| 2016–19 | +0.0550R [−0.0047, +0.1163] | +0.0383R [−0.0269, +0.1033] |
| 2020–Dec 4, 2026 | +0.0542R [+0.0031, +0.1058] | +0.0200R [−0.0318, +0.0717] |

Both groups use the same 20,000 draws of calendar months. An RTL position counts
from its entry timestamp up to, but excluding, its exit. Of 5,242 recent GG fills
classified as RTL open, 1,113 were submitted while RTL was flat. A total of 748
had the same modeled entry time as RTL. The two counts overlap. A trading rule must
decide before the fill. The [actual order replay](PORTFOLIOS.md#two-order-rules-on-nq)
shows how that changes the set of trades.

## Why the breakout split says little

The first version split each continuation at a GG order from the candle that produced the
early exit. It allowed an independent GG order even when the ordinary GG run was occupied.
The part from the continuation's start to the GG fill went to "before" and the rest to "after".

| Continuations, 2020–Dec 4, 2026 | Count | Up to the GG fill | After the GG fill | Total |
|---|---:|---:|---:|---:|
| GG order filled before RTL exited | 4,459 | +$60,685.50 | +$8,954.50 | +$69,640.00 |
| GG order placed, not filled before RTL exited | 1,302 | −$54,825.00 | | −$54,825.00 |
| No GG order possible | 167 | −$2,798.50 | | −$2,798.50 |
| **All** | **5,928** | **+$3,062.00** | **+$8,954.50** | **+$12,016.50** |

- **The first row's "up to" amount is positive by construction.** The GG order sits at the
  green high, above the price where the continuation starts. Every trade that fills it has
  already gained that distance.
- **The other rows mostly lose.** Across continuations without a GG fill, 68% ended
  below their starting price. Orders can expire or be replaced before a later rally.
- **"Before" is the small difference of two large numbers.** Resampling whole months gives
  the before total a 95% interval of −$7,430 to +$13,199. The 74.5% after-breakout share is
  not measured with any precision.
- **Fake levels give a similar split.** Shuffle the distance from the early exit price
  to the green high within year, using only continuations with a valid order. Use the
  same eligible quotes for real and shuffled levels. Start after the submission quote,
  include the opening quote at cancellation or replacement, and always exclude the
  RTL exit quote. The real levels reproduce every trigger and dollar in the table.

| Eligible continuations | Count | RTL gain after real level | Shuffled median | Middle 95% of shuffles | At least as high as real |
|---|---:|---:|---:|---:|---:|
| 2016–19 | 3,108 | $4,521.50 | $4,293.00 | $3,215 to $5,364 | 34.0% |
| 2020–Dec 4, 2026 | 5,761 | $8,954.50 | $11,643.75 | $6,682 to $16,663 | 85.5% |
| Immediate sequence only, 2016–19 | 1,279 | $1,780.00 | $1,439.50 | $799 to $2,110 | 15.6% |
| Immediate sequence only, since 2020 | 2,548 | $4,103.50 | $5,284.75 | $2,313 to $8,264 | 78.3% |

These are RTL dollars from a reached level to RTL's own exit. A real GG trade has
its own stop and target. The shuffle compares the location of the split and cannot
measure the profitability of opening a GG position.

In 2016–19 the same three rows were +$9,874.00 up to and +$4,521.50 after the fill (2,340
trades), −$8,178.00 (768) and +$64.00 (196). The before total's interval was −$243 to +$3,624.

Of the 167 continuations since 2020 that could not have had a GG order, the next bar opened
at or above the green high in 108. Another 58 fell outside the entry window or the 200-point
candle cap, and in one the qualifying candle was not green. In 2016–19 there were 196: 194
opened at or above the green high and 2 had a qualifying candle that was not green.

**The immediate sequence** is the case behind the question. A red candle comes first. The
next candle breaks its high, fills RTL and closes above the 0.1R threshold while the 1R
trade stays open. It happened 2,636 times since 2020 and 1,362 times in 2016–19. Its 99.7%
after-breakout share rests on a before total of $13.50. The 1,981 trades that filled GG
contributed +$26,251.50, the 655 that did not −$26,238.00. The before total's interval runs
from −$6,791 to +$6,694.

## Paired trades

Of the 1,298 fresh GG fills since 2020, **1,124** came from the immediate sequence. GG
entered a median 15.5 points above RTL. Its 1R threshold was higher on 1,074 pairs (95.6%),
by a median 23.75 points. In 2016–19 there were 524 pairs. GG entered a median 4.25 points
above RTL, and its threshold was higher on 505 (96.4%), by a median 6.5 points.

| Gross outcome on paired trades | 2016–19, GG won | 2016–19, GG lost | Since 2020, GG won | Since 2020, GG lost |
|---|---:|---:|---:|---:|
| RTL won | 224 | 130 | 498 | 241 |
| RTL lost | 5 | 165 | 6 | 378 |
| RTL broke even | 0 | 0 | 0 | 1 |

Pairing requires RTL to survive long enough for a later GG fill. That selects positions
already moving in RTL's favour. In a shared rally, RTL's lower entry and closer target get
to its exit first. The imbalance describes this selected sequence and cannot be used to rank
the full strategies at entry.

### May 20, 2025

![RTL buys at 21,440 and GG at 21,452. The 08:00 candle closes above RTL's 21,460 threshold but below GG's 21,478 threshold. RTL earns $72.50 and GG loses $52.](rtl-gg-sequence.png)

The 08:00 candle traded above both targets intrabar. Its close of 21,475.50 qualified
only RTL. RTL sold at 21,476.25 at 08:30 and GG stayed open through the reversal.

## How stable is the result?

| Year | Continuations | Added by holding | Long at the same clock times | Immediate sequence only |
|---|---:|---:|---:|---:|
| 2016 | 830 | −$332.50 | +$391 | −$415.50 |
| 2017 | 838 | $1,203.50 | +$1,035 | $153.50 |
| 2018 | 803 | $2,470.50 | +$178 | $1,557.00 |
| 2019 | 833 | $2,940.00 | +$1,311 | $700.00 |
| 2020 | 890 | −$1,205.00 | +$2,013 | −$474.00 |
| 2021 | 841 | $1,383.50 | +$1,471 | −$260.50 |
| 2022 | 842 | $758.50 | −$2,024 | −$2,944.00 |
| 2023 | 868 | $3,763.50 | +$2,648 | $3,546.00 |
| 2024 | 867 | $6,189.00 | +$1,330 | $3,295.00 |
| 2025 | 857 | $2,301.00 | +$2,554 | −$822.50 |
| 2026 through Dec 4 | 763 | −$1,174.00 | −$1,456 | $1,777.00 |

Holding added money in 3 of 4 years in 2016–19 and in 5 of 7 since 2020. It beat the
clock-time control in 7 of 11 years. The immediate sequence alone added money in 3 of 4
and 3 of 7 years. Its mean per opportunity was +$1.46 (−$0.22 to +$3.21) in 2016–19 and
+$1.56 (−$2.64 to +$5.59) since 2020.

## What this does not say

- It doesn't say RTL's hold is worthless. It added money in both periods. About half of it
  matched what a long at the same clock times earned, and that part depends on NQ rising.
- The [separate comparison](PORTFOLIOS.md) tests three independent portfolios, a
  gated GG entry and an RTL-to-GG hand-off. The continuation split alone cannot
  rank these alternatives.
- Earlier studies have already examined this NQ history, so treat the findings as exploratory.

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
It also prints the clock-time control, fake-level shuffles (5,000 per group, seed 42),
overlap benchmark and GG results by RTL state. `python/test_rtl_gg_continuation.py`
checks clock windows, position boundaries and order lifetimes on hand-made minutes.
