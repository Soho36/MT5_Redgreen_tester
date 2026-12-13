# Moving one leg’s stop to breakeven

December 13, 2026 · [Tester guide](MT5.md) · [EA](../../../mt5/experts/RTL_GG_Independent.mq5) · [Replay](../../../python/analyze_rtl_gg_breakeven.py)

**Keep both triggers at zero for RTL 0.1R + GG 1R.** All four GG triggers reduced
net profit per dollar of maximum equity drawdown in both periods. At 0.25R the
recent drawdown fell by $226.54, while net profit fell by $11,927.70. At 0.5R
profit fell and drawdown rose. These comparisons reuse the same NQ history.

## What the inputs do

The [earlier RTL experiment](../small-targets/RTL_SPLIT_EXITS.md) bought two
contracts on one fill. It sold one after a +0.1R M30 close and moved the runner’s
stop to that fill. The runner still aimed for a +1R close.

In these tests each strategy has its **own entry and stop**. A profitable RTL exit can
occur before GG enters, or while GG is underwater. Neither leg moves the other’s
stop. Each trigger applies to that leg’s full size, with no partial sale or
extra contract.

The [linked stop experiment](LINKED_BE.md) separately tests moving GG’s stop
to entry only if GG is in profit when RTL sells at a profitable target.

| Manual test | RTLExitR | RTLBeTriggerR | GGExitR | GGBeTriggerR |
|---|---:|---:|---:|---:|
| Original pair | 0.1 | 0 | 1 | 0 |
| Watch GG move at half its risk | 0.1 | 0 | 1 | 0.5 |
| Hold both to 1R | 1 | 0 | 1 | 0 |
| Apply the old runner rule to RTL alone | 1 | 0.1 | 1 | 0 |

Use one contract per leg. Zero disables the move. An enabled trigger must be
positive and below that leg’s exit threshold. For example, a +1R close already
exits a 1R leg. To use +1R as the trigger, set a higher exit threshold.

1. Measure 1R from the leg’s actual fill down to its original signal low.
2. Wait for a **completed M30 close** at or above fill + trigger × 1R. A wick
   alone does nothing. A full target on that close takes priority. Existing
   orders and session cutoffs still have their usual priority.
3. At the next bar’s first quote, move only that leg’s sell stop to its fill.
   If the bid is already at or below entry, sell at the available bid. The
   original target stays fixed. The leg can enter again after it exits.

In visual mode the panel shows **(BE)** beside the active stop. In the TSV,
`sl` keeps the original low. The exit reason is `breakeven` for a moved stop
fill and `breakeven_gap` for an immediate sale. At $0.51 per side, a fill at
entry loses $1.02 per contract. On August 5, 2022 at 08:00, the 0.1R GG rule
sold at 13,371.50 against a 13,372 entry, losing $2.02 including fees.

## Two visual runs

