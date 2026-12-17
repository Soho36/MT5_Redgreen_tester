# Research journal

## 2026-10-25: Drawdown research synthesis

- User asked to review the latest crystal-ball and related experiments and commit
  the conclusions. Saved [synthesis](baseline/rtl-market-regimes/SYNTHESIS.md):
  identification, false alarms and restart timing remain obstacles; tested filters
  do not establish an adoption case. Preserve Rule B's qualified risk benefit and
  distinguish manageable drawdowns from unlimited losses or guaranteed recovery.
  No strategy change.

What we did, day by day, and what each step answered. Newest day last.
For the current state of the strategy, see [STATUS.md](STATUS.md).

## Where we are now (strategy line updated 2026-10-13, weekly and VWAP lines 2026-10-27, news-day line 2026-11-10, GG bad-day, 16-17, size-cap and original whipsaw lines 2026-11-11, whipsaw follow-up, overlays and review 2026-11-12, mirrored sell limit 2026-11-16, M15 line 2026-11-28, midpoint and stop-reversal lines 2026-12-09, the rest 2026-10-01)

- **Strategy:** buy stop over the last red M30 candle, stop at its low, bar-close exit at ≥ 1R,
  no red-run cap (`MaxRedRun = 0` since 2026-10-13; it was 3), flatten at 23:30 with the fallback fix.
  2020-01 → 2026-10-01: net $38.5k, PF 1.091.
- **Entry and exit tweaks are largely exhausted;** most ideas failed. The red-run cap, the only one that
  survived, was dropped on 2026-10-13.
- **Data rebuilt** (`MNQcontDTBNT20102026`) and **early-close calendar** added: the strategy is
  now strictly intraday. On clean data 2.5R beats 1R in both periods.
- **RR = 1.0, decided** after the clean-data check (pre-set rule not met). Use symbol
  `MNQcontDTBNT20102026_2`.
- **`MaxRedRun` confirmed on clean data;** cap 3 kept as the balanced choice (cap 1 = safest).
  Dropped 2026-10-13 after the test was extended to 2026-10-01.
- **Limit-order entry rejected** and **time of day checked** (no change), 2026-10-02.
- **Weekly RTL (2026-10-27):** flattening every session barely changes it; per trade it beats M30 in R but
  trades ~6 times a year with a ~$1.5k stop per MNQ and earned less recently. Controls: no edge beyond being
  long NQ (plain weekly long as good; timing not better than random). Weekly GG is weaker still
  (2020-26 DD $18.8k, 2022 -$12.9k). Not adopted.
- **VWAP gate (2026-10-27):** on NQ 2016-26, skipping new signals more than one A20 below session VWAP
  about halved drawdown (full MT5 replay). The frozen test on other instruments failed: 0 of 3 (ES, YM,
  RTY) confirm, and NQ 2010-15 fails too. On ten Nasdaq-100 stocks (2026-10-28) far-below trades are
  clearly weaker, but the drawdown benefit fails in 2018-19, so that frozen test does not support it
  either. The VWAP line closes on history; a forward paper test remains possible. Not adopted.
- **News days (2026-11-10):** skipping CPI/payroll/FOMC sessions looked better since 2020, but the
  [review](baseline/rtl-news-days/REVIEW.md) found the gain sits in 15 of 210 news days and reverses with
  the VWAP filter on. Not shown; only forward data can settle it. Not adopted.
- **GG bad-day filters (2026-11-11, first look):** large green signals, the first cash bar, news days and
  "stop after N losses" do not pick out the bad trades on the saved GG ledger; each helps in one era
  only. Big candles carry a thinner edge per unit of risk, not a negative one. Nothing adopted.
- **16-17 entry exclusion (reviewed 2026-11-11):** on RTL it is the best of the 22 hours to close and
  costs nothing; on GG it has cost profit since 2020 (-$3.9k) for a lower drawdown. A risk reducer,
  not an edge; do not extend it to 17-18 on GG. Forward data only.
- **GG size cap (2026-11-11, native replay):** skipping signals >= 5x the session's typical bar fails
  the pre-set screen: acceptable at 5x only, about -$5k at 4x and at 6x since 2020, and the largest
  risk and worst trade stay the same. Not adopted.
- **Whipsaw sessions (2026-11-11, frozen event study):** after a session with three or more large
  swings the next session moved more than after equally large days (0.93 against 0.57 normal-day
  ranges; both eras; ES, YM and RTY agree). No direction, and GG / RTL results on the next session
  do not differ measurably. A market fact worth logging forward, not a rule. Nothing adopted.
- **Whipsaw follow-up (2026-11-12):** adding the unchanged flag to minute-volatility forecasts
  gives no demonstrated improvement: pooled squared error +0.05%, eras disagree.
  Strict shape groups are small; inspect event-only examples before refining labels.
- **Whipsaw overlays and their review (2026-11-12):** an extra contract on the session after a
  whipsaw day adds about $8k per strategy with more drawdown; 2R, days 2-3 and shorts show
  nothing. Reviewed: next-session trades already risk 1.65x the usual dollars and look +0.05 to
  +0.07 R better at equal risk, but that rests on five sessions and is not shown; days picked by
  a plain volatility forecast do as well. Trade the next session as normal, add no size.
- **RTL mirrored (2026-11-16):** a sell limit at the red high with the stop one range above
  is the other side of RTL's entry and loses in every period, before costs too (2020-26:
  -$33k with RTL's exit mirrored, -$48k with a take profit at the low). Closed.
- **M15 for big signals (2026-11-28):** trading an M30 signal over 100 points through its last M15
  candle caps the worst loss near $200 but lowers full-history net by $7.6k (GG) to $9.9k (RTL).
  A risk trade-off, not an edge.
- **Midpoint entries and pullbacks (2026-12-08/09):** a buy limit at the signal midpoint after the
  breakout earns far less than the breakout. A pullback to the midpoint makes a loss likely (about
  3 in 4, as a fair coin would), but what is left of the trade is still worth a little: moving the
  target closer or cutting there both cost money. Keep the original stop and target.
- **Stop reversals (2026-12-09):** after an RTL stop, a separate account shorts the signal low; if
  that short stops, a third account buys the high again. Per unit of risk the third long is RTL
  again, and most of its recent dollars came in the last 12 months. Two or three accounts lower
  drawdown per dollar of profit since 2016 (all from the short) but lose in more months, all
  three lost together before 2016, and one tick of slippage reverses the comparison. No baseline change.
- **Q1–Q5 answered (no filter).** **Next:** execution realism (live/demo fills and slippage)
  and the live sizing decision; new ideas go into the Inbox.

---

## 2026-09-28: Can preceding bars improve entries?

- Built `RR_r_MFE_buy-stop-entry_features.cs` (logs the last 30 bars per trade) and
  `analyze_features.py` (10 bar-only features, judged one at a time).

## 2026-09-29: Entry filters

- **Feature scan (2020–26):** no feature isolates a losing group. One theme stood out:
  "falling-knife" signals near the 20-bar low trade at about breakeven.
- **Location + red-run** looked good after the fact (DD halved). → Built the runband EA from
  the buy-stop base (`MaxRedRun`, `MinLocation`).
- **MT5 confirmation:** location **not confirmed**; all profit differences are within noise.
- **2010–19 baseline:** 2010–14 has **no edge** even before costs. 2015 onwards looks like today.
- **MaxRedRun train/test:** chosen on 2015–19 by a pre-set rule (→ 3), then frozen on
  2020–26: PF up in 6/7 years, DD −17%, profit flat. **Adopted** (small effect).

## 2026-09-30: Project tidy-up, more entry questions, exits

- Project reorganized into `mt5/`, `python/`, `docs/`, `data/`.
- **Q1 interrupted decline / Q2 recovery after a new low:** periods disagree. **No filter.**
- **First-touch +1R exit (estimate):** worse than the bar-close exit. The overshoot beyond
  1R (about +0.6R on ~70% of winners) is valuable.
- **Data review:** pre-2019 data is NQ-based; the clock is Chicago + 8 h; roll contracts were
  picked with same-day volume; the NQ/MNQ join and any price adjustment are unverified.
- **Exit thresholds 0.75–2R + fixed TP (MT5):** fixed TP is worse. **Found a bug:** positions
  were held for days when the 23:30 bar was missing.
- **RR grid 0.5–5:** a noisy curve. Gains above 1R mostly came from those multi-day holds.

## 2026-10-01: Flatten fix and "capture the wick"

- **Flatten fallback** (new `FlattenFallback` input): the cause was early-close days and
  DST-mismatch weeks. Multi-day holds are gone; the baseline barely changes.
  **RR stays 1.0:** in dollars the best RR differs by period; average R prefers higher RR.
- Added the one-page [STATUS.md](STATUS.md) and summary boxes on the long docs.
- **Resting limit above the target (estimate):** winners give back about 0.3–0.4R, but every
  limit level is worse because it caps the big runners. **Rejected.**
- **Trailing stop after +1R at 0.25 / 0.5 / 1.0R (MT5):** worse in 2015–19, mixed in
  2020–26. **Rejected.** The bar-close exit stays.

## 2026-10-01 (later): Sizing, overnight trades, data rebuild

- **Sizing (real cost $1.05/contract):** fixed-$200-risk sizing capped at 5 contracts beats
  1 contract in 2020–26 but not in 2015–19 (small candles multiply commission). Sizing
  **doesn't change** the RR answer. Keep 1 contract for research.
- **Why ~70–95 overnight trades remain:** a bar-time dump showed the data clock shifts one hour
  in US/EU DST-mismatch weeks (55–60% of them); the rest are holiday early closes.
  Data before 2016 also had a different session shape.
- **Rebuilt the data** from the Databento source ([DATA_BUILD.md](reference/DATA_BUILD.md)): consistent
  clock, rolls without hindsight. Confirmed the old file was shifted 1 h in mismatch weeks.
  Dropped the pre-2016 post-16:00-Chicago tail bars. Imported as `MNQcontDTBNT20102026`.
- **Early-close calendar** ([results](baseline/early-close-calendar/RESULTS.md)): on the new data all
  remaining overnight holds started on early-close days. A data-derived calendar (262 sessions,
  matching the published schedule) makes every run flat at session end. Profit is unchanged.
  On clean data **2.5R beats 1R in both periods** (net $, PF, avg R).
- **RR 1.0 / 2.0 / 2.5 / 3.0 on `MNQcontDTBNT20102026_2`** ([results](baseline/rr-clean-data/RESULTS.md)):
  higher RR clearly better in 2016–19 and in R terms, flat in 2020–26 dollars. The rule
  required all of 2.0–3.0 to beat 1.0 in both periods; it failed by $78 (2.0R, 2020–26).
  **Decided: RR stays 1.0.**
- **MaxRedRun train/test on clean data** ([results](baseline/maxredrun/RESULTS.md)): 2016–19 training
  picked cap 1 (cap 3 second). Frozen on 2020–26, cap 1 vs off: PF 1.098 → 1.134, DD −30%,
  but −23% profit. Cap 3 = balanced (DD −16%, profit −2%). The cap is confirmed; its value is
  a risk/profit choice.

---

## 2026-10-02: One averaging entry near the protective stop

- [Averaging study](baseline/averaging-entry/RESULTS.md): one equal-sized add at 5/10/20% R
  above the original stop, original bar-close target kept. All worse in the OHLC
  model; 10% also worse with generated ticks in both periods. **Keep it off.**
- The added leg loses in every year. Twelve valid MT5 runs reconcile; a stop-before-
  limit execution case required basket accounting across two position identifiers.
- **Execution review is now first priority:** finer generated ticks reduce the
  matched baseline net from $6,485 to $612 / $37,981 to $19,435 at $1.05 per contract.
  No strategy default changed. Neither model uses historical trade ticks.
- Preserved invalid diagnostics, repaired 40 missing control-export rows strictly
  from its complete MT5 report, fixed runner log-rotation handling, and restored
  temporary MT5 storage redirections after the final run.

## 2026-10-02 (later): Standalone buy-limit entries, OHLC only

- User prefers one-minute OHLC for raw screening; no further generated-tick
  testing planned. Found the archived limit-only EA and reproduced its
  high-trigger behavior while retaining current session handling.
- [Standalone screen](baseline/limit-only/RESULTS.md): 80/90/95% offsets all profitable
  in 2020–26, all lose in every year of 2016–19. Primary 90%: −$2,951 / +$7,021
  net, DD $3,035 / $1,118. No adoption; keep the separate research variant.
- Eight MT5 runs reconcile to full reports; both controls match the historical
  OHLC baseline. Limit runs contain no buy-stop orders. Immediate placement is
  implemented as an option but was not backtested.
