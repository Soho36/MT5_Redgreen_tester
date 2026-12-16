# How much does RTL cancellation overlap the far-below VWAP filter?

**About nine out of ten canceled orders already failed the VWAP test.**
The reverse is less common. For 1R since 2020, 389 of the 2,943 original
far-below trades matched a canceled order (13.2%). The two rules largely
identify the same circumstances for cancellation, but VWAP acts more broadly.

[Far below](../rtl-vwap/REPLAY_PROTOCOL.md) means the red M30 close is strictly
below the session's minute HLC3 VWAP minus the mean of the last 20 M30 true
ranges, including the red bar. This blocks submission. The [3× cancellation](RESULTS.md)
requires six bars of decline and a subsequent green with a lower, still tradable
high. It removes the unfilled red order at that later decision. Each replay
keeps ordinary order maintenance, one MNQ, the 200-point cap, usual hours and
$0.51 per side. The original October study used different dates, cap and fees.

| Period | Exit | Far below / canceled orders | Far below / canceled orders matching original fills |
|---|---|---:|---:|
| 2016–19 | 0.1R | 634 / 709 | 238 / 265 |
| 2016–19 | 1R | 625 / 695 | 234 / 258 |
| 2020–Dec 4, 2026 | 0.1R | 1,018 / 1,140 | 399 / 447 |
| 2020–Dec 4, 2026 | 1R | 1,005 / 1,122 | 389 / 434 |

Match on red order submission time. In the recent 1R run the 389 matching
far-below fills lost $5,959.28. The other 45 lost $818.40. Actual strategy
changes include the effect of freeing the entry slot for other orders.

## January 2020 through December 4, 2026

| Exit | Rule | Net | Max equity drawdown | Net / DD |
|---|---|---:|---:|---:|
| 0.1R | Original | $27,049.52 | $3,635.50 | 7.44 |
| 0.1R | Cancellation | $29,792.28 | $3,790.46 | 7.86 |
| 0.1R | VWAP | $23,314.20 | $4,030.50 | 5.78 |
| 0.1R | Both | $24,617.48 | $3,779.48 | 6.51 |
| 1R | Original | $30,003.72 | $7,562.52 | 3.97 |
| 1R | Cancellation | $35,368.78 | $6,859.68 | 5.16 |
| 1R | VWAP | $39,289.28 | $6,761.64 | 5.81 |
| 1R | Both | $39,700.24 | $6,510.62 | 6.10 |

Adding cancellation to VWAP raised recent 1R net by $410.96, versus $5,365.06
without VWAP. At 0.1R the gain was $1,303.28 versus $2,742.76. In 2016–19
the incremental changes with VWAP were +$118.32 and −$106.16 respectively.
Paired monthly 95% resampling intervals for adding cancellation to VWAP include
zero in both periods at both exits. The recent intervals span −$1,404 to
+$2,325 at 1R and −$88 to +$2,807 at 0.1R. This is exploratory evidence on
reused history. It cannot establish a separate predictive effect.

[Reproduce the comparison](../../../python/analyze_rtl_decline_vwap.py) after
the decline study. The Python replay matches both original and cancel-only
ledgers. The VWAP rebuild matched all 191,781 archived bars through September
2026 for VWAP, average range and far-below status. The four combinations
were replayed independently for each exit. See `Reports/rtl_decline_vwap/`
for summary, order overlap and cancellation logs.
