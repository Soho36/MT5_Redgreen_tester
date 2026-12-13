# Moving GG’s stop to entry when RTL takes profit

December 14, 2026 · [Tester guide](MT5.md) · [Independent BE triggers](BREAKEVEN.md) · [Replay](../../../python/analyze_rtl_gg_linked_be.py)

**Keep the link off by default.** Since 2020, protecting GG at profitable RTL
exits lowered maximum equity drawdown by $590.32 (8.4%) and reduced net profit
by $7,873.46 (13.2%). In 2016–19, drawdown rose and net profit turned negative.
The linked rule did beat all four independent GG breakeven triggers on net
profit per dollar of drawdown in the recent period. None beat leaving GG’s
original stop in place across both periods.

## Rule tested

Run one MNQ contract on RTL with a 0.1R close threshold and one on GG with a
1R threshold. Each retains its own entry, initial risk and target.

1. RTL reaches its threshold on a completed M30 close. On the next bar’s
   first quote, require the actual target sale price to exceed RTL’s own fill.
   Stops, session exits and sales at or below entry do not qualify.
2. GG must already have been open before that quote. Its bid must be
   strictly above its own fill. A GG stop or target on this quote takes
   priority. A new GG fill on this quote cannot qualify.
3. Move GG’s sell stop to GG’s fill once. If GG was underwater or flat at
   the sale, a later recovery by itself does nothing. A subsequent profitable
   RTL target sale can qualify. GG can re-enter normally after a stop.

Both profit checks are before fees. A stop filled at entry costs $1.02 at
the standard fee. The average entry of the combined MT5 position never enters
either check.

## Results

The table shows combined net profit, maximum equity drawdown including open
positions and their ratio. Charge $0.51 per side when each contract trades.
The last column adds one tick of costs per round trip, raising each side to
$0.76 while keeping fills fixed.

| Period | GG stop | Net profit | Max equity DD | Net / DD | Net / DD with extra tick |
|---|---|---:|---:|---:|---:|
| 2016–19 | Original | $1,936.30 | $4,708.66 | 0.41 | −0.54 |
| 2016–19 | Linked | −$266.08 | $6,392.00 | −0.04 | −0.67 |
| 2020–25 | Original | $57,095.54 | $6,599.11 | 8.65 | 6.50 |
| 2020–25 | Linked | $45,022.10 | $6,353.25 | 7.09 | 4.93 |
| 2020–Dec 4, 2026 | Original | $59,628.04 | $7,002.39 | 8.52 | 6.14 |
| 2020–Dec 4, 2026 | Linked | $51,754.58 | $6,412.07 | 8.07 | 5.37 |

The linked rule gained $4,199.98 over the original in January through
December 4, 2026. That offset part of the $12,073.44 shortfall through 2025.
The 2020–25 rows are a subset of the recent test. This is an exploratory
comparison on previously studied history.

As a separate Python check, require **both** legs to have earned more than
the $1.02 round-trip fee at the sale. The stop still moves to the GG fill.
Net profit was −$156.28 with $6,373.96 drawdown in 2016–19 and $51,332.12
with $6,412.07 drawdown since 2020. The conclusion was the same.

## What happened to the protected trades?

Since 2020 the rule moved GG’s stop 4,135 times. It filled at entry 2,677
times. Of those stops, 2,308 had a matching trade in the original run on
submission, entry time, fill and initial stop. The two versions shared 11,073
GG entries in all. RTL’s 14,324 trades were unchanged.

| What the original trade did | Matching GG trades stopped at BE | Change in net profit |
|---|---:|---:|
| Fell to its original stop | 1,177 | +$96,702.00 |
| Recovered to a 1R target exit | 822 | −$95,884.00 |
| Stayed open to session flatten or fallback | 309 | −$7,858.00 |
| **All affected matching entries** | **2,308** | **−$7,040.00** |

The avoided stops and missed targets left a gain of **$818**. The remaining
309 positions collectively earned $7,858 before fees by staying open until
the session exit. Fees were identical on matched entries.

Earlier exits also changed which signals could trade. GG added 2,024 entries
and skipped 426, taking 13,097 trades versus 11,499. These changes cost
another $833.46 after fees. Together the two effects account for the $7,873.46
shortfall. The 369 BE stops without a matching entry are included in the
changed trades.

In 2016–19 the stop moved 2,301 times and filled 1,478 times. On matching
entries, 636 avoided losses saved $13,959.50, 444 missed targets cost
$14,041.50 and 190 session exits cost $1,458.50. Changed entries cost
$661.88 after fees.

## Manual MT5 check

Use [the usual M30 settings](MT5.md#first-manual-run) and reset the inputs.
Set **GG to BE on profitable RTL target if GG is in profit** to true
(`GGBeOnRTLProfit`). Leave both independent triggers at zero. Keep
`RTLExitR=0.1`, `GGExitR=1` and both contract counts at one. Switch the
link off to compare. Try these examples in chart time.

- **May 7, 2025.** GG bought at 19,987.50. RTL sold at 20,014 at 11:00.
  GG exited at entry at 11:09, avoiding the $66.50 loss at 15:08.
- **May 8, 2025.** GG bought at 19,950. RTL sold at 19,966.25 at 02:30.
  GG exited at entry at 02:43. With the original stop it sold at 20,027.50
  at 04:00 for a $155 gross gain.
- **January 2, 2025.** GG bought at 21,123.75. RTL sold at 21,156 at 22:30.
  GG exited at entry at 22:37. The original trade stayed open to 23:30 and
  earned $156 gross without reaching its close target.

## Reproduction

After preparing the [reference ledgers](../small-targets/RESULTS.md#reproduction),
run the following from the repository root.

```powershell
.\venv\Scripts\python.exe python\analyze_rtl_gg_linked_be.py
```

The script verifies the two independent legs, replays new GG orders on the
same modeled quotes and writes `linked_gg.csv` with activation times and
`comparison.csv` to `Reports/rtl_gg_linked_be_20261214/`.

The native nonvisual runs used `MNQcontDTBNT20261205`, M30, 1 minute OHLC,
no delay and a 200-point signal cap. The early test ran from 2016.01.01 to
2020.01.01, the recent one from 2020.01.01 to 2026.12.05. To dates are exclusive.
At both cost levels the linked replay matched MT5 on all 15,629 early and
27,421 recent trades, including entry and exit minute, initial stop, target,
prices, reason and profit. Stop counts, combined net and maximum equity DD
also matched. The disabled and independent GG 0.5R recent exports were
byte-identical to their pre-change versions.

For native checks, copy the per-leg exports into the same local folder as
`<prefix>_trades.tsv` and the Journal’s BE and result lines as UTF-8
`<prefix>.txt`. Use `linked_early` or `linked_recent` and append `_tick` for
$0.76 per side. The recent disabled control uses `linked_recent_off`.