- **Follow-up, 80% / RR 2** (user's 2020–26 run: $8.8k net): fills are realistic and stops
  reasonable, but it's concentrated in ~20 trades and positively correlated with the baseline.
  On 2016–19 the same settings lose −$3.1k (4 of 4 years). **Limit entry rejected.**
- **Time of day** ([results](baseline/time-of-day/RESULTS.md)): five session blocks by order-placement
  time. Every block is profitable in both periods and none is consistently weak, so **no
  window change**. The edge is spread across the session.
- **Q3, overlap vs staircase** ([results](baseline/q03-overlap/RESULTS.md)): did the bars before the
  signal keep crossing the same prices, or move steadily? No overlap/direction group loses
  in both periods at N = 5/10/20, so **no filter**.
- **Q4, pullback vs broader move** ([results](baseline/q04-context/RESULTS.md)): older × recent direction
  groups at (5, 20), (3, 10) and (10, 40) are all profitable in both periods. "Pullback in an
  advance" is not better. **No filter.** With Q1–Q4 done, pre-entry bar shape looks exhausted.
- **Q5, signal-candle shape** ([results](baseline/q05-candle-shape/RESULTS.md)), the user's new question:
  doji / hammer / shooting star / full body / other. No shape loses in both periods. Doji loses
  in 2016–19 but is strong in 2020–26; full body is the reverse. **No filter.**

## 2026-10-02: Trend-conditioned targets on baseline RTL

- User clarified: import only the trend idea, retaining our RTL entry, stop,
  filters and bar-close-qualified market exit. No GG, sell-limit exit or forward test.
- [Study](baseline/trend-rr/RESULTS.md): six bull/neutral/bear mappings with previous-day
  50/200 MAs and 40/200, 60/200 checks. Primary mild/strong mappings reduce
  net/DD in both usual periods; annual historical selection also fails the
  required improvement. Keep fixed 1R.
- All 16 OHLC runs passed the audit, including 1,257,870 target checks. Annual
  selection net/DD: 8.89 versus fixed 9.00 (−1.3%); only 3/11 years improve.
  Neighboring MA results change sign. Higher assumed costs favor lower turnover,
  but slippage remains unmeasured. Baseline source and defaults are unchanged.

## 2026-10-03: Price-level context (Q6/Q7)

- [First screen](setups/horizontal/support-bounce-long/q06-q07-price-levels/RESULTS.md): previous-session support proximity and
  overhead room, with current-session/week comparisons. No filter qualifies;
  nearby resistance groups profit in both periods, while near-support samples
  are sparse and PF rankings disagree. No full filtered-strategy rerun triggered.
- Reused 14,968 matching baseline trades; verified 3,053,472 candle values,
  1,191 independent level windows and 5 timing/roll unit tests. No EA changes.

## 2026-10-03: Support breach and reclaim (Q8)

- [Study](setups/horizontal/support-reclaim-long/q08-breach-reclaim/RESULTS.md): current-session reclaims increase the
  90-minute +0.5R response rate by 6.1 / 3.1 pp, including unfilled signals.
  Mean forward return and trade PF do not improve in both periods; no filter.
- Audited 35,632 attempts, 14,968 baseline fills and 803 independent forward
  windows. Deeper breaches preserve the probability association; resistance
  approach/breach paths remain a separate proposed study.
- [Post-hoc dispersion check](setups/horizontal/support-reclaim-long/q08-breach-reclaim/RESULTS.md#post-hoc-check-direction-or-dispersion):
  reclaims also hit -0.5R more often (+3.9 pp recently), so the 2020-26 excess is
  wider outcomes, not upward bias; smaller signal ranges inflate R. Next study:
  report both tails and a lagged-ATR normalization.

## 2026-10-03: Recovery speed and symmetric outcomes (Q9)

- [Study](setups/horizontal/support-reclaim-long/q09-reclaim-speed/RESULTS.md): fast <=2 versus slow >=6 minutes gives no
  reliable post-M30 advantage in 130/218 matched current-session pairs. No
  candidate qualifies; immediate reclaim entries remain a different experiment.
- Both half-R barriers are reached more often after reclaim (25.7% vs 19.3%),
  but the excess reverses in lagged-volatility units. Smaller signal ranges are
  a substantial normalization issue; no general volatility or liquidity claim.
- Rebuilt minute paths and checked every available Q8 forward window. Python
  suffices for this diagnostic; no EA changes or additional MT5 runs.

## 2026-10-03: Support candles versus the entire red-signal population (Q10)

- User moved the focus from speed to actual M30 strategy outcomes and specified
  fixed -1R SL/+1R TP for this experiment. A new isolated MT5 reference run gives
  16,395 fills from 38,853 attempts; all 52,070 potential signals are accounted for.
- [Results](setups/horizontal/support-bounce-long/q10-support-interaction/RESULTS.md): current-session interaction/rest PF
  1.226/1.000 earlier, 1.079/1.084 recently. Weekly interactions improve both
  periods but only 79/146 trades. No candidate qualifies; production unchanged.
- Audited 51,104 report deals and 58,965 order brackets over full history;
  subset/complement attribution and costs reconcile. Preserve the original-exit
  interim screen separately; its outcomes are not mixed into this experiment.

## 2026-10-03: Archive speed direction and organize level research

- At the user's request, [archive Q9 and the intrabar/early-entry proposals](setups/horizontal/support-reclaim-long/q09-reclaim-speed/ARCHIVE.md)
  in place. Preserve Q8/Q9 evidence and frozen protocols; this is a change in
  research direction, not a claim that all speed effects are disproven.
- [Active definition](setups/horizontal/README.md): any qualifying red M30 candle with
  low <= known support <= high, regardless of open/close side. The completed
  fresh-interaction Q10 screen is narrower; broad follow-up remains pending.
- Move all six level-output directories under `Reports/levels/` and result
  documents under `docs/levels/`; preserve old metadata/dependency snapshots
  and a relocation inventory. Update code paths and links; no numerical
  results, production rules or source data changed during organization.
- Validation after relocation: 21 focused tests, Q8/Q9/fixed-1R saved-output
  verifiers, 77-file inventory reconciliation and 130 local links all pass.

## 2026-10-04: Original exit restored; Q11 one-week swing-low support specified

- Q10's [original-exit screen](setups/horizontal/support-bounce-long/q10-support-interaction/RESULTS.md) is now the
  primary result; fixed TP is secondary. Previous-week interactions beat the
  rest in both periods (PF 1.707/1.451) but with only 72/137 fills.
- Froze the [Q11 protocol](setups/horizontal/support-bounce-long/q11-level-visit/PROTOCOL.md): confirmed M30 swing lows
  (N = 5) from a rolling one-week window, merged within 0.5 x ATR; support = revisit
  from above after a 1 x ATR departure, undercuts allowed until a close more than
  0.5 x ATR below. Two weeks and N = 3 reported alongside. Not run.
- Built the Q11 level code, 12 unit tests and [example charts](setups/horizontal/README.md)
  (`python/plot_level_visit_example.py`). The charts showed candles slicing far
  through levels counted as support, so the protocol was amended before any
  outcome: the signal low may undercut by at most 0.5 x ATR. Level contacts
  from below go to a separate inbox question.

## 2026-10-04: Q11 run, one-week swing-low support

- [Results](setups/horizontal/support-bounce-long/q11-level-visit/RESULTS.md): candidates beat every other signal
  in both periods (PF 1.201/1.087, 1.140/1.099) but by little; all intervals
  include zero and N = 3 disagrees, so no full rerun and no filter. Recently,
  signals with no level nearby do better than candidates.
- 52,070 signals classified under three settings; 1,323 sampled signals
  re-derived independently with no mismatch; partitions reconcile.

## 2026-10-04: Q12 broad support-origin contact, no broken-level retirement

- User requested the broad question and keeping levels eligible despite earlier
  breaks. [Protocol](setups/horizontal/support-bounce-long/q12-broad-support/PROTOCOL.md): contact only; no departure,
  depth or open/close-side restriction; original exit and fixed Q11 map settings.
- [Results](setups/horizontal/support-bounce-long/q12-broad-support/RESULTS.md): rolling swing-low contact/rest PF
  1.137/1.061 earlier and 1.084/1.143 recently, 5/11 years better. Both sensitivities
  reverse too. Broad session contact also reverses; weekly contact remains an
  uncertain lead with 101/175 fills. No filter or new MT5 run.
- New runner fails on missing/changed inputs, checks 312,420 signal/definition
  rows, reconciles 12 partitions and preserves all Q10/Q11 files. Eight tests pass.

## 2026-10-04: Q13 previous-week-low concentration audit

- Committed broad-support Q12 as `7d99d5e`. [Q13](setups/horizontal/support-bounce-long/q13-weekly-low/RESULTS.md)
  counts 126 filled weekly events behind 276 trades. Earlier advantages survive
  single-year/week deletions; recent profit is concentrated in 2025-2026 and
  its average-R advantage flips after removing the largest trade.
- Symmetric trimming/equal-event weighting remain positive, but weekly cluster
  intervals include zero. No new filter, subgroup search or MT5 run; seven tests
  and upstream hashes pass. Code, protocol, ledgers and results saved separately.

## 2026-10-04: PWL yearly view against other RTL

- Committed Q13 as `e7f454c`. [Yearly view](setups/horizontal/support-bounce-long/q13-weekly-low/YEAR_VIEW.md) adds
  other-RTL means beside PWL: recent relative returns alternate, with 2023
  already stronger than 2025/2026 and 69/175 contacts in negative 2022/2024.
- Dollars and R have different risk weights; 2025's strong trade result is
  carried by 4/12 positive weekly events. All 11 comparisons and 126 event
  sums reproduce from saved trades; causal regime explanation remains open.

## 2026-10-04: Q14 rising trendline support, draft protocol

- New separate study, [docs/trendlines/](setups/trendlines/README.md); same questions,
  population, exit and gate as Q11/Q12. The old `Trendline_rejection.cs` EA is
  the idea source only (per-bar touch counting, today's ATR for old bars).
- [Draft protocol](setups/trendlines/uptrend-bounce-long/q14-trendline-support/PROTOCOL.md): lines through consecutive
  higher N=5 swing lows in one week, >=10 bars apart, rising >=0.02 x A per bar;
  candidate = revisit of an unbroken, departed line from above (low >= V - D).
- Example charts led to the consecutive-lows and slope-floor rules (all pairs
  gave a fan of ~3 lines per contact and near-flat lines). Counts only: about
  9.5% of signals are candidates in both periods. Code + 12 tests; no outcomes.

## 2026-10-04: Q14 run, rising trendline support

- User approved the draft; froze it (`5cc52ef`) before outcomes. [Results](setups/trendlines/uptrend-bounce-long/q14-trendline-support/RESULTS.md):
  candidates do worse than every other signal in both periods (PF 1.029/0.950
  vs 1.114/1.124, 565/821 fills); broad unbroken-line contact also worse. No filter.
- Two-week and N=3 agree recently. Only "anchors >46 bars apart" is better in
  both periods (one of 23 label cells, post hoc). It is not a lead under the frozen rule.
- Consistency check caught a mixed broken/not-departed grouping bug before any
  outcome; fixed to the frozen text, test added. 1,323 signals re-derived
  independently with 0 mismatches; 12 partitions reconcile.

## 2026-10-04: Q15 falling trendline resistance, draft protocol

- Committed Q14 as `839d79b`. [Q15 draft](setups/trendlines/downtrend-breakout-long/q15-falling-resistance/PROTOCOL.md): Q14's
  frozen definitions mirrored to consecutive lower swing highs; candidate = red
  signal pressing into an intact falling line from below, so a fill breaks it.
- Code reuses the Q14 classifier via price negation; 7 tests build falling
  scenarios directly. Counts only: ~9% of signals are candidates in both periods.

## 2026-10-04: Q15 run, falling trendline resistance passes the gate

- Froze the draft as approved (`e916e40`). [Results](setups/trendlines/downtrend-breakout-long/q15-falling-resistance/RESULTS.md):
  candidates PF 1.325/1.332 vs 1.088/1.090, avg R +0.093/+0.110 vs -0.012/+0.056,
  412/693 fills, 8/11 years; two weeks, N=3 and broad contact all pass too.
- Caveats: avg-R intervals include zero; 2023-25 show no advantage; partial
  2026 is half of recent net. The gap sits in entries *below* the line, not breaks.
- 1,323 signals re-derived on raw highs (no mirror): 0 mismatches; no look-ahead.
  Next: a separate protocol for a full MT5 filter run, with the user.

## 2026-10-04: Q16 concentration audit of Q15

- Committed Q15 as `d47c00a`. User chose a stand-alone, candidate-only EA next
  (whole frozen group primary, entry-below-line a label), after a Q13-style audit.
- [Q16](setups/trendlines/downtrend-breakout-long/q16-resistance-concentration/RESULTS.md): 1,105 trades on 887 lines (max 5
  per line), 439 weeks; every year/week deletion keeps both differences positive;
  trimming leaves +0.10/+0.05R. Week-bootstrap mean R just includes zero. Top 10-20
  winners removed one-sidedly erase it. Unlike Q13, not concentrated.

## 2026-10-04: Q17 stand-alone EA built, draft protocol

- Committed Q16 as `14c0007`. [Q17 draft](setups/trendlines/downtrend-breakout-long/q17-standalone/PROTOCOL.md): baseline research EA +
  `mt5/experts/resistance_gate.mqh`; non-candidates rejected like a MaxRedRun rejection.
- Compiled 0/0. Classify-only MT5 run (no orders) reproduces Q15 on all 52,070 signals:
  0 group mismatches, 4,580/4,580 candidates, identical anchors. Trading run awaits freeze.

## 2026-10-04: Q17 stand-alone run, falling resistance does not survive

- Froze Q17 (`a30fe42`) and ran the candidate-only EA (27 s). [Results](setups/trendlines/downtrend-breakout-long/q17-standalone/RESULTS.md):
  669/1,001 trades, PF 1.242/1.238, mean R +0.039/+0.050 vs baseline -0.004/+0.060; 4/11 years.
  Fails the frozen rule. No filter, sizing or stand-alone strategy.
- Shared trades identical to the baseline (405/678), so execution is not the cause: the
  264/323 freed trades (taken while the baseline was busy) are break-even and dilute Q15's edge.

## 2026-10-04: Q18 horizontal breakout, draft protocol

- Committed Q17 as `64a6193`. User asked about horizontal breakouts; chose (a) fill = break as
  primary. [Draft](setups/horizontal/resistance-breakout-long/q18-breakout/PROTOCOL.md): Q11 machinery mirrored to swing highs; stage 1 Q11
  gate, stage 2 stand-alone EA with the Q17 rule; stopping rule for level/line research.
- Counts only: ~16.5% of signals are breakout tests in both periods; 42% have entry at/above L.
  Charts led to renaming the broken group (it also holds falls back through old levels).

## 2026-10-04: Q18 horizontal breakout passes both stages

- Froze Q18 (`4de937a`). Stage 1: candidates PF 1.198/1.192 vs 1.093/1.095, mean R +0.049/+0.121
  vs -0.012/+0.051, 8/11 years; sensitivities agree; raw-high re-derivation 0 mismatches.
- Stage 2: MQL5 level gate matched stage 1 on all 52,070 signals, then traded alone:
  1,083/1,685 trades, PF 1.164/1.204, mean R +0.062/+0.110 vs baseline -0.004/+0.060, 8/11
  years; freed trades hold up (unlike Q17). [Results](setups/horizontal/resistance-breakout-long/q18-breakout/RESULTS.md).
- Caveats: 2016-19 weak, 2010-15 negative, OHLC only. Nothing adopted; next is the user's call.

## 2026-10-05: breakout EA for manual runs, RiskReward fix, Q19 audit

- Saved the exact Q18 stage-2 EA as `mt5/experts/RR_r_MFE_buy-stop-entry_breakout.cs` (one file, tested
  defaults); a defaults-only run reproduces stage 2 trade by trade. User found RiskReward had no effect:
  the research parent took its target from BullRR/BearRR. Fixed in the .cs (RR 1 unchanged, RR 2 differs).
- [Q19](setups/horizontal/resistance-breakout-long/q19-breakout-concentration/RESULTS.md): breakout trades spread over ~2,250 levels / 524 weeks;
  every year/week deletion keeps the advantage; trimming shrinks it (half earlier). Paired difference vs
  RTL +0.066/+0.050R, week intervals just include zero per period, exclude pooled. Not concentrated.

## 2026-10-05: Q20 trendline buy-limit, draft protocol

- User proposed resting a buy limit on the rising (Q14) line, any candle colour; stop chosen 0.5 x ATR below.
  [Draft](setups/trendlines/uptrend-bounce-long/q20-trendline-limit/PROTOCOL.md): lines re-evaluated each M30 open, order re-priced per bar,
  one trade per departure episode, baseline 1R bar-close exit. Decision control C1: same bars, random-distance limit.
- Sensitivities: trade-through fill (1 tick below), stops 0.25 / 1.0 x A. Frozen as drafted, nothing run.

## 2026-10-05: Q20 frozen, classify-only run verified

- Froze Q20 as drafted (`4c86411`). Built `trendline_limit.py` / `trendline_limit.mqh`; the classify-only EA run
  (no orders) matches Python on all 184,888 eligible bars: 0 mismatches (after one pre-outcome fix for the first
  day of history). [Verification](setups/trendlines/uptrend-bounce-long/q20-trendline-limit/PROTOCOL.md#pre-trade-verification-done-2026-10-05-no-outcomes).
- Counts only: orders on ~56% of bars, ~9% of those can fill; tester spread means a 1-tick bid trade-through
  is already needed; cost ~0.13R in 2016-19. SVG charts of the per-bar order steps added.

## 2026-10-05: Q20 trading runs, the trendline buy limit fails

- Built the trading modes (primary, C1, C2; trade-through and stop 0.25/1.0 x A) and the C1 delta table; 10 MT5 runs
  (classify repeat byte-identical). Every run replayed bar by bar in Python: 0 mismatches; fills and ledgers audited.
- [Results](setups/trendlines/uptrend-bounce-long/q20-trendline-limit/RESULTS.md): PF 0.773/0.969, mean R -0.238/-0.023; fails PF > 1 and mean R > 0
  in both periods before the control matters; 2/9 years beat C1. 45% of trades stop out in the fill bar.
- Caveat on the frozen control: one global episode, so C1 placed no order in 2022 (price never closed 1 x A above the
  last fill). Fill-bar colour/depth labels are outcomes, not filters.

## 2026-10-06: Q21 trendline breakdown short, protocol frozen

- User proposed shorting the break of the Q14 rising lines: a red M30 candle closing below a live line, sell stop at
  its low, stop at its high, next bar only, 1R bar-close exit. First short-side study (mirror of GG, not of RTL).
- [Protocol](setups/trendlines/uptrend-breakdown/q21-breakdown-short/PROTOCOL.md) frozen before any count: one signal per line (first close below
  after departure spends it); decision control C1 = any red bar in the same armed-line regime; S1 = close > D below.

## 2026-10-06: Q21 classify-only runs verified

- Built `trendline_breakdown.py` / `.mqh`; classify-only EA (primary and S1) matches Python on all 184,888 eligible
  bars, 0 mismatches. [Verification](setups/trendlines/uptrend-breakdown/q21-breakdown-short/PROTOCOL.md#pre-trade-verification-done-2026-10-06-no-outcomes).
- Pre-outcome fix: "live" was judged from scratch each bar, so a growing A revived 52 / 202 already-broken lines.
  Breaks are now recorded on every bar and stay spent (one signal per line, as the protocol says).
- Counts only: ~950 / ~1,570 orders (2016-19 / 2020-26); R ~1.7 x A, cost ~0.04R / 0.01R. PC hung once on a
  verifier memory bug (per-bar copies of the spent set), fixed.

## 2026-10-06: Q21 trading runs, the breakdown short fails

- Built the short side into the research EA (direction flag, mirrored bar-close exit, direction-aware ledger) plus
  primary / S1 / C1 / C2 modes; classify regression byte-identical; 4 runs replayed against the verified log, 0 mismatches.
- [Results](setups/trendlines/uptrend-breakdown/q21-breakdown-short/RESULTS.md): PF 0.893/0.916, mean R -0.081/-0.025; gross negative before costs;
  better than C1 (any red bar in the regime) in mean R but 6/11 years, interval includes zero. No label works in both periods.

## 2026-10-06: Q21 exploratory 2R target

- User asked for a 2R target; plan fixed and committed before running (exploratory, same rule, C1 at 2R).
  [Result](setups/trendlines/uptrend-breakdown/q21-breakdown-short/RESULTS.md#2r-result-2026-10-06-also-fails-no-better-than-1r): PF 0.916/0.891,
  mean R -0.050/-0.041, gross negative; only 18-19% reach 2R. Descriptive regime split: red-candle shorts lose in
  bear regimes too.

## 2026-10-06: Q22 protocol frozen (RTL longs after a rising-line break)

- After Q21, user chose to use the break on the long side. Prior evidence (Q14 broken-line contact, Q21 no follow-through)
  points to "better" rather than "worse", so the user chose a two-sided gate: skip filter if worse, failed-breakdown long if better.
- [Protocol](setups/trendlines/uptrend-breakdown/q22-breakdown-rtl/PROTOCOL.md): group A = red signal candle breaks a live line, B = break in the 10 bars
  before; Q10 census attribution, no new MT5 run; sensitivity S1. Future separate study noted: Q18-mirror swing-low breakdown short.

## 2026-10-06: Q22 results, no gate passes

- [Results](setups/trendlines/uptrend-breakdown/q22-breakdown-rtl/RESULTS.md): against the prior evidence, RTL buys on the red breakdown candle are worse
  than every other signal in both periods (PF 1.010/0.831), 7/11 years, 2020-26 interval excludes zero; the skip-filter gate
  fails only on S1. 10-bar post-break group: no difference. Break events = verified Q21 log on 170,256 bars, 0 mismatches.

## 2026-10-06: Q23 protocol frozen (Q18 mirror short)

- User asked for the short mirror of Q18 with the same level rules. [Protocol](setups/horizontal/support-breakdown-short/q23-support-breakdown/PROTOCOL.md):
  green signal, sell stop at its low at an intact swing-low level approached from above; frozen Q11 classifier as is.
- No short census exists, so stage 0 is a new MT5 run of the short mirror baseline (green run 1-3, mirrored exit).

## 2026-10-07: Q23 results, the Q18 mirror short fails stage 1

- Stage 0 MT5 run of the short mirror baseline (green candle, sell stop at its low): 24,111 trades, all checks pass;
  it loses in every period (PF 0.750/0.916/0.974). Stage 1 with the frozen Q11 classifier as is (1,440 independent
  re-derivations, 0 mismatches): candidate PF 0.992/1.038, better than the rest 7/11 years, N = 3 disagrees.
- [Results](setups/horizontal/support-breakdown-short/q23-support-breakdown/RESULTS.md): fails; no stand-alone run; stopping rule ends short-side level research.

## 2026-10-07: Q24 trade-result streaks

- [Q24](baseline/q24-trade-streaks/RESULTS.md): 14,968 current RTL trades; within-session and cross-session streaks, next-trade R/win rates, week intervals and 2,000 month/day shuffles. No predictive gate passes; five daily wins have only 2/13 next trades.
- Session stops after 3–5 losses reduce DD but help dollars in only 5–6/11 years; no rule adopted. Seven tests and independent replay of every state/20 policies pass, zero mismatches.

## 2026-10-07: Q25 protocol frozen (buy the reclaim of a broken swing-low level)

- After the Q23 charts, user proposed going long off the same levels: buy stop at the level after a red candle breaks
  and closes below it, stop at that candle's low. User set a 3-bar order life and a 0.25 x ATR minimum risk (skips reported).
- [Protocol](setups/horizontal/support-reclaim-long/q25-support-reclaim/PROTOCOL.md): decision control C1 = same candles with the RTL entry (buy stop at the high).

## 2026-10-07: Q25 classify-only runs verified

- Built `support_reclaim.py` / `.mqh` on the Q11 level functions; classify-only EA (primary and S1) matches Python on all
  184,888 eligible bars, 0 mismatches, first time. [Verification](setups/horizontal/support-reclaim-long/q25-support-reclaim/PROTOCOL.md#pre-trade-verification-done-2026-10-07-no-outcomes).
- Counts only: 1,094 / 1,828 orders (2016-19 / 2020-26); min-risk skips 6-8% of breakdowns (none under S1); cost ~0.06R / 0.02R.

## 2026-10-07: Q25 trading runs, the reclaim buy stop fails

- Trading build (3-bar life, tick-level cancel on a touch of the candle low, C1 at the candle high); classify regression
  byte-identical; 4 runs replayed (0 mismatches) and every order's life replayed on M1 data (0 unexplained).
- Execution fact: intrabar spread is 0.01 (source file), so buy stops fill only when the bid reaches them.
- [Results](setups/horizontal/support-reclaim-long/q25-support-reclaim/RESULTS.md): PF 1.042/1.063, mean R -0.073/-0.051, fails mean R > 0 and C1 in 2020-26;
  5/11 years. Small-risk trades drive the losses; risk >= 1 x ATR positive in both periods (post hoc, not a lead).

## 2026-10-07: Q25 follow-up without cancellation on the low

- User: taking out the signal candle's low does not invalidate the setup (cancel-on-touch was my addition). Plan fixed and
  committed first (exploratory); same EA with CancelOnLow = false; all runs verified incl. M1 order-life replay.
- [Result](setups/horizontal/support-reclaim-long/q25-support-reclaim/RESULTS.md#no-cancellation-result-2026-10-07-also-fails-the-added-trades-are-mixed):
  fails (PF 0.964/1.059, R -0.113/-0.006, below C1). Q25 trades reappear unchanged; the added trades are mixed
  (PF 0.855 / 1.052). Q25 closed.

## 2026-10-07: long + short baselines merged (descriptive)

- User asked whether the Q23 short mirror baseline (green candle, sell stop at its low) smooths the RTL long
  baseline. Both runs have identical tester settings (2010-06 to 2026-07, 1R, run cap 3); ledgers summed by exit day,
  $1.05 costs. [Script](../python/merge_long_short.py), [chart](figures/long_short_equity.png).
- No: daily correlation -0.39, but shorts lose in 13/17 years, including the long's losing years 2010-14 and 2016.
  Short P&L is positive in only 7/32 losing long quarters. Net $37,439 -> $8,009, max DD $8,186 -> $24,617.
  The one hedge year is 2022 (+$9,620), given back in 2023 (-$12,206). Merging also assumes a hedging account:
  14,916/23,427 long trades overlap a short in time.

## 2026-10-07: docs reorganised by setup type

- At the user's request (hand sketch of setups, [photo](reference/setup_map_sketch.jpg)), docs/ now has one folder per
  setup under `setups/horizontal/` and `setups/trendlines/`, one subfolder per study (PROTOCOL.md, RESULTS.md, img/),
  `baseline/` for the RTL strategy studies, `reference/`, and placeholders for untested setups. Map: [README](README.md).
- 80 files moved with git mv; every relative link rewritten and checked; doc paths in python/ updated
  (old -> new in [moved_files.json](reference/moved_files.json)). Support reclaim renumbered Q24 -> Q25 (trade streaks
  already had Q24). Protocol hash checks now accept the recorded version from git history (`protocol_matches`).

## 2026-10-08: ES 1-minute data for unseen-instrument tests

- User downloaded ES (Databento, 2010-06 → 2026-10-06, two CSVs). Both files pass every check and join without
  gap or overlap. Built `MT5_ES_continuous_2010-2026_ohlcv-1m.csv` with the NQ rules (script generalised to
  `python/build_continuous.py`; NQ output reproduced byte for byte). Details: [DATA_BUILD.md](reference/DATA_BUILD.md#es-build-2026-10-08).
- The old ES conversion (`MT5_v_converted.csv`) has calendar-spread prices on 3 days (2017-03-13, 2017-12-11,
  2019-06-17). Next: user imports the new file as an MT5 custom symbol.

## 2026-10-08: RTL baseline on MES (unseen instrument)

- User created `MEScontDTBNT20102026` and asked for the baseline on it, compared with MNQ. Same EA (runband, RR 1,
  cap 3) and tester settings; the MNQ rerun reproduces the existing baseline ledger exactly.
  [Results](baseline/mes-unseen-instrument/RESULTS.md).
- **No edge on MES even before costs:** mean R −0.039 / +0.002 (2016–19 / 2020–26) vs MNQ +0.093 / +0.085, intervals
  apart; win rate 2–4 points lower; net loss in 15/17 years. The MNQ edge does not transfer to ES.
- Found two ES source-data holes (2020-02-28, 2020-06-30 stop mid-session); noted in DATA_BUILD. Negligible here.

## 2026-10-08: signal colour (GG) and a no-pattern control

- Question: is the edge the red candle, or just being long NQ? User suggested GG (buy over green). One EA, `SignalMode`
  red / green / any / market-buy control. [Results](baseline/signal-colour/RESULTS.md).
- Not drift: the control earns +0.011 / +0.009 R before costs (intervals include 0). Green ≈ red (+0.073 / +0.066 vs
  +0.093 / +0.085 R, overlapping). The edge is the buy stop over a previous M30 high. RTL + GG = ~2x net and ~2x DD
  (corr +0.62). New EA `mt5/experts/GG_r_MFE_buy-stop-entry_runband.cs` (RTL with the colour flipped, verified).
- Same control on MES (user request): the buy-stop gain over the plain long is there too (+0.03 / +0.04 / +0.04 R,
  intervals above 0, ~half of NQ), but the MES plain long loses before costs (−0.14 / −0.08 / −0.04 R; NQ ≈ 0).
  So RTL works where the plain long breaks even. [Results](baseline/signal-colour/RESULTS.md#mes-same-control-2026-10-08).
- Why ES differs (user question), first check by candle size in ticks: candles under 16 ticks lose on both, and ES has
  34% such trades vs NQ 5%, so granularity explains part. But at equal tick sizes NQ still earns more, so it is not
  the whole answer. [Table](baseline/signal-colour/RESULTS.md#candle-size-in-ticks-exploratory-2026-10-08).

## 2026-10-08: why ES differs from NQ (path measures + coarsened NQ)

- From the 1-minute data, no EA: after price touches the previous M30 high, NQ follows through and ES falls back.
  NQ rounded to an ES-like grid (`build_coarse_nq.py`) loses half (2016–26) to all (2010–15) of that difference, so
  tick granularity is the main cause; the rest sits in tiny ES candles. ES is not generally more mean-reverting at M30.
  [Results](baseline/nq-vs-es/RESULTS.md). Next: user imports the coarse file as `MNQcoarseDTBNT20102026` for MT5 runs.
- MT5 on the imported coarse symbol: RTL gross R falls to −0.123 / +0.020 / +0.041 (NQ +0.005 / +0.093 / +0.085; ES −0.118 /
  −0.039 / +0.002). The buy-stop gain goes; the plain long stays ~0 (ES's plain long loses, which coarsening doesn't
  reproduce). The edge needs candles spanning many ticks.

## 2026-10-09: NQ fixed-grid resolution experiment

- All 30 runs: RTL minus control declines across every grid/origin; 2020–26 +0.078 → +0.004 R. [Results](baseline/granularity/RESULTS.md).
- Recovered 2,321 omitted control trades from tester reports; all totals reconcile. Resolution sensitivity supported; no filter adopted, ES path attribution remains open.

## 2026-10-09: review follow-ups (audit, wording, steps table)

- Same ledger audit on the 2026-10-08 runs ([audit_signal_colour_ledgers.py](../python/audit_signal_colour_ledgers.py)):
  buy-stop runs missed nothing; controls missed 72 (MNQ), 127 (MES) and 76 (coarse NQ) fast stops, plus 2 MES rows logged
  with the next trade's risk (fallback flatten + new market entry in one OnTick, on ES flatten-gap days; new opt-in
  `fix_risk` in the audit takes the order's risk). Control means move ≤ 0.005 R; signal-colour and nq-vs-es docs updated.
- nq-vs-es: dropped the "~30 ticks" requirement; the granularity curve shows a gradual decline, not a cutoff.
- Granularity: added a [steps-per-candle table](baseline/granularity/RESULTS.md#steps-per-candle-across-periods). NQ periods line
  up on one curve by steps per candle; 2010–15's weak edge looks mostly like resolution. ES's buy-stop gain (+0.04 at 24
  steps) fits the curve, so its plain long, not the breakout, is what fails.

## 2026-10-09: complete NQ / coarse NQ / ES path experiment

- Six unchanged-strategy runs reproduce 180,130 complete paths. Recent broad effective-step matching finds weaker ES reach/stop-first paths but similar close retention after +1R; [results](baseline/path-interaction/RESULTS.md).
- Three-instrument overlap retains only 20-33% of recent trades; native-tick sensitivity changes the population and several conclusions. No rule adopted.
- Review note added to the [results](baseline/path-interaction/RESULTS.md#interpretation-note-added-2026-10-09-after-review): ES doesn't lose
  at the bar-close exit (touch retention equal in 2020–26); it reaches +1R a bit less and extends less. By size bin, ES's plain-long gap vs
  coarse NQ sits mostly under ~24 steps (2020–26: +0.32 / +0.07 / +0.10 R under 8 / 8–16 / 16–24 steps, ≤ +0.04 above). Hypothesis:
  real tick noise near tight stops, which rounding can't reproduce. ES line closed; next is the MNQ forward test with slippage and
  candle size logged in ticks.

## 2026-10-10: break-even stop after +1R

- User asked: baseline unchanged, but move the stop to the entry price once price reaches +1R (bar-close exit kept).
  Protocol and rule fixed first (exploratory, one trigger level). EA = baseline + `BreakevenAtR` via text edits; the
  control is byte-identical to the baseline ledger. [Results](baseline/breakeven-stop/RESULTS.md).
- **Rejected:** net $6,485 → $5,404 / $37,981 → $33,727 (2016–19 / 2020–26), average net R lower in both, 3/11 years
  better; differences within noise; DD 5–11% lower. Half of all trades touch +1R and a third of those come back to
  entry; in the baseline those are worth about zero (60% stop out, 39% recover to about +1.6R), so cutting them gains nothing.

## 2026-10-10: baseline trade paths (what price does between entry and exit)

- User liked the break-even breakdown and asked for the same view of the pure baseline. Baseline EA + passive tick log
  (ledger byte-identical, 8.4M quotes); paths reproduce MFE/MAE on every trade and the break-even run's cut trades.
  [Report](baseline/trade-paths/RESULTS.md), descriptive only.
- Per 100 trades (2016–26): 50 never touch +1R (44 stop, 6 closed at session end, which is where that group's small
  profits come from); 33 touch and never come back to entry (all win); 16 come back (10 stop, 6 win). 45% of losers
  had been above +0.5R; 60% of winners below −0.25R. Holding is slightly positive at every level and the path so far
  barely matters: no place to cut or bank early.

## 2026-10-11: ES minimum 50-tick candle width, complete EA test

- Built-in range filter tested at one frozen threshold: 12.5 price points = 50 ticks = MinCandleRange 1250 quote points.
  Four complete RTL/control reruns; 69,422 paths audited and both baselines reproduce earlier runs. [Results](baseline/es-minimum-width/RESULTS.md).
- Recent RTL remains negative: gross +0.0018 -> -0.0207 R, net -0.0418 -> -0.0322 R; fewer trades save costs. Earlier
  positive result has only 91 trades. No adoption. Earlier coarsening claims are qualified: grid sensitivity does not
  establish that fewer candle ticks cause ES's weakness; the current [status](STATUS.md) reflects this distinction.

## 2026-10-11: MT5 research EA folders

- Moved nine baseline EAs (including RTL_width) to CodexBaselineResearch and support-reclaim to CodexLevelResearch;
  four actual trendline EAs remain. All source/binary hashes match; other research folder names checked. [Catalog](reference/MT5_RESEARCH_EAS.md).
- Shared runner routes installation and launch paths by EA purpose, preserving recorded INIs and trading inputs.
  Six retained terminal/tester paths updated; exact prior runner and reversible file backups saved.

## 2026-10-13: GG run cap and the combined RTL + GG equity curve

- User's catch: `MaxRedRun = 3` was chosen for RTL only, but the 2026-10-08 GG figures used it too. Fixed both ways:
  compared the two without the cap, and ran the RTL train/test rule on green (caps off, 1–7; 8 MT5 runs; cap 3 and off
  reproduce the earlier ledgers). [Results](baseline/signal-colour/RESULTS.md#gg-run-cap-and-the-combined-equity-curve-2026-10-13).
- **No cap passes for GG; GG runs with no cap.** Train (2016–19) gross PF is flat, 1.128–1.152; the rule picks cap 5,
  which is worse than off on 2020–26 (net PF 1.082 vs 1.088, DD 5,632 vs 5,316, net $36.2k vs $39.2k). 76% of GG
  trades follow a single green candle, so the cap has little to remove.
- Without the cap red and green earn about the same (2020–26: $38.9k vs $39.2k). RTL cap 3 + GG no cap, 2020–26:
  $77.2k net, $8.2k DD, daily correlation +0.62: still twice the size, not diversification.
  First chart of the combined curve: [rtl_gg_equity.png](figures/rtl_gg_equity.png).

## 2026-10-13: MaxRedRun on the test extended to 2026-10-01

- User reran cap 3 and off by hand to the end of the data and saw cap 3 behind. The original test used the same
  symbol but stopped at 2026-07-14; the data runs to 2026-10-01, so 58 trading days were unused. Reran off / cap 1 /
  cap 3 to the end (earlier trades reproduce the original ledgers; totals match the user's runs).
  [Results](baseline/maxredrun/RESULTS.md#extended-test-to-2026-10-01-2026-10-13).
- **Cap 3 no longer passes:** drawdown 5,980 vs 5,781 for off, net $36.3k vs $38.5k, net PF 1.097 vs 1.091. Cap 1
  still passes (PF 1.125, DD 4,036) at −23% profit. The new slice alone decides nothing (−$1,303, interval −3,339 to +687).
- Cap 3 helped in 2020–23 and cost money in 2024–26. Per trade it still adds +0.012 R; the dollar loss comes from
  long-red-run trades that won on large candles in 2025–26.
- **User decided: drop the cap. Baseline is now `MaxRedRun = 0`.** Earlier studies used cap 3 and are not rerun.

## 2026-10-13: is RTL + GG smoother than one alone?

- User's question. Compared at equal size (half of each vs one alone), no cap, 2020–26:
  [results](baseline/signal-colour/RESULTS.md#is-the-combined-curve-smoother-2026-10-13).
- **Slightly:** daily swings 9% smaller (what a +0.65 correlation gives), worst month $2.2k vs $3.6k / $2.9k,
  deepest drawdown $4.6k vs $5.8k / $4.9k. Drawdowns come at the same times, time below a high and winning days
  are no better, 2016–19 shows nothing, and the gain is inside the noise.
- GG is in a trade 71% of the time RTL is, so running both in one account means two contracts most of the time.
  Across several one-contract accounts the mix is free: RTL on half, GG on half gives the equal-size result for
  the total, though each account keeps its own strategy's full drawdown.
- User's point on blocked entries (exploratory): about half of each strategy's trades are entered while the other
  is already in a trade, the ones a single position would skip. They are at least as good as the rest: GG +0.099 R
  vs +0.044 R (2020–26, difference above zero, 7/7 years), RTL +0.085 vs +0.057 (inside the noise). Open idea, not
  tested: a second account that takes the red signals the first RTL account has to skip.

*Add a dated section after each working session: the question, the answer, and a link to the
study doc. Keep each step to one or two lines.*

## 2026-10-15: H1 versus M30 baselines, RTL and GG

- Eight matched MT5 runs at RR 0.5 and 1, no MaxRedRun cap, same MNQ data through 2026-10-01 and $1.05 costs.
- H1 research copies check session flattening on ticks because H1 skips the 23:30 chart-bar cutoff. Signals and targets stay hourly. M30 execution is unchanged; both existing RR 1 ledgers reproduce exactly.
- Recent H1 has 44–47% fewer trades. RR 0.5 adds $7.0k RTL / $6.4k GG against M30, with DD +10% / +42%. RR 1 loses $10.5k / $19.7k; DD -30% / +50%. Earlier H1 has higher net and lower DD in all four comparisons. No baseline change.
- All eight ledgers reconcile to MT5; no overnight or late-session exits. [Report](baseline/timeframe-h1/RESULTS.md); generated evidence in `Reports/timeframe_baseline_20261015/`.

## 2026-10-21: MT5 backtest versus prop fills tool

- `python/compare_mt5_nt8.py` pairs MT5 tester trades (HTML report) with the prop round trips read from NT8's own database, and reports entry/exit slippage and the per-trade difference in points, $ and R. Output goes next to the report (`Reports/` is not tracked).
- Clocks: AMP's live `MNQZ26` server time is UTC (tester fills land on the same second as the prop fills); NT8 stores fills in UTC. The research symbols use the CT+8 clock instead, so session-time inputs mean different hours on `MNQZ26`.
- `ServerClock` input added to both runband EAs (RTL and GG). Auto (default): custom symbols keep the session clock, broker symbols such as `MNQZ26` are read as UTC and shifted +2 h / +3 h (US DST) before trade-window, flatten and early-close checks. Research ledgers reproduce exactly (RTL 25,833 / GG 26,505 trades, M30 RR 1); on `MNQZ26` both now flatten at 20:30 UTC instead of holding through the daily halt. Evidence in `Reports/server_clock_20261021/`.
- MT5 tester trap: an input missing from an INI takes the value the tester last used, not the EA default. Auto keeps old INIs safe for this input.

## 2026-10-22: Weekly MT5 versus prop fills check

- `python/weekly_mt5_nt8.py` (live trading now runs on a separate PC): copies the trading PC's NT8 database from a shared folder, backtests the past week's RTL and GG on the front MNQ contract (real ticks, every EA input written into the INI), runs `compare_mt5_nt8.py` and appends one line per strategy and week to `Reports/weekly_fills/summary.csv`. Defaults are the research baseline; `--rtl-set` / `--gg-set` take the live inputs from MT5 .set files.

## 2026-10-23: Four baselines on YM (Dow)

- User downloaded Databento `YM.FUT` 1-minute data (2010-06 → 2026-10-21) and asked how RTL, GG, RTL-short and
  GG-short do on it. Built with the NQ/ES rules ([data build](reference/DATA_BUILD.md#ym-build-2026-10-23)); input
  checks clean; YM-only holes on 2020-02-27/28 and 2020-03-16.
- New `python/import_custom_symbol.py` creates the MT5 custom symbol itself and verifies every year against the CSV:
  `MYMcontDTBNT20102026` ($0.50/pt). The old ES symbol had lost its bars in MT5, so ES was re-imported as
  `MEScontDTBNT20102026_2`.
- 12 MT5 runs (4 EAs × NQ/ES/YM, same settings; shorts = the unfiltered short controls). NQ ledgers reproduce exactly.
- Answer: longs keep a small gross edge on YM (RTL +0.036 / +0.056 / +0.014 R; NQ +0.006 / +0.081 / +0.072), but
  it fades after 2020 and costs (0.06 R on MYM) turn it into a loss: 2020–26 RTL −$2.5k, GG −$5.7k. Both shorts lose
  on all three instruments. YM does not confirm NQ. [Results](baseline/ym-unseen-instrument/RESULTS.md).
- Follow-up: plain-long market-buy control on NQ, ES and YM, ledgers audited against the MT5 reports (72–128 fast
  stops recovered per control; NQ control reproduces 2026-10-08). The buy-stop gain transfers: YM +0.080 / +0.057 /
  +0.032 R over a plain long (NQ +0.041 / +0.072 / +0.064, ES +0.029 / +0.042 / +0.035), all intervals above zero.
  YM's plain long is slightly negative. Recent YM weakness is mostly a smaller gain, about zero in 2025–26.
  [Control section](baseline/ym-unseen-instrument/RESULTS.md#plain-long-control-buy-stop-gain-versus-background).
- User ran RTL on MYM by hand at M15/M30/H1/H2 (H1 best, +$23.5k gross) and asked whether YM would do better with NQ's
  candle resolution. MYM and MNQ both pay $0.50 per tick, so commission in R depends only on ticks per candle; YM's M30
  candles span half NQ's ticks. But the gross edge does not grow with ticks above ~20, and at equal ticks YM still
  trails NQ: more resolution would fix costs, not the edge. RTL H1 with the correct 23:30 cutoff (`RTL_timeframe`; the
  hand run held some trades overnight, ~$3.1k of its gross) beats M30 on YM in every period: 2020–26 net +$6.1k PF 1.048,
  all years +$5.4k, 6/17 years positive. [Section](baseline/ym-unseen-instrument/RESULTS.md#ticks-per-candle-and-h1).
- Same experiments on RTY (Russell 2000, user's Databento download). CME RTY starts 2017-07, so windows are 2018–19
  and 2020–26 on all four instruments. RTY looks like YM: RTL gross +0.019 / +0.025 R, net 2020–26 −$3.5k; GG −$11.2k;
  shorts lose; buy-stop gain +0.050 / +0.040 R over a plain long that loses a little; H1 2020–26 +$3.1k (PF 1.029).
  Across the four, the buy-stop gain is about +0.04 R except NQ (+0.07), and only NQ's plain long is not negative.
  [Results](baseline/rty-unseen-instrument/RESULTS.md).
- Tooling: today's MT5 tester log reached 4.3 GB and `run_mt5_job.trim_log` ran out of memory; it now streams the log
  and writes only the kept lines. The log was moved to `I:\MT5_old_logs\Tester_logs_moved_20261023\` (drive C: was
  down to 0.4 GB free).
- User idea: if the buy stop is the edge, would a tighter stop help? Exploratory estimate from the ledgers' worst
  excursion (`python/estimate_tight_stop.py`; stop at k x candle, exit unchanged at +1 original R). At one contract a
  tighter stop always earns fewer dollars on NQ 2020–26 ($38.4k at k=1, $28.5k at 0.75, $18.7k at 0.5) because it
  stops out winners (35% of them at k=0.5). Per dollar risked it helps NQ 2020–26 but hurts NQ 2016–19 and YM in both
  periods; no consistent gain. Exiting faster was already covered by the trade-path, first-touch, fixed-TP, trailing
  and break-even studies (holding on was worth more at every level). Not tested: a tighter stop with the target scaled
  to the new risk (needs an MT5 run).
- MT5 test of the tighter stop with the target scaled to it (`RTL_stopfrac`, k = 0.75 / 0.5, NQ and YM; k = 1
  reproduces the baseline): rejected. Net R per dollar risked is worse in 16–17 of 17 years on both instruments; NQ
  2020–26 at one contract $38.4k → $19.3k / $13.7k. Gross R the same or lower, more stop-outs, higher cost per R.
  [Results](baseline/stop-fraction/RESULTS.md).



## 2026-10-23: RTL unfavorable-period plan and first six-group study

- Saved the user's [plan](baseline/rtl-market-regimes/PLAN.md), RTL only; froze daily trend x trailing volatility definitions before results. Steps 1-5 complete.
- All six primary groups earn positive net dollars in both eras. No repeatably losing group qualifies; four groups lack enough independent weeks. Mean planned one-contract risk $21.72 -> $78.95 and commission/R 0.095 -> 0.024 clarify the cost/risk distinction. [Results](baseline/rtl-market-regimes/RESULTS.md).
- Reconciled 25,833 source trades and 16,668 primary trades; excluded one forced Oct1 end-of-test liquidation. Independent minute/HTML/feature/summary/bootstrap/gate checks pass; 16 tests pass. No strategy change; filter and full-replay stages not triggered.

## 2026-10-24: RTL daily structure and M30 overlap/wick follow-up

- Completed the user's four-point [plan follow-up](baseline/rtl-market-regimes/PLAN.md#price-structure-follow-up-2026-10-24), including the M30 screenshot hypothesis. Frozen pre-2016 price cutoffs, daily/M30 twenty-bar efficiency and overlap, ten/forty-bar sensitivities, persistent wick diagnostics. [Protocol](baseline/rtl-price-structure/PROTOCOL.md), [results](baseline/rtl-price-structure/RESULTS.md).
- M30 low-efficiency/high-overlap earns $1,070.60 / $9,089.30 in early/recent eras; high-overlap/high-wick earns $1,134.75 / $10,900.20. Skipping them removes positive net dollars and raises recent closed-trade drawdown. Twenty-day structure is weaker (-$19.80 / +$1,213.75); omission retains 97% of recent profit and reduces daily DD 14%, but fixed sensitivities and placement controls do not establish a reliable gate. No filter adopted.
- Independently rebuilt every OHLC bar from 5,511,965 minutes; reconciled 25,833 source and 16,668 study trades, six feature panels, 584 outcome/coverage rows, 20 bootstrap intervals, 24 omission rows and all 16,000 placement draws. Twelve focused tests pass. Source and frozen-protocol hashes unchanged.
- Omission remains a ledger diagnostic, not a full EA replay; no live settings changed. The screenshot's October 22-23 candles are beyond the saved source endpoint. A rolling mean wick threshold does not exhaust every extreme visual pattern, and actual failed breakouts were not measured.

## 2026-10-24: Where RTL profits occur within flagged episodes

- Completed the authorized [profit-location plan](baseline/rtl-market-regimes/PLAN.md#profit-location-within-flagged-episodes-2026-10-24) under a separately frozen [protocol](baseline/rtl-price-structure/EPISODE_PROTOCOL.md). Preserved all four prior flags, 20-bar primary and 10/40 sensitivity windows. [Results](baseline/rtl-price-structure/EPISODE_RESULTS.md).
- Recent broad M30 wick/overlap at 20 bars: 1,334 contained trade envelopes net -$26,777.20; 732 upper excursions +$37,677.40; all 2,066 +$10,900.20. The same contained-negative/upper-positive signs hold across all 18 M30 flag/window/era cells. Future excursion is partly linked mechanically to the 1R profit objective, not a predictive entry condition.
- 95% of recent broad-wick winning dollars enter within the original episode. Trades exiting after original clearance supply the aggregate net profit, but upper-excursion trades exiting before clearance also earn +$15,713.55. Hindsight early/late phases suggest transition timing; causal age does not give a consistent fixed wait. No gate adopted.
- Independently verified 23,569 overlapping attribution rows from 16,668 eligible trades, 68,203 full-history episodes, 47,663 era-episode rows, all 678 summaries and 24 era reconciliations; 16 focused boundary/causality tests pass. Saved report tables, plot, audit and provenance in `Reports/rtl_flagged_episodes_20261024`.
- Saved MA slope agreement as a separate untested proposal. SMA one-bar slope equals the horizon price change divided by length; a dense step-5 grid overweights slow horizons. Future work should distinguish up/down/mixed and transition costs before choosing a filter. No MA sweep, EA change or delayed-entry replay performed here.

## 2026-10-24: Unflagged control for the episode path split

- Review of the episode study: the "contained loses, upper excursion wins" split is mostly what any long 1R trade looks like. Added a post-hoc control ([section 5](baseline/rtl-price-structure/EPISODE_RESULTS.md#5-control-added-after-results-unflagged-trades), `python/control_rtl_flagged_paths.py`): unflagged trades lose when contained (-0.15 to -0.44 R) and win above the range (+0.65 to +0.85 R) in all 18 M30 combinations. Flagged rows reconcile exactly to the verified attribution.
- Softened the timing reading in the results summary and STATUS: a winning move tends to clear the flag itself, so after-clearance exits and late-in-hindsight phases are expected to look good even if the flag has no effect. Causal episode age does not repeat; no timing rule is supported. Episodes mostly last 1-2 bars, so any future regime flag needs hysteresis or a minimum duration.

## 2026-10-24: RTL downtrend crystal ball

- User's idea: a perfect-foresight downtrend detector, then the same signals made late, to put a ceiling on any downtrend filter. Sizes 2/3/5/10% (user asked for smaller than 20%), delays 0/1/2/3/5/10/20 sessions, plus the live zigzag as the no-hindsight counterpart. [Protocol](baseline/rtl-downtrend-oracle/PROTOCOL.md) frozen before outcomes; [results](baseline/rtl-downtrend-oracle/RESULTS.md).
- On time: +36% to +202% net profit in both eras. One session late roughly halves it; 2-3 sessions late it is gone for small drops; 2016-19 fails by 3 sessions at every size. Live zigzag loses 10-82% of profit everywhere and skips better-than-average trades in 7 of 8 cases. Decision rule: further downtrend-filter research not worthwhile; unadjusted closes agree.
- Independent verifier (vectorized zigzag, explicit masks, every circular shift) 12/12 PASS; 10 focused tests pass. Scope is daily 2-10% downtrends; ledger omission, not an MT5 replay.

## 2026-10-25: Crystal ball with early signals

- User asked whether "up N% over n sessions, so a pullback soon" is worth building. Froze an [addendum](baseline/rtl-downtrend-oracle/EARLY_PROTOCOL.md): stop and resume 1/2/3/5 sessions early, and early stop with on-time resume. [Results](baseline/rtl-downtrend-oracle/EARLY_RESULTS.md).
- Early is far more forgiving than late: two early still adds +20% to +59% at every size and era; with the resume exactly at the low, a stop up to five sessions early adds +8% to +130%. Fixed rule passes, so the pullback statistic is worth building; raw closes agree. My prior guess (early decays as fast as late) was wrong.
- Caveats: both edges of a rally are good for RTL and both edges of a fall are bad; late resumes give up the rebound, the costliest window in dollars (largest stops near lows). In 2020-26 the early advantage is mostly in dollars, not R per trade. False alarms are outside the ceiling; step 2 needs a resume signal too and a hit rate against the base rate. Verifier 7/7; 15 tests pass.

## 2026-10-25: Pullback and bounce warning statistics

- User's step 2: "up N% over n sessions, pullback soon", plus drop/rally durations. Froze a [protocol](baseline/rtl-pullback-stats/PROTOCOL.md) with a mirror bounce warning (the early-signal study showed the resume matters more). Price data only. [Results](baseline/rtl-pullback-stats/RESULTS.md).
- Bounce warning ("down a lot") works as a statistic: low of a 2-5% drop within 2 sessions 21-53% of the time, 1.8-4.9x the volatility-matched base, every predictor, size, era, series, k and cutoff. Post-hoc: still 1.25-2.1x versus just knowing a fall is confirmed.
- Pullback warning ("up a lot") is weak: 6-38% hits, 17-84% false alarms; only the 5-session rise for 5% drops passes. Rallies do not get tired: the chance the peak is within 2 sessions falls with rally age. Fixed rule: RTL test worth designing for 5% drops only. Idea for later (outside this rule): stop on the live zigzag, resume on the bounce warning.
- Verifier 10/10 (all 864 statistic rows), 7 tests pass.

## 2026-10-25: RTL test of warning-based skip rules

- User asked for the fixed-rule test (5% drops) plus a live-zigzag stop with a bounce-warning resume. [Protocol](baseline/rtl-warning-rules/PROTOCOL.md) frozen before outcomes; [results](baseline/rtl-warning-rules/RESULTS.md).
- Rule A (stop after a top-10% 5-session rise; resume on a bounce warning or after 20 sessions): +7% / -51%, sits out 37-47% of sessions; every variant loses 40-51% in 2020-26. Its stops land in continuing rallies, RTL's best sessions.
- Rule B (zigzag stop, bounce resume): 2% -22% / -15%, 3% -7% / -17%, 5% +6% / +0% (barely skips: the warning is usually already on). Much better than the plain zigzag, still no pass: the costly sessions are the first after the peak, before any fall can be confirmed. Rule B at 2% improves profit-to-drawdown (risk hint only).
- Conclusion of this series: daily downtrend filtering looks exhausted for RTL on NQ. Verifier 7/7, 9 tests pass.

## 2026-10-25: RTL weekly signal gate

- User ran RTL on weekly MNQ in MT5 (results not in repo) and proposed gating M30 RTL with weekly signals: off when a week breaks below a green prior week's low, on when a week breaks above a red prior week's high. [Protocol](baseline/rtl-weekly-gate/PROTOCOL.md) frozen before outcomes; [results](baseline/rtl-weekly-gate/RESULTS.md).
- Off 33-45% of the time; profit -85% / -57% (primary, intraweek touch) and -52% to -85% in every sensitivity (week-close timing, close-confirmed, unadjusted). Skipped trades beat kept ones in 7 of 8 cases; no drawdown benefit. Weekly sell periods contain many of RTL's best dip-buying stretches (late 2018, Feb-Aug 2026); sells need a green week first, so they come after falls start, and buys come after rebounds.
- Verifier 9/9 (shifts by prefix sums, independent of the FFT), 9 tests pass. Weekly RTL itself was not rerun.

## 2026-10-25: RTL MA-agreement test completed

- User authorized the separate MA test on October 24; resumed after usage interruptions. [Protocol](baseline/rtl-ma-agreement/PROTOCOL.md) frozen before conditional outcomes; [results](baseline/rtl-ma-agreement/RESULTS.md). Completed M30 SMA slopes at 5/10/20/40/80/160/200, five votes for clear direction, pre-2016 flat bands, four fixed sensitivities. Short/long conflicts remain orthogonal descriptors.
- Primary up/down/mixed net dollars early: -$900.65/+$2,743.75/+$2,573.55; recent: +$13,051.00/+$9,611.15/+$15,737.80. All 30 policy/variant/era omission cells remove profitable dollars. None passes the frozen screen; no full replay triggered and no MA filter adopted.
- Skip-down reduces recent profit 25% and daily-close DD 32.5%, modestly better than same-holding static exposure; the comparison reverses early and does not match dollar-risk exposure. Only-up improves recent mean R but loses early. Sensitivities, annual concentration, roll-clean subsets and adjusted uncertainty do not establish a stable exclusion rule.
- Among recent non-up submissions, 1,759 trades open when up-consensus returns net +$104,058.55; 6,010 exiting before it returns net -$80,301.00. These are full-trade, future-conditioned totals: rising prices drive both long PnL and up agreement. They do not measure money earned before confirmation or prove a delayed-entry rule.
- Independent reconstruction passes all 191,781 price rows, 83,340 labelled trade rows, 136,410 state episodes, 9,019 non-up spells, 159 summaries, 220 annual rows, 40 roll rows, 90 policy rows, 124,920 daily-curve rows, 60,000 bootstrap group draws and 12,000 placement draws. Eighteen focused tests pass; protocol/source hashes unchanged. Tables, chart and audit/provenance saved under `Reports/rtl_ma_agreement_20261024`.

## 2026-10-26: RTL VWAP investigation completed

- User requested committing the drawdown synthesis and investigating VWAP/price-action regularities. Synthesis committed as `ecbf091`. [VWAP protocol](baseline/rtl-vwap/PROTOCOL.md) frozen October 25; resumed after usage interruption. [Results](baseline/rtl-vwap/RESULTS.md).
- Four questions: location, distance, reclaim/loss and repeated crossings. Full-session minute HLC3 VWAP, minute-close and cash-anchor sensitivities; actual NQ volume with MNQ dollar valuation. All 16,668 eligible trades retained; 553 session-open submissions have unknown current-session VWAP and remain allowed.
- Skip signals more than one A20 below full-session VWAP: net/DD $4,417/$2,143 -> $3,939/$932 early, $38,400/$5,781 -> $43,435/$3,084 recent. Both beat same-holding static exposure; close-price/roll-clean findings agree. This is a risk-only lead: skipped early net dollars remain positive, so the strict negative-edge screen fails.
- Recent DD duration increases 283 -> 392 days; the policy retains 72% holding but 61% planned risk. Cash anchoring weakens evidence, even on common available trades. Adjusted recent R contrast is negative; absolute skipped mean-R intervals include zero in both eras. Repeated crossings remain profitable, reclaims have only 5/11 trades, and extra $1 cost makes early retained net negative.
- Independent reconstruction verifies 5,511,965 raw minutes, all features and 50,004 variant trade labels, summaries/policies, 40,000 bootstrap group draws and 8,000 placement draws. Thirteen focused tests pass. Chart visually checked. [Full replay proposal](baseline/rtl-vwap/REPLAY_PROPOSAL.md) saved; no replay or baseline/live change made.

## 2026-10-27: RTL VWAP full strategy replay completed

- User authorized full replay and commit after the VWAP study (`44f2cff`), then authorized the usual MT5 installation after portable startup lacked account context. [Frozen protocol](baseline/rtl-vwap/REPLAY_PROTOCOL.md); [results](baseline/rtl-vwap/REPLAY_RESULTS.md).
- OFF exactly reproduces all 25,833 baseline trades, execution fields, ticket IDs and raw bytes. ON blocks only new red candidates with completed close < full-session VWAP - A20 after original cancellation; no threshold or exit tuning. Native history independently reconciles both arms; ON HTML also matches. OFF HTML was not generated because its absolute report path was unsupported; disclosed environment/report deviation.
- Eligible baseline/gated net $4,416.65/$4,721.30 early and $38,399.95/$45,724.65 recent. Daily-close DD $2,143.15/$985.55 and $5,781.15/$3,158.35; sampled open-equity DD $2,348.40/$1,041.85 and $5,941.70/$3,454.05. Both outperform uniform baseline scaling to matching holding time and planned risk.
- Newly enabled completed trades add $886.85/$728.65. Removed baseline trades contribute +$582.20/-$6,596.05 originally; membership changes reconcile exactly. Recent daily DD duration grows 283 -> 328 days; early mean R stays negative and +$1/trade makes filtered net -$302.70. Annual net declines in 2017, 2019, 2024; equal-R DD improvement is smaller than dollar DD improvement.
- All 126,860 candidates, 46,554 complete trades, 12,146,097 equity samples and nine economic tables independently verified; 22 VWAP tests pass. Corrected closed/sample drawdown duration includes recovery; inherited daily convention retained and disclosed. Chart rendered and visually inspected. No production RTL change or live filter activation; keep the unchanged rule for prospective validation.

## 2026-10-27: RTL on weekly candles, flattened every session

- User asked what RTL does on weekly candles when it must be flat at every session close: an MT5 W1 run holds overnight and over weekends. [Protocol](baseline/rtl-weekly-flatten/PROTOCOL.md) fixed before results; [results](baseline/rtl-weekly-flatten/RESULTS.md).
- Rule: red week -> buy stop at its high, stop at its low, exit after a weekly close >= 1R. Live 01:00-23:30 only; flatten at the cutoff, buy back at the next open with the same stop and target; a breakout while flat fills at the next open. Signal levels roll-adjusted, profit in raw prices.
- Answer: flattening barely matters. Flattened vs held: $4,563 vs $5,043 (2016-19), $27,199 vs $23,826 (2020-26); the recent edge for flattening is one held trade stopped at 23:32. Cost per trade is mostly commission on ~22 daily round turns. The MT5 W1 result is a fair guide.
- Weekly vs M30 (one contract): +0.23 / +0.38 R per trade vs -0.01 / +0.05, cost-robust, but only 25 / 44 trades, median risk $357 / $1,528 per MNQ, recent net $27.2k vs $38.4k, DD $7.6k vs $5.8k. About in line with being long 55-59% of sessions; a plain-long control would be the next test.
- New 1-minute simulator (`python/rtl_weekly_engine.py`) reproduces all 25,833 MT5 M30 trades and all 92 trades of a fresh MT5 W1 run exactly. Independent re-simulation matches all 103 trades / 2,291 pieces; 9 tests pass.

## 2026-10-27: Weekly RTL controls: plain long and random timing

- User asked for the plain-long control (market entry instead of the buy stop) and random timing. [Control protocol](baseline/rtl-weekly-flatten/CONTROL_PROTOCOL.md) fixed before results; [results](baseline/rtl-weekly-flatten/CONTROL_RESULTS.md).
- Plain long (every week's first open while flat, stop one weekly range below, same exit/flatten): gross R +0.51 / +0.30 vs RTL +0.29 / +0.39; RTL minus plain -0.22 / +0.10 R, intervals across zero; RTL better in 8 of 17 years. Red week with a market entry: RTL minus -0.37 / +0.05 R. On M30 the buy stop gains +0.07 R; on weekly bars nothing visible.
- Random timing: RTL's long sessions (from the open) beat 52% / 81% of shifted placements, short of 95%. The protocol's version also counted breakout fill days (look-ahead, $2.5k / $17.1k of the score); corrected after seeing it, disclosed. Remaining hint: smaller 2020-26 DD ($7.6k vs $14.1k plain long, mostly 2022).
- Market-entry path matches 165 of 166 trades of a fresh MT5 W1 control run (the other is MT5's tester-start trade, same loss); MT5 fills market buys one tick above the open. 12 tests pass.

## 2026-10-27: Weekly studies committed; GG on weekly candles

- Weekly RTL studies committed and pushed (`1721b61`); the push also carried three earlier unpushed commits.
- User asked to run GG next: same weekly setup and controls with a green signal week. [Protocol](baseline/gg-weekly-flatten/PROTOCOL.md) fixed before results; [results](baseline/gg-weekly-flatten/RESULTS.md).
- GG weekly flattened: $3,544 / $15,996, +0.33 / +0.18 R per trade, 2020-26 DD $18,760. 2022 lost $12,903 (10 stops in 11 trades buying breakouts above green weeks in the bear market); weekly RTL made +$807 that year. Flattening barely matters again (held $3,798 / $16,208).
- Controls: GG minus plain long -0.13 / -0.10 R; its long sessions beat only 11% / 27% of random placements and its 2020-26 DD is larger than 98% of them. Buy stop vs market entry on green weeks +0.10 / +0.13 R (intervals across zero). RTL + GG weekly together: $43.3k, DD $23.3k, worse than the plain long ($37.6k, DD $14.1k).
- Simulator reproduces all 26,505 MT5 GG M30 trades and all 119 trades of a fresh MT5 GG W1 run; RTL ledger unchanged; 13 tests pass.
- GG study committed and pushed (`455f6e9`).

## 2026-10-27: RTL on weekly MES candles

- User asked to test weekly RTL on MES: bigger weekly candles might give ES the resolution its M30 candles lack. [Protocol](baseline/mes-weekly-flatten/PROTOCOL.md) fixed before results; [results](baseline/mes-weekly-flatten/RESULTS.md).
- Resolution is no longer the limit: median signal range 185 / 673 ticks on W1 (M30: 10 / 25). Weekly RTL on MES flattened: +$3,429 / +$12,614, +0.36 / +0.28 net R, where ES M30 RTL loses.
- But not because of the buy stop: the ES plain weekly long earns $7,281 / $22,767; RTL minus plain -0.07 / +0.02 R; timing beats 21% / 57% of random placements. Same as NQ: on weekly bars RTL harvests drift; the M30 buy-stop gain does not appear on weekly bars, so this cannot settle the ES M30 question.
- Found MT5's tick order for flat minutes (close = open): it follows the last minute that moved (rise: high first; fall: low first), 2,952 of 2,952 cases. With it all 78,680 MT5 M30 trades (NQ RTL, NQ GG, ES RTL) match exactly; NQ/GG weekly numbers unchanged. 15 tests pass.

## 2026-10-27: Evaluation of the VWAP study

- User asked what I think of the [VWAP study](baseline/rtl-vwap/RESULTS.md) and its [full replay](baseline/rtl-vwap/REPLAY_RESULTS.md). Three extra checks on the saved ledger (omission, not replay; not part of the frozen study): `python/check_rtl_vwap_placebos.py`. Numbers are 2016-19 / 2020-26.
- Not just skipping big trades: far-below trades carry ~1.7x the planned risk, but their mean R is below other trades' in 9 of 10 risk deciles in each era. Skipping the same number of largest-risk trades instead: net -$442 / $18.2k, DD $1,763 / $3,520 (VWAP rule: $3,939 / $43.4k, DD $932 / $3,084).
- Placebos without VWAP barely move DD. Same number of skips per risk decile: median DD $2,017 / $5,927 (baseline $2,143 / $5,781); the VWAP rule beats all 2,000 draws. The actual skip pattern rolled within each month (keeps runs of skips on the same days): the rule's DD beats 99.4% / 99.6% of draws, its net only 68% early, 99% recent.
- Neighbouring thresholds: skipping more (z < -0.75 or -0.5) cuts DD as much or more; skipping less (-1.25) leaves recent DD at $4,764. Recent profit is best at -1 ($34.7k at -0.75, $40.9k at -1.25). DD lower in all 11 years; the recent profit gain leans on 2022 (+$4.2k) and 2024 gives back $4.6k.
- Verdict: the best drawdown lead so far. Historically profit rose too (replay +$305 / +$7,325), but that part depends on 2022 and the exact threshold; the drawdown cut is the steadier part (wording corrected 2026-10-28). It came after many failed filters on the same history, so expect a smaller effect live. Next: the unchanged rule on ES, YM and RTY (minute volume is on disk), then forward. Forward alone needs years: ~36 far-below signals a month.

## 2026-10-27: VWAP rule on ES, YM and RTY: protocol frozen

- User asked to draft and freeze the test. [Protocol](baseline/rtl-vwap/CROSS_PROTOCOL.md) frozen before any ES/YM/RTY VWAP label or outcome; SHA-256 `39a0884b…2886` (full hash in the [plan](baseline/rtl-market-regimes/PLAN.md)).
- Same rule and code as NQ (full-session HLC3 VWAP, A20, z < -1), on the existing RTL runs. ES and YM 2016-26, RTY 2018-26. NQ is the reference: the new code must reproduce the VWAP study's labels and numbers first. 2010-15 (NQ, ES, YM) is reported as secondary.
- An instrument confirms if far-below trades earn less R than others of similar risk (whole interval below zero), and skipping them cuts DD more than 95% of risk-matched and rolled-within-month placebos, with the same direction in each era. The verdict is "transfers" if 2 of 3 confirm. No rescue if it fails.
- Not run yet.

## 2026-10-27: VWAP rule on ES, YM and RTY: does not transfer

- User asked to run the frozen test. [Results](baseline/rtl-vwap/CROSS_RESULTS.md); [protocol](baseline/rtl-vwap/CROSS_PROTOCOL.md).
- Answer: 0 of 3 confirm. Matched on risk, far-below trades earn -0.013 / -0.026 / -0.028 R less on ES / YM / RTY (NQ -0.091); every interval includes zero. NQ 2010-15, never analysed for this rule, fails too (+0.033 R).
- Drawdown halves on ES and RTY as on NQ, but mostly through timing: the rule's own skips shifted within each month do almost as well (rule beats 87% / 15% / 89% of those draws; 95% needed). 65-82% of their far-below trades came while NQ was also far below; on the rest the effect is about zero.
- Meaning: the NQ VWAP lead is most likely specific to its 2016-26 history. No rescue, no live change; forward testing only, low priority.
- Checks: all four MT5 reports reconcile, published totals reproduced, 93,020 signal bars match, the new code reproduces the NQ study's features and labels exactly. Disclosed: 3 ES positions and 1 YM order cross a date in documented data holes; a 1e-9 rounding tolerance against the older NQ panel; dollar ties count against the rule. Independently verified; 11 new tests (33 VWAP tests) pass.

## 2026-10-28: VWAP rule on Nasdaq-100 stocks: protocol frozen

- User pushed back: the filter improved the full 2010-26 MT5 run a lot ($36,746 to $44,925 after $1 a trade), so dropping it could be costly. Checked against the replay: it matches; 87% of the gain is 2020-26, the years where the rule was found; in 2010-15 it did no better than random skipping. Earlier journal wording on profit corrected.
- User proposed Nasdaq-100 stocks as new data and chose a session that includes the pre-market. [Protocol](baseline/rtl-vwap/STOCK_PROTOCOL.md) frozen (SHA-256 `a12a4172…4e38`) before any stock label.
- Ten stocks (AAPL, MSFT, NVDA, AMZN, GOOGL, META, AVGO, TSLA, COST, NFLX), Databento XNAS.ITCH 1-minute bars from May 2018. Session 04:00-15:59 New York time, cutoff 15:30, gap-aware fills (stocks gap overnight), $10,000 per trade, $2 cost.
- Same tests and placebos as the futures test, pooled over the ten stocks. It supports the rule only if the contrast interval is below zero, the drawdown beats 95% of both placebos, and the direction holds in each era and in at least 7 of 10 stocks. The last historical instrument test of this rule.
- Data: NVDA downloaded (structure checked only); nine stocks to download. Not run yet.

## 2026-10-27: RTL MNQ +2R intratrade take profit alongside the 1R close exit

- User requested an intratrade R/R exit while retaining the original candle-close
  check. Interpreted "1/2" as 1:2 (+2R). Froze [protocol](baseline/rtl-intrabar-tp/PROTOCOL.md)
  and ran both arms in MT5 on the same M30 MNQ proxy history, no run cap/VWAP gate.
- **[Result](baseline/rtl-intrabar-tp/RESULTS.md): lower net profit in both eras.**
  2016-19 $4,416.65 -> $3,535.40, closed-trade DD $2,175.90 -> $1,793.40;
  2020-Sep2026 $38,399.95 -> $32,429.00, DD $5,781.15 -> $5,798.65.
  Same-entry recent improvements $23,626 are outweighed by $29,153.50 given up
  on capped winners. Only 15/9 net new trades; no baseline change.
- New tester-only `RTL_intrabar_tp` under CodexExitResearch, configurable TP,
  compiles without warnings. Disabled TP reproduces all 25,833 original trades
  exactly. Simulator/native match all 25,872 hybrid trades by execution minute,
  level and dollars; final tables use native timestamps. 11 hybrid + 15 engine
  tests pass. Corrected sparse-opening submission timestamps and TP activation
  after the pending-fill quote in the minute simulator; preserved provenance.
- Artifacts: `Reports/rtl_intrabar_tp_20261027/`, especially `summary_native.csv`,
  `yearly_native.csv`, `attribution_native.csv`, both native HTMLs and verification.

## 2026-10-28: VWAP rule on Nasdaq-100 stocks: does not support

- User downloaded the stocks and asked to run the frozen test. [Results](baseline/rtl-vwap/STOCK_RESULTS.md); [protocol](baseline/rtl-vwap/STOCK_PROTOCOL.md).
- Before any outcome: Databento had no FB history, so Meta enters from 2022-06-09 (the earlier META bars are an ETF). 17 bars without a price were dropped. All splits, early closes and signal bars checked out, and the stock simulator reproduces all 25,833 MT5 NQ trades.
- Answer: does not support. Tests 1 and 2 pass, test 3 fails. Matched on risk, far-below trades earn 0.058 R less (interval -0.089 to -0.028), in both eras and in 8 of 10 stocks, and also when NQ was not far below. Portfolio drawdown $37,345 to $19,270 (beats 100% / 99% of placebos). But in May 2018-2019 the rule's drawdown was no better than random skipping.
- Meaning: the strongest evidence so far that far-below signals are weaker, but the drawdown benefit is not stable across periods. As fixed in the protocol, the VWAP line closes on history; a forward paper test on NQ remains possible. No live change.
- Independently verified: a separately written simulator matches MT5 on NQ, then reproduces all 90,176 stock trades and 89,292 labels, every draw and the verdict. 6 new tests (39 VWAP tests) pass.

## 2026-10-28: VWAP gate in MT5: EA, indicator and stock data

- User asked for the stock minutes in MT5 import format and an RTL EA that can use VWAP data or compute it. [Usage and checks](baseline/rtl-vwap/MT5_EA.md).
- Stock CSVs: ten files in `F:\DATABENTO\STOCKS\MT5` in MT5's export layout, May 2018 to 2026-10-27 (NVDA to 2026-10-26). M30 features rebuilt from each equal the stock test's (0 label changes). VWAP label files for the EA sit next to them and in `Common\Files`.
- EA `RR_r_MFE_buy-stop-entry_vwap`: the runband EA plus the gate (computed from 1-minute bars, or read from a label file), US-stock early closes and notional sizing. Indicator `RTL_Session_VWAP` draws VWAP, the gate line and the candles the gate skips.
- Found on the way: in "1 minute OHLC" the Strategy Tester rebuilds the minutes with equal synthetic volume, so a VWAP computed there is a plain average of minute prices. On NQ that gives 19,974 trades and $54,939 instead of 20,721 and $65,645.50. History runs must read label files; live charts compute from the real volume.
- Checked: with labels, the replay ON run trade for trade (byte-identical ledger). Computed on stored bars, the study's VWAP for all 1,003 NQ candles of September 2026. The indicator in both modes, and on a fresh chart that had to wait for its minutes. 3 new tests; 42 VWAP tests pass.
- Open: the stock import settings are written but not yet tried in MT5. The rule's verdicts stand; nothing adopted.

## 2026-10-29: Stock CSVs imported into research MT5

- Imported the ten prepared stock CSVs at the user's request into the AMP research terminal as `<STOCK>_XNAS`, under `Custom\CodexInstruments`.
- All 11,663,663 M1 bars read back: matching timestamps, six-decimal OHLC prices (tolerance 0.0000001), tick and real volumes, and spread. Per-year counts, date spans and micro-dollar price sums also match; source and label hashes match the export manifest.
- Stock settings verified: Exchange Stocks, six digits, tick size/value 0.000001, contract size one share, volume min/step 0.01, USD profit/margin currencies, no copied fixed futures margin. The check caught tick size rounding to zero when set before Digits; corrected the property order and reverified AAPL before proceeding.
- Companion VWAP files verified in `Common\Files`. MT5 reopened after the imports. No tester runs were made as part of this import.
- Tool: `python/import_stock_symbols.py`, reusing the ownership-guarded custom-symbol importer. Evidence: `Reports/stock_import_20261029/completed.json` and per-symbol compile, import and settings logs.

## 2026-10-30: VWAP rule on GG, NQ: not consistent (exploratory)

- The user asked whether the far-below VWAP rule also works for GG on MNQ. Agreed first: GG trades the same NQ days as RTL, so this is exploratory; a pass would not upgrade the rule, a fail counts against it. Protocol frozen before any GG label: [GG_PROTOCOL.md](baseline/rtl-vwap/GG_PROTOCOL.md).
- Existing GG run, cross-test code and frozen NQ features, same three tests. Test 1 passes: matched on risk, far-below GG trades earn 0.076 R less (interval -0.130 to -0.021; RTL -0.091). Tests 2-3 fail: 2016-26 DD rises $4,882 to $5,404 and beats only 42% / 33% of random skips; 2020-26 DD above both placebo medians.
- Why: lower DD in 9 of 11 years (2022 $4,882 to $3,249), but June-July 2026 the 42 skipped trades made +$3,762 while the 210 kept lost $5,336. Net rises $42,951 to $49,272 (not in the verdict).
- Descriptive: RTL + GG in one account, DD $9,141 (no gate), $6,877 (RTL gated), $5,569 (both gated); no placebo control. 2010-15: no signal.
- Independently verified (labels rebuilt from raw minutes, every draw recomputed). Results: [GG_RESULTS.md](baseline/rtl-vwap/GG_RESULTS.md). The rule stays a forward-test candidate only.

## 2026-10-30: VWAP gate EA for GG and its MT5 replay

- The user asked for the RTL VWAP EA in a GG version, with the label file, to run a replay. New input `SignalCandle` (Red = RTL, default; Green = GG) in the VWAP EA; the NQ label file has one row per M30 bar, so it serves GG unchanged.
- Gate off with green candles reproduces the GG baseline ledger byte for byte. Gate on: all 41,961 candidates follow the label file (7,143 withheld, 0 mismatches); no trade from a far-below signal.
- Replay 2016-Sep 2026: $42,951 / DD $4,882 (baseline) to $41,401 / $5,360. Worse than the ledger omission ($49,272 / $5,404): the 1,082 extra trades freed by withheld orders lose. On RTL, freeing added profit.
- RTL + GG account (both replayed, descriptive, no control): $85,768 / $9,141 no gate, $93,397 / $6,955 RTL gated, $91,847 / $5,158 both gated.
- Results: [GG_RESULTS.md](baseline/rtl-vwap/GG_RESULTS.md#mt5-replay); usage: [MT5_EA.md](baseline/rtl-vwap/MT5_EA.md). Tools: `prepare_gg_vwap_ea.py`, `verify_gg_vwap_ea.py`.
- Renamed at the user's request to `RR_GG_r_MFE_buy-stop-entry_vwap`, since it now trades both colours (source, MT5 `Experts\CodexResearch`, and the tester's saved settings, reset to Red). Runs recorded before the rename keep the old name in their folders and INIs.

## 2026-10-31: RTL short only where orange VWAP blocks longs

- User requested shorts below the existing orange line, keeping blue/orange
  unchanged. Used the established green-candle RTL mirror and frozen
  close < session VWAP - A20, gating new orders only.
- Both native MT5 arms complete. OFF matches all 27,179 baseline trades byte
  for byte; ON's 92,585 decisions and every actual sell-stop order checked.
- Gated short net +$243 / +$1,454 (2016-19 / 2020-Sep 2026), PF ~1.024;
  pooled +$1,697 falls to -$160 with another $1/trade. Equal-risk mean gross
  and net R negative. The native replay differs from deleting baseline trades.
- Adding the short to gated RTL long increases daily DD $986 -> $1,868 /
  $3,158 -> $4,290 for 5% / 3% extra net. Small, fragile gain, no adoption.
  [Full results](baseline/rtl-vwap/SHORT_RESULTS.md),
  [protocol](baseline/rtl-vwap/SHORT_PROTOCOL.md). Independent arithmetic
  verification passes; chart and long EA untouched.

## 2026-10-31: Blue VWAP cutoff for RTL shorts

- Committed the completed orange-short study as `d9923e6`, at the user's
  request. Added `VwapFilterLine` (orange=0/default, blue=1) to the short EA
  and generator, then compiled and installed it with the prior binary saved.
- The switch changes eligibility only: green-candle sell stop remains at the
  candle low. Both plotted lines retain their definitions.
- Native orange reproduces the original ON ledger byte for byte. Blue loses
  $4,302 / $1,122 in 2016-19 / 2020-Sep 2026, versus orange +$243 / +$1,454;
  daily DD rises $1,089 -> $4,643 / $2,772 -> $7,667. It reduces profit and
  increases DD when summed with gated RTL long. No adoption.
- All 179,818 candidate decisions across both native runs checked; all
  original sell-stop levels match eligible signal bars. Native reports,
  independent arithmetic and source reproduction checks pass.
  [Results and chart](baseline/rtl-vwap/SHORT_LINE_RESULTS.md);
  [protocol](baseline/rtl-vwap/SHORT_LINE_PROTOCOL.md).

## 2026-11-01: Shorts above the upper VWAP band, and feature-file manual

- User requested a descriptive mirror: green signal closes ABOVE VWAP + A20,
  then the usual sell stop below its low. Added separate tester-only
  `RTL_short_vwap_upper`, with explicit side and offset; lower/blue EA unchanged.
- Lower reproduction is byte-identical. Upper net -$1,016 / -$4,414 early /
  recent, mean gross R +0.006 / -0.025, daily DD $2,079 / $13,913. Long +
  upper short loses profit and increases DD versus gated long alone. No adoption.
- All 85,543 upper candidate decisions and 25,548 original orders verified;
  native report/ledger totals and independent arithmetic checks pass.
- No threshold-specific feature file is required: VWAP/A20 are already stored
  separately. Added `export_vwap_labels.py` (M1 or existing full-session panel),
  seven regression tests and a [brief manual](baseline/rtl-vwap/FEATURE_FILE_GUIDE.md).
  Both documented export routes reproduce all 191,781 historical rows byte for
  byte, including the exclusive availability endpoint.
- [Results and chart](baseline/rtl-vwap/SHORT_UPPER_RESULTS.md);
  [protocol](baseline/rtl-vwap/SHORT_UPPER_PROTOCOL.md).

## 2026-11-01 — GG signal open versus close at the orange VWAP cutoff

- At the user's request, saved a descriptive plan before new outcomes. Used the
  existing GG baseline and frozen VWAP/A20, changing only the compared price from
  signal close to signal open; the cutoff remains measured at signal-bar close.
- Baseline-trade omission over 2016-Sep 2026: baseline net/DD $42,951/$4,882;
  close filter $49,272/$5,404; open filter $37,356/$4,456. Open skips 1,870 extra
  trades earning $11,916.50 net and +0.0485 mean net R. Pooled net/DD deteriorates;
  open annual DD exceeds close in 7 of 11 years. Secondary 2010-15 remains negative.
- Inputs hashed, previous close labels and results reproduced, green-signal nesting
  and profit decomposition verified. Separate feature lookup and arithmetic checks
  cover 26,504 eligible trades, 189 metric rows and all plotted daily series.
- [Results and chart](baseline/rtl-vwap/GG_OPEN_RESULTS.md),
  [plan](baseline/rtl-vwap/GG_OPEN_PROTOCOL.md); outputs in
  `Reports/gg_vwap_open_20261101/`. No EA change or native replay: newly available
  trades after skipped orders remain unmodelled.

## 2026-11-01 — RTL blue session-VWAP slope only

- Committed the prior GG open/close study as `c52a51d` at the user's request.
- Saved the initial slope plan before outcomes; user first narrowed scope to RTL
  and later to blue slope alone. The final [scope amendment](baseline/rtl-vwap/SLOPE_BLUE_PROTOCOL.md)
  records that timing; original expanded outputs remain preserved.
- Rule: completed signal-close VWAP minus preceding M30-close VWAP, same session
  and exact 30-minute spacing. Positive permits entry; negative/zero/unknown blocks.
  No price-versus-blue or orange-cutoff condition in published comparison.
- NQ 2016-Sep 2026: baseline net/DD $42,816.60/$5,781.15; rising-only
  $24,620.20/$3,295.75. Mean net R +0.0247 to +0.0475, net/DD 7.41 to 7.47.
  Retains 6,346/16,668 trades; 9,369 falling-slope trades earned $17,688.55.
  Unknown slopes: 953, net +$507.85, shown separately.
- Three synthetic edge-case tests pass. Separate verifier checked 25,832 eligible
  trades, 224 original metric rows, 16 daily paths and 8 slope-distribution rows.
  Cumulative-VWAP identity residual <=7.05e-12; no sign disagreements. Published
  rows are checked exact subsets and rising-only membership is checked directly.
- [Results and chart](baseline/rtl-vwap/SLOPE_RESULTS.md). Publication tables:
  `Reports/rtl_vwap_slope_blue_20261101/`; original verification:
  `Reports/rtl_vwap_slope_20261101/`. No native replay or EA change.

## 2026-11-01 — Full native RTL blue-slope replay

- Committed the descriptive study as `fba1b84`; interpreted the user's subsequent
  request for a full "reply" as a full MT5 replay, stated before starting.
- Created a separate tester-only `RTL_blue_slope_replay` from the current RTL/GG
  source, with an independent real-volume slope-label file and no orange condition.
  OFF exactly reproduces all 25,833 baseline ledger rows. ON checks 77,182 candidates,
  blocks 48,996, and every filled trade maps to an allowed rising-slope signal.
- 2016-Sep 2026 baseline/omission/replay net: $42,816.60/$24,620.20/$29,261.70;
  daily DD: $5,781.15/$3,295.75/$3,823.00. Replay adds 2,060 trades overall versus
  omission and $4,641.50 net. Net/DD 7.41 baseline to 7.65 replay; early 2.06 to
  4.65, recent 6.64 to 6.89. Secondary 2010-15 remains negative.
- Independently checked every candidate label against frozen features, report vs
  ledger trade economics/timestamps, native profit from fill/exit prices, and daily
  DD accumulation; baseline and omission summaries reproduce the prior study.
- First OFF attempt stopped at the October edge of feature coverage. Preserved it;
  corrected beyond-window unknown handling and saved successful frozen jobs under
  `Reports/rtl_vwap_slope_replay_20261101_v2/`. Both corrected native runs verified.
- [Full results and chart](baseline/rtl-vwap/SLOPE_REPLAY_RESULTS.md),
  [plan](baseline/rtl-vwap/SLOPE_REPLAY_PROTOCOL.md). No live chart attachment or
  strategy-default change; historical exploratory result, no adoption decision.

## 2026-11-01 — Opening-hour exclusion and flatten16:30, RTL/GG

- User requested native baselines/VWAP with only16:00-17:00 excluded, then added
  flatten at16:30 exactly, while entry exclusion remains16:00-17:00. Initial16:00
  flatten copy was compiled but never run; corrected source and amendment preserved.
- Twelve full replays: RTL/GG x VWAP OFF/ON x original/exclude/exclude+flat16:30.
  Orange filter uses signal close, no slope/open-price modification. Four original
  controls reproduce saved ledgers byte for byte. No live configuration changed.
- Pooled2016-Sep2026 net/sampled-equity-DD: RTL+VWAP $50,445.95/$3,454.05 ->
  exclusion $52,739.10/$2,847.65 -> flat $51,843.40/$2,959.15. GG+VWAP
  $41,400.60/$5,797.80 -> $41,958.65/$4,615.80 -> $39,179.70/$4,616.65.
  Extra flatten reduces DD for unfiltered baselines, but not pooled filtered paths.
  Early/recent, annual and secondary tables saved; recent GG exclusion profit falls
  slightly despite lower DD. Worst-session GG DD remains about$2,424.
- All VWAP decisions, filled signals, native report/ledger/profit/timestamps and
  no16-hour submissions checked. Forced events close all positions/orders; no
  position survives its recorded event. Intraday equity observer's full-run gross
  DD exactly matches MT5's independent native statistic for all12 jobs.
- Passive callback close counter under-counted; raw balance/equity is independent.
  Reconstructed $1.05 costs from authoritative native exit timestamps, verified
  native ending balances, and measured timestamp sensitivity (pooled zero, max
  $1.05 across era/annual rows). [Accounting note](baseline/rtl-vwap/EXCLUDE_16_EQUITY_NOTE.md).
- User requested generic DD, not firm-specific rules. Sampled equity paths use
  generated1-minute-OHLC ticks, not real tick order. [Full report and chart](baseline/rtl-vwap/EXCLUDE_16_RESULTS.md).
  Evidence in `Reports/rtl_gg_exclude16_20261101/` and
  `Reports/rtl_gg_exclude16_flatten1630_20261101/`.

## 2026-11-03: VWAP lines indicator for the live contract

- The user asked for an indicator showing both VWAP lines on the live contract. `RTL_Session_VWAP` could not do it as installed: M30 only (the log shows it refusing MNQZ26 H1), and that installed copy presets a label file, which it rejects on a live symbol. `RTL_Study_VWAP` accepts only the research symbol.
- New `Session_VWAP_Lines`: both lines on the chart's own symbol, M1 to H4, computed from its bars, no file. Installed under `Indicators\CodexResearch`; the two older indicators were left as they are.
- Checked on MNQZ26 (`python/check_session_vwap_lines.py`): M1, M5, M30, H1 fill from a cold start; both lines rebuilt by separate code within 0.0000000002, across the 2026-11-01 clock change.
- Finding: micro volume is not the research's full-size volume. 2026-09-15 to 09-30, 530 M30 bars: median VWAP gap 4.4 points, largest 48.6; 8 far-below labels differ (103 live, 97 research). A forward test would run on these live labels.

## 2026-11-05 to 2026-11-06 — Failed-breakout red short

- Tested a sell stop armed as soon as the next M30 candle breaks the original red candle's high. The one-tick placement earned $995 across 4,951 trades after costs, compared with −$31,423 for immediate submission. Fills during the breakout candle lost $5,240, while fills on later candles earned $6,235.
- Both the one-tick placement and the original RTL placement at the candle extremes lost in 2016–19. An additional $1 per trade erased the recent gains in both runs. [Full results](baseline/rtl-failed-breakout-short/RESULTS.md)

## 2026-11-07 — Two MNQ short follow-ups

- The delayed failed-breakout replay earned $1,050 in 2016–19 and $5,361 in 2020–September 2026. Of the earlier later-fill subset, 2,797 trades reproduced with identical entries and exits. The delayed rule retained $31 early and $3,479 recently at an additional $1 round-trip cost. [Native results and verification](baseline/rtl-delayed-failed-breakout/RESULTS.md)
- Shorting NQ from 3:30 to 4:00 p.m. New York on weak days earned $465 early and lost $2,269 recently. Both modeled entry timings lost after the published sample, with all 2,637 eligible days independently checked. [Closing-short results](baseline/mnq-weak-close/RESULTS.md)


## 2026-11-08: One contract held for the whole dataset

- Ran the requested no-stop long benchmark, plus close/reopen at every saved rollover.
- Exact first/last data timestamps, MNQ sizing: raw hold $57,972.95 net; 67 contract
  positions across 66 rolls $50,319.15 net. MT5 gross equity DD $12,565.50 / $12,804.00.
- Added a separate warm-up-only symbol clone to avoid MT5 skipping the first day;
  all original bars and all native fills checked. Costs $1.05 per completed position.
- [Results and roll-timing limitation](baseline/buy-hold/RESULTS.md). No baseline change.


## 2026-11-08: Matched buy-and-hold versus RTL/GG comparison

- Compared exact full dataset and separate eras using native intraday equity, all
  with $1.05 per completed position. Full-history RTL/GG earn less than rolled
  hold but DD is 31%/50% smaller; since 2020 both earn more with 54%/56% lower DD.
- Early 2010–15 is loss-making with worse DD than passive hold. Two-strategy
  portfolio is separately sized against two held contracts.
- Saved [tables and methodology](baseline/buy-hold/COMPARISON.md), source checks
  and equity chart. Original baseline settings unchanged.


## 2026-11-08: VWAP and 16–17 exclusion added to hold comparison

- Added existing native RTL/GG VWAP-only and VWAP-plus-entry-exclusion runs,
  including matched combined portfolios. No additional 16:30 flatten.
- Full-history RTL with both filters: $46,898.75 net / $6,826.80 equity DD; GG:
  $38,832.95 / $4,615.80. Since 2020 RTL: $47,393.10 / $2,847.65, beating both
  passive benchmarks; GG: $36,465.35 / $4,615.80, less profit than unfiltered GG.
- All six native balances/profits/gross DD checked; prior comparison rows unchanged.
  Updated [tables](baseline/buy-hold/COMPARISON.md), CSVs and equity chart.


## 2026-11-09: Passive session flatten/reopen benchmark

- Added a no-stop, one-contract long opened each session and closed at the existing
  23:30/early-close cutoff. Final partial session closes at its last quote.
- Native MT5: 4,203 positions, $51,508 gross, $47,094.85 after $4,413.15 fees;
  net equity DD $13,266.05. Since 2020: $35,965.20 net, same maximum DD.
- Every fill checked against raw bars and calendar; gross DD matches native
  $13,023.50. Added to all period tables and the equity chart without changing
  existing figures. [Comparison](baseline/buy-hold/COMPARISON.md).
- Saved portable comparison CSV, chart and session audit alongside the docs.


## 2026-11-10: Conditional GG midpoint stops on large session candles

- User's screenshot motivated a session-relative stop test. Per the user's answer,
  the 1R candle-close profit threshold shrinks with the stop. Frozen 2026-11-09:
  signal high-low >=3x median of earlier same-session M30 candles, minimum five;
  predeclared 2.5x and 3.5x neighbours. One MNQ contract, unchanged entry/session rules.
- Four full MT5 runs. Primary early/recent net $3,635.60/$39,315.45 ->
  $2,044.20/$28,733.80; equity DD $1,765.35/$5,621.75 -> $2,067.60/$5,617.35.
  All three thresholds lower net and net/DD in both main eras. Mean net R also falls.
- Primary tightens 2,052 fills (10.9%) in 2016-Sep2026. Among matched affected
  entries, 255 old winners are now stopped; matched P&L falls $6,392.50. Changed
  subsequent entries account for further differences. No adoption or baseline edit.
- Control reproduces all 26,505 saved GG trades byte for byte. All candidate labels
  independently rebuilt from raw minute data; every native trade matches separate
  minute replay; sampled gross equity DD equals MT5. 36 focused tests passed.
- Portable startup required an account; retained failure evidence. User closed
  MT5 and authorized reopening; successful runs use the established native tester.
- [Results/chart](baseline/gg-large-candle-stop/RESULTS.md),
  [frozen protocol](baseline/gg-large-candle-stop/PROTOCOL.md).
  Raw evidence: Reports/gg_large_candle_20261109/.

## 2026-11-10: RTL scheduled major-news day exclusions

- User uses Investing.com's three-star macro news and chose RTL only initially.
  Frozen core: CPI, Employment Situation and scheduled FOMC announcement days;
  individual exclusions and their union, unchanged uncapped M30/RR1 baseline.
- Official calendar: 533 events on 523 dates, January 2010–September 2026.
  BLS dated archive URLs via web reader (direct HTTP 403); Fed HTML. Hashed
  source ZIP and reusable CSV saved in data/calendars/. No emergency Fed actions.
- Five native runs. Combined filter recent net $38,399.95 → $42,138.55,
  equity DD $5,941.70 → $4,037.05. Early net $4,416.65 → $3,713.20,
  DD $2,348.40 → $2,475.75. Recent skips 210 sessions / 1,292 trades.
- Recent net/DD exceeds 99.67% of 10,000 year/weekday-matched random exclusions;
  paired-week profit-change interval includes zero. Excluding 2025–26 leaves
  lower profit and only modest DD benefit; no stable all-era adoption case.
- Control byte-identical; all filtered native trades exactly match the retained
  sessions, full equity paths reconcile, gross DD matches MT5 for all five runs.
  Six focused tests pass. Added exact-time fees for two unrecorded zero-P&L closes.
- Release-date history is not a complete vintage schedule; schedule-disruption
  sensitivity omits 2013/2025/2026. Entire historical study remains exploratory.
  No production settings changed. [Report/chart](baseline/rtl-news-days/RESULTS.md),
  [protocol](baseline/rtl-news-days/PROTOCOL.md). Evidence: Reports/rtl_news_days_20261110/.

## 2026-11-10: Review of the news-day study

- User asked what is weak in commit 8735708, then for the checks to be written up.
  The study's own figures hold: 29 hand-typed figures match the CSVs, six tests
  pass, random-day ranks reproduce. Its "no baseline change" stands; "promising" is too strong.
- Where the 2020-26 gain sits: the five worst news days lost $6,382, the other 205
  made $2,643. Skipping only the 15 news days inside the four deepest drawdowns gives
  the whole result ($44,483 net, $4,037 DD); skipping the other 195 costs $2,344 and
  leaves DD at $5,942.
- News-day trades are not worse in R (+0.056 vs +0.046). $2,912 of the $3,739 was lost
  by trades closed before the release. Year by year the effect follows a plain long
  on the same days.
- With VWAP on, news days earned money since 2020 (+$850; +$2,379 with exclude16-17
  too), so skipping them would cost profit and raise daily-close DD. Ledger
  subtraction, not native runs.
- ES/YM/RTY are not fresh data for a calendar rule (same dates, same moves): forward
  only. Process notes for later studies are at the end of the review.
- [Review](baseline/rtl-news-days/REVIEW.md); checks: python/review_rtl_news_days.py,
  saved in baseline/rtl-news-days/review_checks.csv. No settings changed, nothing committed.

## 2026-11-11: Can GG's bad days be filtered? First look

- User's screenshot of a losing GG session (a very large green first-cash-bar signal after
  an 08:30 release) prompted the question. Cuts of the saved normal-GG ledger, 2016-Sep 2026,
  one MNQ, $1.05; no new MT5 run. Skips are ledger omissions, not replays (the RTL cash-open
  replays in the next entry show the two can differ in sign).
- Large signals still earn: >=3x the session median made +$1,267 / +$3,754 (2016-19 / 2020-26).
  Their edge per unit of risk is thinner (gross R +0.03 vs +0.07 in both eras; intervals
  include zero). >=5x is about break-even (+$420 / -$276); 53% of them run to the session end.
- First cash bar as signal (16:30 research bar): -$566 / -$911, but 2023-26 are all positive and
  skipping it raises the recent daily DD $4,882 -> $5,935. On CPI/payroll days: +$387 / -$2,436
  on 20 / 32 trades.
- News sessions earned +$896 / +$3,245 and are not worse in R. Losses so far in a session
  predict nothing; stopping after 4 losses costs $1,133 / $3,250 for 12% / 20% less daily DD.
- No idea beats random skips of equally large trades in both eras. A >=5x cap is the only
  profit-neutral one: a risk rule chosen after looking, needing a native replay before use.
- At 2026 volatility 24 of 194 sessions lost $500+ and 27 gained $500+.
- All cuts: python/explore_gg_session_filters.py. No settings changed.


## 2026-11-11: RTL cash-open half-hour attribution

**[RTL cash-open half-hours](baseline/rtl-open-halves/RESULTS.md) (2026-11-11, exploratory).** Four verified native replays: pooled 2016-Sep2026 net/equity-DD baseline $42,817/$5,942; skip16:00-16:30 $43,281/$5,799; skip16:30-17:00 $44,330/$5,990; full hour $44,729/$5,734. Full hour remains best of these four. 555/1,186 positions open at16:30 stop within30 minutes, but whole cohort net is positive; 61% of 17-hour gross profits came from pre-open fills. Stops execute intrabar; profit exits wait for bar close, so exit-hour bars are not entry expectancy. Full-hour net improves in6/11 years and annual equity DD in10/11. Control/full-hour ledgers byte-identical to prior runs; no baseline change.

Evidence: Reports/rtl_open_halves_20261111; preparation, analysis, report and three focused tests in python/*rtl_open_halves.py. Native source copied from the frozen November1 study; separate tester-only EA. Original controls reproduced, every deal and decision reconciled, sampled gross equity DD matched native. No live/default changes.

## 2026-11-11: RTL thirty-minute news windows

- Completed the November 10 frozen follow-up: cancel/block entries from thirty
  minutes before through thirty minutes after each scheduled release; second
  variant also flattens at the first available quote. Existing RTL state replays
  fully. CPI/payroll/FOMC core plus associated press-conference starts, no width sweep.
- Timestamp calendar: 626 events, 541 merged windows; 525 in the native sample.
  All 400 BLS times checked. Four conflicting 2012 Fed archive labels resolved
  using the scheduled 12:30 time explicitly approved in contemporaneous minutes.
  Sources and UTC/research-clock conversions preserved in data/calendars/.
- Recent original net/DD $38,399.95/$5,941.70; entry blocking
  $38,196.15/$5,577.55; flattening $36,707.50/$5,886.05. Early 2016–19 both
  lower profit and worsen DD. Recent profit-change intervals include zero.
  Removing 2025–26 leaves only a small risk/profit tradeoff. No adoption.
- Entry blocking leaves 250 positions exposed during windows over full history;
  flat mode makes 277 forced closes. No boundary fills. Three flat-mode positions
  have 63 seconds total exposure while waiting for the first quote; none remains
  after the callback. Four windows have delayed quotes, maximum 61 seconds.
- All three native runs verified against independent full minute replay:
  25,833/25,601/25,618 trades; disabled ledger byte-identical; gross DD matches
  MT5. Source ZIP, all clocks, independent interval union, 84 summary rows and
  12 comparisons verified. Twelve focused tests pass. Higher-cost equity paths
  use the same native closure times, including zero-profit exits.
- [Report/chart](baseline/rtl-news-windows/RESULTS.md),
  [protocol](baseline/rtl-news-windows/PROTOCOL.md). Evidence:
  Reports/rtl_news_windows_20261110/. Production settings unchanged.
  Earlier whole-day study commit: 8735708.

## 2026-11-11: What to make of the 16:00-17:00 exclusion (review)

- User asked for an opinion on the exclusion (studies of 2026-11-01 and c3c05f8). New check:
  the minute simulator, which reproduces the native trades exactly (original, 16-17 exclusion
  and both RTL half-hours), replayed RTL and GG with each of the 22 one-hour entry windows closed.
- RTL: closing an hour usually costs money (19 of 22 hours lower pooled net, median -$1,969).
  16-17 is the best of the 22 (+$1,912); alone in 2016-19 it is 4th for net and 1st for daily DD.
  So "costs nothing and lowers DD" holds on RTL. The dollar gain itself is inside the noise
  (weekly bootstrap -$6,185 to +$9,639).
- GG: +$1,061 in 2016-19 (2nd of 22), -$3,865 in 2020-26 (19th), daily DD -$532 (2nd):
  profit traded for drawdown, interval -$10,867 to +$5,259. Native with the VWAP gate:
  net +$558, equity DD -20%.
- GG single half-hour bars, 2020-26: closing 16:00 alone -$6,384, 16:30 alone -$1,738,
  17:00 alone (first cash bar as signal) -$2,734 with daily DD +$2,678. The ledger omission
  of 17:00 had said +$911, so omission and replay disagree in sign again. Closing 17-18 is the
  worst hour of all for GG (-$8,961, DD +$1,908).
- Chosen on this history: only forward data can confirm. All replays:
  python/review_exclude16_hours.py; tables baseline/rtl-open-halves/hour_exclusion_replays.csv
  and half_hour_exclusion_replays.csv. No settings changed.

## 2026-11-11: GG size cap on outsized signals (native replay)

- User asked for the 5x cap from the first look, with 4x and 6x. Protocol frozen before the
  runs: reject a green signal whose range is >= k x the median earlier-session M30 range (the
  2026-11-09 reference), k = 5 primary, 4 and 6 fixed neighbours; second arm with no entries
  16:00-17:00.
- Does not meet the pre-set screen. 5x alone: net $3,636 -> $3,656 (2016-19) and $39,315 ->
  $37,656 (2020-Sep 2026), equity DD -7% / -9%. But 4x and 6x cost $5,022 / $5,313 since 2020,
  and 6x net/DD is below normal GG (6.11 vs 6.99). Same picture with the 16-17 exclusion on.
- The cap does not limit the largest bets. Since 2020 the largest risk ($1,245.50), worst trade
  (-$782.55) and worst-session DD ($2,423.50) are unchanged at every threshold. Of 38 trades
  risking $500+, 5x removes 15; 19 came in sessions whose bars were all large.
- The first look's "profit-neutral" was ledger omission. In the replay the 280 trades that
  replace the capped ones lost $1,952 since 2020. By size band normal GG earned +$2,584 (4-5x),
  -$4,433 (5-6x), +$4,156 (6x and more): no pattern, so 5x was a selected cell.
- Eight native runs. Both cap-off controls byte-identical to saved ledgers; every decision
  rebuilt from raw minutes; all trades match the independent minute replay; gross equity DD
  equals MT5's. 8 new tests pass (33 with the engine's). The simulator gained `signal_skips`
  and `blocked_minutes`.
- [Results/chart](baseline/gg-size-cap/RESULTS.md), [protocol](baseline/gg-size-cap/PROTOCOL.md).
  Evidence: Reports/gg_size_cap_20261111/. No settings changed.

## 2026-11-11: Whipsaw sessions and the move after them

- User's idea: a session of failed breakouts in both directions is often followed by a major
  move. Event study on NQ M30 bars, no MT5 run. The rule (3 or more zigzag swings of
  0.75 x ATR20 inside one session, with a looser and a stricter neighbour) and its counts
  (243 of 4,180 sessions since July 2010) were fixed without looking at any later session;
  protocol hashed before the outcome code existed.
- The trap: large days are followed by larger moves whatever their shape. So each whipsaw day
  is compared with equally large days of the same year (same tenth by range / ATR20), and
  again after correcting for the exact size.
- Supported: all four pre-set conditions met. Next session's open-to-close move, 2016-Sep 2026,
  in normal-day ranges: 0.93 after a whipsaw day, 0.57 after equally large days, 0.50 after all
  other days. Difference +0.36 (95% interval +0.21 to +0.50); +0.43 / +0.32 by era; the same
  without CPI/payroll/FOMC sessions. A full-range move followed 36% of whipsaw days against 15%.
- No direction (signed difference -0.01). Range and share of trend days are higher too. An
  outside day that closes back inside shows nothing (-0.02). 2010-15: +0.16, interval includes zero.
- ES, YM and RTY, the protocol's step after a pass: +0.22 / +0.20 / +0.15, intervals above zero.
  55-63% of their whipsaw days are NQ's too, so they are not independent evidence.
- GG and RTL on the session after: $49 and $47 a session against $16 and $22 after equally
  large days; the differences are inside the noise (-$86 to +$106, -$75 to +$96). No rule follows.
- Checked after the result: above zero in 10 of 11 years, +0.29 without 2020 and without the
  five largest cases, but close to nothing in the calm years 2023-25. Correcting for the
  movement inside the session and for a stale 20-session yardstick leaves +0.20 (+0.05 to +0.34).
- Independent re-computation with separate code matches every session, all 352 summary rows
  and 1,920 resampling draws; 33 tests pass.
- [Results/chart](baseline/whipsaw-days/RESULTS.md), [protocol](baseline/whipsaw-days/PROTOCOL.md).
  Evidence: Reports/whipsaw_days_20261111/. Next: log the unchanged rule on sessions after
  September 2026. No settings changed.

## 2026-11-12: Whipsaw follow-up with minute volatility and structure

- User agreed to retain the session-level whipsaw definition and test incremental information
  after controlling for minute-level volatility. Mechanism clarified: stop-triggered order
  flow is the hypothesis; trader frustration is a consequence, not the cause.
- Wrote and hashed a separate exploratory specification before this follow-up's outcome run.
  Disclosed the already-seen original and M1 review results; this is reused history, not
  independent prospective evidence. Original frozen event code and protocol unchanged.
- Annual ridge forecasts train on earlier years only, purging training events with outcomes
  in the test year. Baseline: current range and M1 movement, prior 5/20-session movement,
  recent true range, signed body, scheduled news, weekday and roll. Added frozen whipsaw flag.
- Incremental forecasting not demonstrated: pooled MSE improvement 0.05%, paired gain
  +0.000108 (-0.000768 to +0.001012); early -0.30%, recent +0.30%. Five-minute sensitivity
  +0.11%, interval crosses zero. Structure added after the flag worsens MSE by 0.20%.
- Original association persists: adding volatility histories to the descriptive regression
  leaves +0.157 ATR (+0.020 to +0.297). This is a different test from chronological prediction.
- Initial three-leg labels: 9 bounded, 13 expanding, 152 other among 174 main events.
  First buffered breach/return of both previous-day boundaries: 8, with 2 roll dates
  unavailable. Sparse, definition-specific proxies cannot settle the broader visual patterns.
  Example charts are chosen by date without subsequent outcomes.
- Third swing's detection bar recorded causally; median 7 M30 bars remain. From the next
  bar's open, 172 events have mean remaining displacement 0.541 ATR and range 0.935 ATR.
  Descriptive only, no comparator or fill assumptions.
- All seven original data hashes checked; 53 focused tests pass. Independent calculations
  match all 4,180 volatility records, 243 recognition times, 8,230 boundary labels,
  13,870 forecasts and 18 score rows. No EA or strategy settings changed.
- [Results](baseline/whipsaw-followup/RESULTS.md), [specification](baseline/whipsaw-followup/PROTOCOL.md).
  Full evidence: Reports/whipsaw_followup_20261112/. Next: visually validate the event-only
  examples before selecting any revised geometry or intraday reference-level definition.

## 2026-11-12: Whipsaw MT5 runs and overlays on normal trading

- Committed the previous follow-up as `5d2062f`. User accepted bounded and expanding
  examples as the same visual family and requested native replays using all 174 main events.
  Intended use: retain other trades, add size or change exits after completed whipsaw sessions.
- Fixed eight runs before new outcomes: RTL/GG each with control, next session at 1R,
  union of next three sessions at 1R, next session at 2R. Same session flattening and
  bar-close exits. No target optimization or stacking overlapping event windows.
- Reconstructed extra-contract overlays from verified native session equity, assuming
  identical fills and linear costs. Next-session extra size adds $8,195 / $8,450 RTL/GG;
  equity DD rises $5,942 -> $7,721 / $5,622 -> $6,483. Three-session extra size adds
  $14,173 / $8,517, with DD $8,831 / $9,094: only $67 extra for GG beyond day 1.
- Actual 2R native trades replace day-1 baseline trades: RTL +$2,322, GG -$572 overall.
  RTL is positive in both eras but its month-bootstrap incremental-profit interval
  includes zero. Same-history exploration; equal-risk volatility-matched allocation
  and prospective confirmation remain outstanding.
- Separate days 1/2/3 mean absolute movement: 0.93/0.87/0.81 event ATR. Fifty day-2
  observations and 38 day-3 observations also follow a newer whipsaw. Without these,
  later movement averages 0.75/0.70 ATR. All three sessions share a direction in 22%
  of sequences; these descriptive figures have no matched persistence control.
- Eight runs complete, compile clean; controls reproduce existing primary ledgers,
  selected 1R arms exactly match control subsets, full native DD reconciles, all
  orders/positions stay within sessions. Independent minute replay matches both
  2R arms (859 RTL / 838 GG trades). Five focused tests pass.
- [Results/chart](baseline/whipsaw-native/RESULTS.md),
  [fixed specification](baseline/whipsaw-native/PROTOCOL.md).
  Full evidence: Reports/whipsaw_native_20261112/. No live settings changed.

## 2026-11-12: Review of the whipsaw follow-ups (forecast test and MT5 overlays)

- User asked for a check of the two follow-ups and an opinion: next-session trades seem to
  show an edge, but how could it be used? New script `python/review_whipsaw_native.py`; every
  check written down before its result was looked at. Same reused history: descriptive.
- The work holds up. Rebuilt with separate code: trades and net dollars of all eight native
  runs, the 174 / 403 sessions, every equity drawdown sample by sample from the raw equity
  files (equal to the cent), all 18 intervals. A full 2R simulation of every session gives
  the native 2R arm's next-session dollars exactly.
- What the next-session "edge" is. One contract already risks 1.65x the usual dollars per
  trade there ($91 / $100 against $56 / $59). At equal risk in the same year the trades are
  +0.07 R (RTL, -0.01 to +0.15) and +0.05 R (GG, -0.02 to +0.12) better. In dollars: RTL
  $8,195 = $3,171 normal for that risk + $5,024 "better trades" (-$5.5k to +$14.8k); GG
  $8,450 = $2,901 + $5,548 (-$4.4k to +$16.2k).
- Not established: the five best of 174 sessions hold 79% / 63% of that profit, RTL made 57%
  of it in 2026, positive years 8 / 6 of 11. With the whipsaw label shuffled among equally
  large days of the same year, 13% / 19% of shuffles earn as much. ES, YM, RTY (saved RTL and
  GG runs, own whipsaw days): +0.03 / +0.01, -0.03 / +0.01, +0.07 / +0.03 R, all intervals
  across zero.
- Not specific to whipsaw: as many days per year chosen by the follow-up's volatility-only
  forecast are followed by a move of 0.89 (flag 0.93) and by $11,872 RTL / $8,074 GG (flag
  $8,195 / $8,450); 88 of the 174 days are the same.
- Use. Extra contract: RTL's profit would have cost $7,079 of drawdown by trading larger
  every day, the overlay cost $7,721; GG $6,728 against $6,483. The largest single-trade risk
  and the worst swing inside one session are on next sessions for both strategies, so a second
  contract doubles them ($2.4k to $4.8k). 2R minus 1R per next session: RTL +$13 (-$19 to
  +$45), GG -$3; about -$1 on other sessions. Days 2-3: movement fades and direction does not
  carry (43% / 22% against 48% / 25% for all days). Shorts on next sessions: gross R 0.00 / -0.07.
- Opinion given: trade the session after a whipsaw day as normal (do not skip or cut it),
  treat the flag as a warning that dollar swings are about 1.6x, add no size and no 2R on this
  evidence. If more research is wanted, ask once whether trade quality rises with expected
  volatility, on all sessions, with ES/YM/RTY as replication.
- [Review](baseline/whipsaw-native/REVIEW.md), checks in baseline/whipsaw-native/review_checks.csv;
  4 new tests (62 whipsaw tests pass). Nothing in the two studies changed. No settings changed.

## 2026-11-16: RTL mirrored, a sell limit at the red candle's high

- User's idea: turn RTL around. Sell limit at the red M30 high, stop one candle range above,
  take profit at least the low. Asked for an MT5 EA and a replay. Rules and the expected
  result (a loss of about 0.05R per trade before costs) written down first:
  [protocol](baseline/rtl-sell-limit-fade/PROTOCOL.md).
- New tester-only EA `RTL_red_high_sell_limit` (`mt5/experts/shorts/`): RTL's candles, order
  lifetime, windows and flatten; `ExitMode` 0 = RTL's bar-close exit mirrored, 1 = a resting
  take profit at the low. Unlike the other EAs its trade windows default to 01:00-23:30.
- Answer: it loses in every period, before costs as well. One MNQ, $1.05, 2010-15 / 2016-19 /
  2020-Sep 2026: bar close -$12,812 / -$13,456 / -$33,082 (1 positive year of 17), take profit
  -$12,142 / -$15,619 / -$47,666 (none). RTL: -$7,496 / +$4,417 / +$38,400. Since 2016, 49
  stops for every 45 take-profits of the same size; with the bar-close exit 58% stops against
  33% targets averaging 1.62R. It is the other side of RTL's entry, plus costs.
- Checks: all 24,141 and 28,249 trades match a separate minute replay
  (`python/rtl_sell_limit_fade.py`, 8 tests). Filled only when price trades one tick through
  the limit, 2016-26 gets worse: -$54,676 / -$71,099 against -$46,537 / -$63,285.
- Found on the way: MT5 rejects a buy stop at or below the market but accepts a sell limit
  there and fills it at the market. 79 of those 324 trades were filled above their own stop
  and "stopped" below the fill, +$5,859 that no market pays. The EA skips such orders by
  default (`AllowOrderAtMarket = false`); two extra runs with MT5's handling also lose.
- [Results](baseline/rtl-sell-limit-fade/RESULTS.md). Evidence: Reports/rtl_sell_limit_fade_20261116/.
  No settings changed.
- Follow-up, same day: user asked for the sell limit only after signals that closed below
  VWAP - A20. Minute replay with the frozen labels (`python/rtl_sell_limit_fade_vwap.py`): still
  a loss in every period, -$4,153 / -$4,664 / -$5,299 (bar close) and -$3,333 / -$4,221 /
  -$3,170 (take profit) on about a quarter of the trades; 3 and 4 positive years of 17. Less bad
  per trade than the other signals since 2016, worse in 2010-15. Not pursued.


## 2026-11-16: RTL midpoint buy-stop experiment

- User confirmed high-low midpoint including wicks and buy stops only. Stop remains at the red low; original bar-close exit uses 1R from the new entry.
- Native comparison: 2016-19 / 2020-Sep 2026 midpoint -$4,433 / -$879, ordinary RTL +$4,417 / +$38,400. Pooled daily balance DD doubles, gross R weakens and costs consume the smaller risk.
- Original control ledger reproduced byte for byte; independent replay matches all 39,266 midpoint trades after startup. 10 midpoint tests plus 11 exit regression tests pass. Preliminary build preserved and excluded.
- [Results](baseline/rtl-midpoint/RESULTS.md), [protocol](baseline/rtl-midpoint/PROTOCOL.md), tester-only `RTL_midpoint`. No baseline or live changes.


## 2026-11-17: Extend NQ history and import a separate MT5 symbol

- Appended the October-November Databento download using the existing clock and
  roll rules: +44,040 bars, 5,556,005 total, through 2026-11-13 23:59.
- Imported as **`MNQcontDTBNT20261114`**, preserving the earlier symbols and dataset.
  Every historical byte and all roll dates are unchanged; every imported bar's
  timestamp, OHLC, volumes and spread passed exact MT5 read-back verification.
- Fixed mixed DBN/CSV integer-volume formatting and added its regression check.
  [Dataset location and evidence](reference/DATA_BUILD.md#nq-extension-imported-2026-11-17).

- Follow-up: rebuilt the matching VWAP/A20 file (193,254 M30 rows), installed both
  the new dated filename and the existing preset filename in MT5 Common Files.
  Historical labels match exactly; all rows independently reconstructed and
  both filenames loaded successfully through the native EA helper.

## 2026-11-17: RTL completed-week opposite-colour gate

- Tested the user-confirmed rule with a separate native MT5 EA: completed red
  week closes below the latest earlier green low -> halt; completed green
  closes above the latest earlier red high -> resume. Search beyond adjacent
  weeks; persistent state, cancel pending entries, retain normal position exits.
- Two runs on the newly extended MNQ history through November 13. One contract,
  $1.05: 2016-19 net $4,417 -> -$1,199; 2020-Sep2026 $38,400 -> $19,542.
  Pooled 2016-Nov13 net $40,011 -> $16,855; equity DD $6,584 -> $3,638.
  Skipped trades earned $23,156 net. Since 2020 through September, a baseline
  scaled to the same holding exposure earns about $4,007 more at virtually the
  same drawdown. Small October-November sample avoids $1,318 of losses.
- All 857 weekly decisions independently rebuilt; 25,832 historical baseline
  trades match; full minute replay matches 26,028 / 16,653 trades after startup.
  18 tests pass. Separate from the old adjacent-week experiment; no live changes.
- [Results](baseline/rtl-weekly-opposite-gate/RESULTS.md),
  [protocol](baseline/rtl-weekly-opposite-gate/PROTOCOL.md). No adoption case.

## 2026-11-18: Daily RTL with monthly VWAP screening

- User proposes daily candles as RTL signals, calendar month as VWAP session;
  explicitly holds positions across month-end and resets only VWAP.
- Native D1 control versus monthly VWAP minus daily A20 candidate gate, source
  exchange volume, normal buy-stop/low-stop/1R-close exits. Month-start stale
  labels pass as unknown, preserving the existing VWAP EA convention.
- 2016-19 net $861 -> $2,211; 2020-Sep2026 $11,213 -> $15,791, while recent
  equity DD increases $8,822 -> $9,948. Pooled 2016-Nov13 net $8,236 -> $17,235,
  DD $10,667 -> $10,389. Positive profit screen; does not avoid every selloff.
- Verified all 4,234 daily features, 524/454 trades and every candidate against
  original minutes; native equity reconciled, 7 tests pass. Raw roll jumps
  affect 28/20 held trades, so this is preliminary continuous-symbol evidence.
  No baseline/live changes and no conclusion yet about a daily gate on M30 RTL.
- [Results](baseline/rtl-daily-monthly-vwap/RESULTS.md),
  [protocol](baseline/rtl-daily-monthly-vwap/PROTOCOL.md).

## 2026-11-18: Apply the persistent daily VWAP gate to M30 RTL

- User requests D1 close below monthly VWAP - daily A20 -> halt M30 entries;
  any D1 close above -> resume, no candle-colour or previous-red breakout rule.
  State survives month-end; existing M30 exits and session flatten stay intact.
- Two native runs: 2016-Nov13 net $40,011 -> $22,838; equity DD $6,584 -> $7,185.
  Halted 348/2,808 sessions; skipped 2,087 trades worth +$17,173. Lower net in
  every year since 2016. The prior daily-trading gain did not transfer.
- Independently checked 4,234 features, 4,233 daily decisions and every trade
  after startup; baseline byte-identical, 11 tests pass. No live changes.
- [Results](baseline/rtl-m30-daily-vwap-gate/RESULTS.md),
  [protocol](baseline/rtl-m30-daily-vwap-gate/PROTOCOL.md).

## 2026-11-19: NQ volatility history, costs and a volatility-ramp halt

- User asked for a plot of NQ M30 candle ranges since 2010 with monthly OHLC
  (`python/plot_m30_range_history.py`): median range 3-4 pts in 2010-14, ~54 pts in
  2026, but 0.1-0.4% of price throughout; spikes 2011, 2015-16, 2018, 2020, 2022, 2025.
- Follow-ups on the RTL ledger ([results](baseline/volatility-regimes/RESULTS.md)):
  $1.05 is 0.19 R per trade in 2010-15 vs 0.02 R since 2020. At 2020s costs 2010-15
  is still flat (gross +0.006 R): costs make the loss, not the missing edge. 2016-19
  gross +0.08 R would have been profitable at recent costs.
- Adaptive size filter: smallest signal candles (<~0.5x typical) lose only through
  costs; largest are fine. No case for an adaptive cap; a minimum = a cost filter.
- Halting after a volatility ramp (prior 5 / prior 60 sessions) costs more profit than
  random skips; since 2020 ramp>1.2 cuts DD $5.8k -> $3.8k but net $38.5k -> $24.0k,
  worse net/DD than trading smaller. Rising vol does not reliably precede declines.
  Ledger omission only; no settings changed.

## 2026-11-19: RTL cost floor, native MT5

- User: historical costs are unknown; adjust for NQ-era costs; cannot trade smaller
  than one MNQ; test a cost-based minimum-risk filter natively.
- Cost sensitivity on the baseline ledger: at $0.50 per MNQ-equivalent 2010-15 is
  -$2,456 (vs -$7,496 at $1.05), 2016-19 +$7,809 (vs +$4,417); at $0 2010-15 is only +$2,126.
- [Cost floor](baseline/rtl-cost-floor/RESULTS.md): skip signals where $1.05 > 20/10/5% of
  risk (range < 2.625/5.25/10.5 pts). floor10: 2010-15 -$7,496 -> -$950, DD $8,254 -> $1,992;
  2016-19 $4,417 -> $5,646, DD +$32; 2020-26 -$219, same DD. Pooled $35.5k -> $43.0k,
  DD $8.8k -> $5.8k. Control byte-identical. Exploratory; no baseline change.
- MES follow-up (ledger): MES since 2020 pays 0.03-0.06 R per trade (18-36 tick candles),
  like NQ 2018-19, not NQ 2010-15. Its problem is no gross edge (-0.005 R). A tick-equal
  floor (>= 21 ticks) makes MES about break-even (2020-26 -$2,325), consistent with the
  2026-10-11 native ES width test. Small candles lose before costs on both instruments.


## 2026-11-23: Buy limit at every candle low

- Tested any-colour M30 limit at low, stop low minus range, resting TP high. User confirmed replacing unfilled orders every candle. Native MNQ, one contract/$1.05, usual session flatten.
- [Results](baseline/candle-low-buy-limit/RESULTS.md): 40,631 trades; full-history net -$47,366.55. Net -$17,374.65 / -$12,079.95 / -$17,911.95 by era; recent gross +$10.50, PF 0.972. Extra tick through entry and TP worsens results.
- All 40,619 trades after native startup match independent replay; ten tests pass. Fixed sparse one-tick-minute replay handling. New tester-only EA and reproducible analysis; no baseline changes.
- Follow-up: added `RiskReward` (default 1.0) for manual tester runs; nearest-tick target, unchanged stop. Compiled/installed; native 1R and 2.5R checks pass, 1R matches original after startup. Original study snapshot preserved.


## 2026-11-24: Abnormal green one-minute breakout

- Scanned all 5,556,005 extended NQ minutes for green range >=10x the mean of
  the previous 20 ranges. User confirmed immediate 1R TP; entry at completed
  signal high, stop one tick below low, one MNQ, $1.05 round trip.
- 2,395 raw detections; 492 continuous same-session eligible signals, 446 fills.
  348 eligible since 2016 meets the predeclared minimum: did not lower 10x.
- Python OHLC result +$972 / $2,425 marked DD, PF 1.054. Since 2016 +$1,223;
  2026 -$1,644. Largest winner +$1,202: removing it makes full-history net negative.
  Extra $2/trade leaves +$80. High-first path DD rises to $2,885.
- Independent raw-bar audit matches every signal, first entry, exit and equity DD
  in all three paths; 13 focused tests. This is a Python screen, not native MT5;
  spread not separately modeled. No defaults/live changes. Saved
  [results](baseline/abnormal-green-m1/RESULTS.md), protocol, chart and all ledgers.

## 2026-11-24: Excluding long wicks from abnormal M1 signals

- Defined full body as >=80% of high-low range before shape/results inspection;
  70% and 90% neighbours, exact wickless count. Of 446 original trades:
  243 / 170 / 92 pass 70 / 80 / 90%; 21 have no wicks at all.
- Full-history replays, same 10x signal and immediate 1R: 80% produces 171
  trades, +$56.95 net and $2,314.45 path DD. 70%: 246 trades, +$1,890.20;
  90%: 93 trades, -$876.65. Counts include newly available opportunities.
  No consistent benefit from stricter body thresholds; no best-threshold adoption.
- All three original controls exactly match; independent signal/first-entry/exit
  and path-DD checks pass for all 12 runs; 17 tests pass. Original files preserved. Python OHLC only,
  spread not separately simulated. [Results](baseline/abnormal-green-m1/WICK_RESULTS.md).

## 2026-11-25 GG close entry

[GG entry at the green close](baseline/gg-close-entry/RESULTS.md) earned $32,026.80 less than the high breakout over 2016–September 2026. Pooled maximum daily-close drawdown also rose by $2,021.40. The native high-entry control reproduced the archived GG ledger.

## 2026-11-26: RTL scale-in tests, every red, every green

- Four native tests of a second RTL contract: a buy limit at the red high after a confirming close
  ([results](baseline/rtl-retest-scale-in/RESULTS.md)), an add after a held retest
  ([lost after costs](baseline/rtl-retest-scale-in/SUCCESSFUL_RETEST.md)), an add on a fresh red
  breakout ([small](baseline/rtl-retest-scale-in/FRESH_SIGNAL.md)), and one independent contract per
  red breakout ([every red](baseline/rtl-retest-scale-in/EVERY_RED.md)): +$12.1k net, DD $5.8k to $8.4k
  in 2020-Sep 2026.
- [Every green](baseline/rtl-retest-scale-in/EVERY_GREEN.md), the same rule for GG: $72.2k vs $39.3k
  net, DD $5.3k to $16.2k, up to 8 contracts. Overlapping green breakouts stop out together.
  Both streams in one account: $122.8k, DD $19.9k, up to 10 contracts. Native run and minute
  replay match; all single-position GG fills are present.
- Every red/green is the trade stream that several one-contract accounts take when each signal
  goes to a free account. Holding it all in one account instead was compared in the
  account-management project. No baseline change.

## 2026-11-27: Why buy stops go unfilled, RTL equity by candle

- Over the full history 44.4% of the 87,557 every-red buy stops filled and 74.6% of the 89,134
  every-green ones. Red candles come in falling runs: 39.8% of red orders were replaced by the very
  next red candle, 13.5% by a later one, and 2.4% expired at the flatten. Gaps cause no misses in the
  tester. 379 red and 5,366 green signals placed no order because the next candle opened at or above
  the high. All 46 half-hour candles (01:00 to 23:30 chart time) give signals; the first-hour rule
  never fires because the data has no bars before 01:00. Added to
  [every green](baseline/rtl-retest-scale-in/EVERY_GREEN.md).
- [Candle equity page](baseline/rtl-retest-scale-in/candle_equity.html): every-red equity and closed-trade
  drawdown with a switch per signal candle and four periods. `python/build_candle_equity_data.py`
  writes its trade file to the every-red run folder and checks every period against the verified
  summary. Switching a candle off drops its trades; it does not re-run the order replacement.
- First check with it: candle rankings do not carry over. The rank correlation of per-candle net between
  2016-19 and 2020-Sep 2026 is 0.09. Dropping the 13 candles that lost in 2016-19 would have cut
  2020-Sep 2026 net from $50.5k to $47.0k. Treat per-candle differences as noise unless they hold out of sample.
- The candle equity page now also shows GG every green and RTL + GG in one account, each with its own 46
  switches. The data script checks both runs against their verified summaries and the pair against
  the one-account totals ($122,756.05, DD $19,941.85 in 2020-Sep 2026).

## 2026-11-28: M15 for big M30 signals

- After large November losses, tried trading an M30 signal over 100 points through its final M15
  candle (complete, same colour, at most 100 points), otherwise cancelling it.
  [Results](baseline/m30-m15-split/RESULTS.md).
- The worst single loss drops to about $200, but net falls: full history RTL -$9.9k, GG -$7.6k;
  2020-Sep 2026 -$7.4k and -$8.5k. Since 2020, trades from signals over 100 points earned $12.9k
  (RTL) and $8.0k (GG) on the baseline, against $4.5k and -$3.5k with the split.
- Other tries: an M15 entry with the M30 as fallback earned a little more than the baseline but can
  still take the largest losses; all-M15 trading made $3.7k (RTL) and -$17.0k (GG); an M15 stop
  alone lowers net. Skipping signals under 10 points brings 2010-16 near break-even (costs) and
  changes little since 2020. No baseline change.

## 2026-12-08: Midpoint entries after a high breakout

- User's idea: after the breakout, wait for a pullback and buy at the signal candle's midpoint, stop
  at its low. Three exits: a resting 1R target, the M30 close at 1R from the fill, and the
  breakout's own target. [GG results](baseline/gg-midpoint-retest/RESULTS.md),
  [close exits, RTL and the pullback table](baseline/gg-midpoint-retest/CLOSE_TARGETS.md).
- Every version earns far less than the breakout in 2016-19 and 2020-26. 2016-Sep 2026: GG -$19.3k,
  -$16.6k, +$6.8k; RTL (close exits) -$5.2k, +$0.7k; the breakouts +$43.0k and +$42.8k. The limit
  fills on the two thirds of breakouts that come back and misses the third that run straight to
  the target.
- On identical fills, the breakout's own target beats 1R from the fill by $21.4k (GG) and $5.8k (RTL).
- Side result: 78% of breakout trades that pull back to the midpoint lose after costs, against 56%
  of all. The table's script was added on 2026-12-09: `python/report_breakout_pullbacks.py`.

## 2026-12-09: What a pullback means, and moving the target after one

- Review of the pullback table: it is what a fair coin gives with these distances. From the high,
  2 in 3 reach the midpoint before the target (67% measured); from the midpoint, 3 in 4 then stop
  (75%); from there the high comes first 52% of the time and the low 47%. A pullback tells how the
  trade will probably end, not that what is left is bad. The rest of a pulled-back trade still
  earned money before costs: GG +$21.1k, RTL +$13.2k in 2016-Sep 2026 (the midpoint entry with the
  breakout's target). [Trade paths](baseline/trade-paths/RESULTS.md) found the same in October:
  +0.05R from -0.5R.
- User's idea: once at the midpoint, recompute the close target from there. Minute replay; the
  unchanged arm matches both native ledgers trade for trade. 1:1 from the midpoint (back to the
  high): GG $43.0k -> $21.3k, RTL $42.8k -> $34.3k, lower in every period with a higher drawdown.
  2:1: $36.7k and $37.4k. A stop at the midpoint: $10.3k and $21.6k. The closer the target, the
  higher the win rate and the lower the profit. Keep the original target.
  [Results](baseline/gg-midpoint-retest/PULLBACK_TARGETS.md).

## 2026-12-09 (later): Stop reversals, a third leg, and the combined curve

- [Reversal in one account](baseline/rtl-stop-reversal/RESULTS.md): when the RTL long stops, sell
  at the same price. It changes which longs trade; 2016-Sep 2026 net -$1.3k with the exact close
  exit, +$2.1k with the next ask.
- [Separate accounts](baseline/rtl-stop-reversal/INDEPENDENT.md): one short per stopped long, stop
  at the signal high, 1R close exit. The MT5 EA `RTL_reversed_short` matches all 14,170 shorts.
  Native net -$0.4k full history, +$8.3k since 2016, +$12.4k since 2020.
- [Third leg](baseline/rtl-stop-reversal/THIRD_LEG.md): when that short stops, a long at the high
  with the same stop and 1R close exit. +$13.0k full history, +$17.7k since 2020, losses before.
- Review: per unit of risk the third long equals RTL (+0.065R vs +0.075R before costs since 2016).
  Yearly differences are within chance (p = 0.45); $12.5k of its $17.7k since 2020 came in the last
  12 months; in 2022-23 it lost $3.1k while RTL made $8.3k.
- User sees the added legs as smoothing, not extra profit. Combined curve since 2016: drawdown in
  months of average profit 17.4 (one account), 14.7 (two), 14.7 (three); the short does it. Losing
  months 32% -> 48%, longest spell below a high 906 -> 1,577 days. In RTL's ten deepest declines
  the added accounts gained $17.5k, all in three 2025-26 declines; the other seven cost $1.4k. The
  three-account book's worst decline (2023, -$7.8k) came while RTL was flat. Before 2016 all three
  lost together. One tick of slippage per stop fill: three-account DD $14.0k vs RTL $6.0k since 2016.
  Script `python/rtl_third_leg_review.py`. No baseline change.

## 2026-12-10: Small close targets, GG vs RTL at RR 0.1

- User ran GG at RR 1 and 0.1 and RTL at 0.1 in MT5 (`MNQcontDTBNT20261205`, 2020 to the end of
  data) and asked why GG collapses at 0.1 while RTL holds up. The minute replay matches the native
  GG ledgers trade for trade and all three reports exactly. The RTL 0.1 ledger had been
  overwritten by the GG run (same file name), so the replay stands in for it.
- The runs had `UseCandleRangeFilter=true, MaxCandleRange=20000`. On this symbol (point 0.01) that
  is a 200-point cap, found when the replay had 79 extra GG trades. `simulate_m30_ea` got an optional
  `candle_range` argument for it (off by default). The cap caught 2 M30 bars before 2020, 239 in
  2025 and 404 in 2026 so far; since 2020 it costs RTL 1 $6.5k.
- RR is a bar-close target, so 0.1 means "leave after the first M30 close in profit": two-thirds
  of those exits come right after the fill bar, averaging +0.6R.
- RTL's buy stop is two-thirds of a candle above the signal close and fills in a rally (median 16
  minutes); by the fill bar's close RTL has 0.02-0.03R more than GG in both periods. GG fills in a
  median 2 minutes and earns most of its edge afterwards, which the early exit gives up.
- Since 2020 net: GG $0.9k at 0.1 vs $32.2k at 1; RTL $26.6k vs $29.7k with half the drawdown
  ($3.6k vs $7.3k). In 2016-19 both lose at 0.1 after costs (RTL -$2.1k vs +$4.4k), because
  candles were 10-12 points against 37-42 since 2020. RTL 0.1 beat RTL 1 in 4 of 7 years since
  2020 and 0 of 4 before. User's idea of two RTL 0.1 contracts: $53.2k / $7.2k DD since 2020,
  -$4.3k / $8.7k DD in 2016-19. [Results](baseline/small-targets/RESULTS.md). No baseline change.

## 2026-12-11 · RTL split exits and optional second leg

Recorded the split-exit tests at the user's $0.51 per side per contract. In 2020–December 4, 2026, closing both contracts at 0.1R earned $54,099 with $7,066 maximum realized drawdown. Moving the runner to entry after a 0.1R partial earned $55,609 with $7,799 drawdown. The runner stopped under the breakeven rule after 5,123 of 7,240 partials. The EA's second-leg switch reproduced the one-contract control when off and the earlier native breakeven ledger when on. [Full comparison, earlier period and manual presets](baseline/small-targets/RTL_SPLIT_EXITS.md)

## 2026-12-11: Small targets, RTL and GG at the same clock time after the fill

- The 12-10 edge profile marks trades at M30 closes, but RTL fills later in its bar (a median 21
  minutes left against 28 for GG), so RTL had been open for less time at each mark.
  `python/small_targets_equal_time.py` marks every RR 1 trade 1 to 240 minutes after its fill.
- Since 2020 RTL leads GG by about 0.02R from 15 to 60 minutes (session-resampled 95% interval
  above zero up to 30 minutes, just touching zero at 60); GG catches up by 240 minutes. 2016-19
  points the same way but is not conclusive on its own. The share in profit and the share stopped
  are the same for both at every mark, so RTL's lead is in size, not in how often.
- Prompted by the user's intuition that RTL, having already rallied from the signal low to the
  high, should turn down sooner. It doesn't: the move carries on briefly, then slows. User's
  summary: RTL's move is more finished at entry, GG's more started. No baseline change.
  [Results](baseline/small-targets/RESULTS.md)

## 2026-12-13: RTL continuation after GG breakouts, reviewed and revised

- The user asked why RTL still pays at 1R if its move is more finished at entry, and whether
  everything after its first close in profit is really a GG trade. Commit ecae416 answered by
  splitting RTL's extra holding profit at the next GG fill (74.5% after it, 99.7% in the
  red-then-green sequence).
- Review: the numbers reproduce, but the split is grouping arithmetic. Trades that fill GG gain
  up to the fill by construction and the rest mostly lose. Shuffled fake levels split the
  dollars similarly, and the before total's interval runs from -$7.4k to +$13.2k. 167
  continuations could not have had a GG order.
- Added 2016-19 and a same-clock-time control. Holding adds $1.90 (2016-19) and $2.03 (since
  2020) per continuation, against $0.88 and $1.10 for a long held at the same clock times. The
  difference includes zero in both periods. GG is long during 72-74% of the holding time.
- GG was long about 56% of the same clock windows on other dates. The exact green high
  fell inside the range from 5,000 shuffles using the same eligible orders and lifetimes
  in both periods. The return beyond market drift remains unresolved.
  [Results](baseline/rtl-gg-continuation/RESULTS.md)

## 2026-12-13 · Two-contract portfolios and merge rules

- Added the independent RTL 0.1R + RTL 1R comparison. Since 2020, replacing the 1R leg
  with GG raised net profit by $2,574.80 and cut maximum joint equity drawdown by
  $2,706.74. The ranking on net/DD reversed in 2016–19.
- Reproduced the October two-way fill observation. Its difference shrank at order
  submission. The cross-market screen passed on positive signs in RTY and YM, though
  only RTY stayed positive at submission. The six native reports supplied all fills.
- The gated GG rule beat both 1R strategies together only in 2016–19. The hand-off
  missed in both periods. No baseline change. [Protocol](baseline/rtl-gg-continuation/MERGE_PROTOCOL.md)
  · [Portfolios and order replays](baseline/rtl-gg-continuation/PORTFOLIOS.md)

## 2026-12-13 · Independent RTL and GG in one MT5 test

- Built and installed the M30 netting tester with separate buy stops, protective
  sell stops, close thresholds and re-entry for each leg. Added chart labels,
  optional per-leg export and an equity summary at $0.51 per side.
- Verified two native combined periods, two recent single-leg controls and a repeat
  of the recent combined test. All 40,558 combined trades matched the individual
  replay lists at minute precision. Both single-leg exports matched their rows in
  the recent combined run exactly. [Manual guide and checks](baseline/rtl-gg-continuation/MT5.md)

## 2026-12-13 · Portfolio checks by year, cost and native run

- Added two contracts of one strategy as a control. Since 2020, RTL 0.1R + GG 1R
  (8.52) beat two RTL 0.1R contracts (7.44). Through 2025 GG and RTL 1R were equally
  good partners for RTL 0.1R (8.65 against 8.63). The full-period gap comes from the
  2026 January–March decline.
- Year by year from flat, RTL 0.1R + GG 1R had a 12–42% smaller drawdown than
  RTL 1R + GG 1R in all 7 years since 2020 and earned more in 4. It earned less in
  all 4 years of 2016–19. With a full tick of slippage per side, the drawdown was
  smaller in 5 of 7 years and RTL 1R + GG 1R led over 2020–2025 (4.84 against 4.61).
- The 2016–19 failure is mostly NQ's price level: candles were a similar share of
  the price, but the fixed fee was 0.06R–0.14R per RTL 0.1R trade, against 0.012R in
  2026. A fee scaled to the 2026 level still left RTL 1R + GG 1R ahead (5.03 against 4.29).
- Recorded the manual MT5 runs. RTL 1R + GG 1R earned $62,582.24 with $11,986.30
  drawdown after fees. Every completed EA summary matched the replay to the cent.
  Five runs with 0.1 in `RTLLots` stopped at the start. No baseline change.
  [Portfolios](baseline/rtl-gg-continuation/PORTFOLIOS.md#year-by-year)
  · [MT5 runs](baseline/rtl-gg-continuation/MT5.md#verified-native-results)

## 2026-12-14 · Move GG’s stop to entry at a profitable RTL target exit

- Committed the [independent breakeven tests](baseline/rtl-gg-continuation/BREAKEVEN.md)
  and tested a [linked stop](baseline/rtl-gg-continuation/LINKED_BE.md) with
  RTL at 0.1R and GG at 1R. Both legs must be above their own fills at the sale.
- Since 2020, avoided losses and missed targets on matching entries left
  +$818. GG trades held to session close under the original rule accounted
  for −$7,858 and changes to entry opportunities for −$833.46 after fees.
- Linked net/DD fell from 8.52 to 8.07 since 2020 and from 0.41 to −0.04 in
  2016–19. MT5 matched the linked replay at both cost levels. The original
  settings remain the default.

## 2026-12-14 | RTL and GG in one NT8 simulation strategy

- Added [RTL_GG_Independent](../nt8/README.md) with one contract per signal,
  independent stops and completed M30 close exits. The default pair uses
  RTL 0.1R and GG 1R.
- The script compiled against the stock NT8 assemblies. Offline tests matched
  all 25,823 recent and 14,735 earlier MT5 trades and both maximum equity
  drawdowns. Synthetic tests covered delayed cancellations and cutoff fills.
- Native NT8 simulation remains the next check. Verify that one leg can
  exit and re-enter while the other keeps its original stop.

## 2026-12-17 | RTL sizing before the 0.1R and 1R split

The 30% MAE sizing rule allowed both contracts on all 10,764 entries with profits retained since 2020. A fixed $750 allowance dropped 19 runners and added eight entries, raising net by $357.06 with the same $10,665.36 realized drawdown. Starting fresh on November 2 dropped two runners and improved net by $782.04 through December 4. [Native results and tester settings](baseline/small-targets/RTL_SPLIT_EXITS.md#sizing-the-runner-before-entry)

The $25,000 run used a fixed $450 gross allowance. It entered one MNQ on 443 signals and two on 10,504. Net reached $50,701.48 with $9,681.55 maximum realized drawdown per account. The advantage over always splitting came in 2026, after trailing by $2,062.86 through 2025. [Yearly breakdown](baseline/small-targets/RTL_SPLIT_EXITS.md#fixed-450-per-25000-account)

## 2026-12-17 | Independent RTL re-entry on one or two accounts

With one shared $450 allowance, the fast leg entered 3,248 times while a 1R runner was open. Independent entries earned $56,676.06 after fees with $9,806.47 maximum equity drawdown. The original split earned $50,701.48 with $9,775.53 equity drawdown. Separate $450 allowances earned $377.18 more than the independent shared account and took up to $798 combined stop risk. [MT5 checks, examples and preset](baseline/rtl-gg-continuation/RTL_INDEPENDENT.md)