Use the [usual settings](MT5.md#first-manual-run) with GG’s trigger at 0.5,
then repeat with zero. Use the following day for the exclusive To date.
Times are chart times. These amounts compare just the indicated GG trades.

- **May 20, 2025.** GG bought at 21,452 at 08:02. The stop moved at 08:30
  and filled at entry at 08:46. The original stop filled at 21,426 at 08:58.
  Moving it saved $52.
- **May 2, 2025.** GG bought at 19,912.75 at 12:41. The stop moved at 13:30
  and filled at entry at 14:32. The original trade recovered and sold at
  20,095.75 at 16:00. Moving it cost $366.

## Testing GG while RTL exits at 0.1R

One MNQ per leg, $0.51 per side. Equity includes open trades at each modeled
quote and fees when each side trades. The additional tick costs $0.50 per
round trip, split equally between entry and exit, with fills held fixed.
All figures below use each strategy’s new sequence of trades after a stop.

| Period | GG trigger | Combined net | Max equity DD | Net / DD | Net / DD with extra tick |
|---|---:|---:|---:|---:|---:|
| 2016–19 | Off | $1,936.30 | $4,708.66 | **0.41** | −0.54 |
| 2016–19 | 0.10R | −$3,475.78 | $8,365.46 | −0.42 | −0.81 |
| 2016–19 | 0.25R | −$2,219.70 | $7,072.74 | −0.31 | −0.79 |
| 2016–19 | 0.50R | $387.98 | $6,161.72 | 0.06 | −0.62 |
| 2016–19 | 0.75R | $850.38 | $5,866.28 | 0.14 | −0.59 |
| 2020–Dec 4, 2026 | Off | $59,628.04 | $7,002.39 | **8.52** | 6.14 |
| 2020–Dec 4, 2026 | 0.10R | $38,251.40 | $6,755.15 | 5.66 | 2.98 |
| 2020–Dec 4, 2026 | 0.25R | $47,700.34 | $6,775.85 | 7.04 | 4.60 |
| 2020–Dec 4, 2026 | 0.50R | $47,185.66 | $7,188.86 | 6.56 | 4.40 |
| 2020–Dec 4, 2026 | 0.75R | $52,498.72 | $7,827.08 | 6.71 | 4.75 |

Over 2020–25, the original pair scored 8.65 and the best GG trigger
among the four scored 6.00. All versions lost money in 2016–19 under the
extra tick of costs.

### Why the 0.5R trigger lost $12,442.38 since 2020

GG moved its stop 4,196 times. It filled at entry 2,045 times. Of those,
1,856 had the same submission, entry time, fill and original stop in the
unmodified run. For these entries we can see what the original trade did next.

| Original outcome | Shared entries stopped at BE | Change in combined net |
|---|---:|---:|
| Hit original stop | 991 | +$74,614.50 |
| Recovered to target exit | 682 | −$80,166.50 |
| Session close or fallback | 183 | −$5,663.50 |
| All shared entries | 1,856 affected | −$11,215.50 |
| Different entries after earlier exits | 1,343 added, 374 skipped | −$1,226.88 |
| Total | | **−$12,442.38** |

The 682 recoveries paid more than the 991 avoided losses cost. Earlier
exits also changed which signals could trade. The last component includes
the fees on 969 additional trades. RTL’s trade list stayed unchanged.

## Applying the old rule to RTL

With **both targets at 1R**, move RTL to entry after a 0.1R close and leave
GG unchanged. This tests the old runner by itself. There is no second RTL
contract to bank the early gain.

| Period | RTL BE | Combined net | Max equity DD | Net / DD | Net / DD with extra tick |
|---|---|---:|---:|---:|---:|
| 2016–19 | Off | $8,428.90 | $3,991.45 | 2.11 | 0.38 |
| 2016–19 | 0.1R | $3,261.72 | $4,335.70 | 0.75 | −0.41 |
| 2020–Dec 4, 2026 | Off | $62,582.24 | $11,986.30 | 5.22 | 4.05 |
| 2020–Dec 4, 2026 | 0.1R | $63,041.10 | $9,553.72 | 6.60 | 4.89 |

This cut recent drawdown by $2,432.58, but hurt both measures in 2016–19.
Its recent 6.60 still trails the original 0.1R RTL exit paired with GG at 8.52.
Over 2020–25, before adding 2026, the RTL runner scored 8.82 against 8.65
for the original pair. The ranking depends on the dates.

## Reproduction and checks

Use [the reference ledgers](../small-targets/RESULTS.md#reproduction), then run
from the repository root.

```powershell
.\venv\Scripts\python.exe python\analyze_rtl_gg_breakeven.py
```

The script takes just the runner’s execution path from the split replay.
It discards the partial fill, records the activation time and charges for
one entry and one exit. It compares all three unchanged legs to the original
ledgers, prints the matched-entry breakdown and writes `comparison.csv` and
the GG ledgers to `Reports/rtl_gg_be_20261213/`.

Eight nonvisual MT5 runs on `MNQcontDTBNT20261205`, M30, 1 minute OHLC,
matched on all 178,408 trade rows across runs, including submission, entry
and exit minute, prices, initial stop, target, reason and profit. Journal
net and maximum equity DD matched to the cent. The recent disabled export
was byte-identical to the previous EA’s. The 0.25R and 0.75R thresholds,
extra-tick costs and 2020–25 subset were checked in Python only.

For optional native verification, put each Common/Files export in the same
report directory as `rtl_gg_be_20261213_<period>_<tag>_trades.tsv`. Save
the Journal summary as UTF-8 with the same prefix ending in `.txt` to check
net and drawdown. Dates below exclude the To date.

- `early` runs from 2016.01.01 to 2020.01.01. `recent` runs from 2020.01.01
  to 2026.12.05. Both include `10` and `50` for the GG 0.1R and 0.5R
  triggers, and `rtl` for the RTL runner in the last input row above.
- The recent period also includes `off` for the original pair and `both`
  for a check that overlapping positions can move their own stops. In
  `both`, both exits are 1R and the RTL and GG triggers are 0.1R and 0.5R.
