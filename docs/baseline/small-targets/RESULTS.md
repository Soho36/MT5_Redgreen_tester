# Small close targets: why GG falls apart at RR 0.1 and RTL doesn't

December 10, 2026 · Exploratory, Python minute replay checked against three native MT5 runs ·
[Baseline studies](../README.md)

## Question

The user ran GG at RiskReward 1 and 0.1, and RTL at 0.1, in MT5 (`MNQcontDTBNT20261205`, M30,
1-minute OHLC, January 2020 to the end of data on 4 December 2026). At RR 1 the two are about
equal. At 0.1, RTL kept most of its profit with half the drawdown, while GG fell to about breakeven
after costs. Why?

## Answer

- **RR 0.1 is not a 0.1R take profit.** The EA leaves at the next bar's first quote after an M30
  bar **closes** at least 0.1R above the fill. About 65% of those exits come right after the fill
  bar itself closes, and on average they leave at about +0.6R. So RR 0.1 really means "get out at
  the first bar close in profit". That is why the reports show average wins of about $40 against
  losses of about $70, not 1 to 10.
- **That keeps what a trade earns in its first bar and gives up the rest.** RTL earns a large part
  of its edge inside the fill bar. GG earns most of its edge in the bars after it.
- **Why the timing differs:** a red candle closes near its low, so RTL's buy stop at the high is
  about two-thirds of the candle away. It fills only when price is already rallying hard: median 16
  minutes after the order. A green candle closes near its high, so GG's buy stop is only a fifth of
  the candle away and fills within a median 2 minutes, with no push needed. GG's edge is the trend
  carrying on over the next hours, and a first-close exit throws that away.
- **Exiting early also frees the single position for more trades.** Since 2020 GG took 47% more
  trades and RTL 33% more. RTL's extra trades were as good as its usual ones. GG's earned less than
  their costs. In 2016–19 the extra trades were about equal for both, so this part may be specific
  to the recent years.
- **RTL at 0.1 is not better than RTL at 1 everywhere.** In 2016–19 it lost $2,141 after costs
  where RTL 1 made $4,417, and its drawdown was twice as large. Signal candles averaged 10–12
  points then, against 37–42 since 2020, so the $1.05 cost took more than the whole gross profit
  of the small-target trades. Since 2020, RTL 0.1 beat RTL 1 in 4 of 7 years. In 2016–19 it beat
  it in none.

## Rules

Both strategies as in the user's runs: buy stop at the signal candle's high (red for RTL, green
for GG), stop at its low, no run cap, no VWAP gate, one MNQ ($2 per point), flatten at 23:30 with
the fallback and early-close calendar, 01:00–23:30 entry windows. The target check runs at each new
M30 bar: if the previous bar closed at or above fill + RR × (fill − signal low), sell at that bar's
first quote. $1.05 per round turn is deducted here, not in MT5.

The user's runs had the candle-range filter on: `MinCandleRange=1`, `MaxCandleRange=20000`. On this
symbol a point is 0.01, so that is a **200 NQ point cap**: after any M30 bar wider than 200 points
(or with no range at all), pending orders are cancelled and none is placed. The project baseline normally runs without it.
The replay applies it; [the last section](#the-200-point-candle-cap) shows the difference.

## Results

Net after $1.05 per trade, one MNQ.

| Strategy | RR | 2010–15 | 2016–19 | 2020–Dec 2026 |
|---|---:|---:|---:|---:|
| GG | 0.1 | −$10,619 | −$2,915 | **+$889** |
| GG | 0.2 | −$9,825 | −$1,056 | +$822 |
| GG | 0.3 | −$9,047 | −$370 | +$7,014 |
| GG | 0.5 | −$8,244 | +$119 | +$15,282 |
| GG | 1.0 | −$5,150 | +$3,636 | **+$32,234** |
| RTL | 0.1 | −$10,610 | −$2,141 | **+$26,620** |
| RTL | 0.2 | −$10,521 | −$774 | +$27,181 |
| RTL | 0.3 | −$10,013 | −$30 | +$24,208 |
| RTL | 0.5 | −$9,237 | +$771 | +$18,337 |
| RTL | 1.0 | −$7,481 | +$4,417 | **+$29,681** |

GG gains steadily as the target moves out. RTL is flat from 0.1 to 0.3 since 2020, dips at 0.5 and
recovers at 1. Everything loses before 2016.

The four runs in detail. Mean R is before costs. Drawdown is the net closed-trade drawdown.

| | GG 0.1 | GG 1.0 | RTL 0.1 | RTL 1.0 |
|---|---:|---:|---:|---:|
| **2020–Dec 2026** trades | 16,961 | 11,499 | 14,324 | 10,764 |
| Mean R per trade | +0.026 | +0.064 | +0.050 | +0.068 |
| Total R | 446 | 732 | 712 | 727 |
| Win rate, net | 63.8% | 43.0% | 64.3% | 42.5% |
| Average win / loss, net | $41 / −$72 | $108 / −$77 | $40 / −$66 | $103 / −$72 |
| Costs as a share of gross profit | 95% | 27% | 36% | 28% |
| Net drawdown | $7,217 | $6,423 | $3,575 | $7,348 |
| **2016–19** trades | 9,340 | 6,388 | 8,347 | 6,167 |
| Mean R per trade | +0.033 | +0.071 | +0.045 | +0.081 |
| Costs as a share of gross profit | 142% | 65% | 132% | 59% |
| Net drawdown | $4,760 | $1,708 | $4,370 | $2,176 |

Since 2020 RTL 0.1 makes as many R in total as RTL 1, with half the drawdown, because two in three
trades win and no trade swings between +1.6R and −1R. GG 0.1 loses 39% of GG's total R.

### What RR 0.1 actually does

| | GG 2016–19 | RTL 2016–19 | GG 2020–26 | RTL 2020–26 |
|---|---:|---:|---:|---:|
| Trades exiting on the close target | 62.6% | 62.6% | 62.7% | 63.4% |
| … of which right after the fill bar | 63% | 61% | 66% | 65% |
| Average exit on the close target | +0.59R | +0.62R | +0.59R | +0.61R |

The rest are stopped (34%) or closed at the session end (3%).

### Where GG's profit goes

Net $, 2020–December 2026. Each run is matched with RR 1 by signal and entry time.

| | GG | RTL |
|---|---:|---:|
| At RR 1 | +$32,234 | +$29,681 |
| Same trades, earlier exit | −$24,943 (10,428 trades) | −$11,520 (10,717 trades) |
| … RR 1 winners cut short (about +1.57R → +0.75R) | −$251,081 (3,940) | −$238,646 (4,030) |
| … RR 1 losers saved (−1R → about +0.36R) | +$223,352 (2,107) | +$227,970 (2,276) |
| Extra trades in the freed time | −$7,705 (6,533, +0.016R) | +$8,967 (3,607, +0.057R) |
| RR 1 trades no longer taken | +$1,304 (1,071) | −$508 (47) |
| At RR 0.1 | +$889 | +$26,620 |

Session-end exits make up the rest of the same-trade line. The two big offsetting lines show how
much an early exit changes trade by trade. For RTL they nearly cancel. For GG, cutting winners
costs more than saving losers.

In 2016–19 both lost about the same by going to 0.1: GG −$6,550 and RTL −$6,558, mostly on the
same trades (−$5,069 and −$6,195). Their extra trades both averaged +0.045R. The big gap between
the two is a 2020–26 result. The reason for it, below, shows up in both periods.

### When each strategy earns its edge

RR 1 trades, mean R before costs, marked at each M30 close after the fill. Open trades count at
that close; closed trades count at their result.

| | Fill bar close | +1 bar | +2 | +3 | +5 | +8 | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| GG 2016–19 | −0.001 | +0.019 | +0.038 | +0.042 | +0.058 | +0.067 | +0.071 |
| RTL 2016–19 | +0.025 | +0.032 | +0.051 | +0.056 | +0.064 | +0.071 | +0.081 |
| GG 2020–26 | +0.021 | +0.028 | +0.038 | +0.045 | +0.057 | +0.062 | +0.064 |
| RTL 2020–26 | +0.042 | +0.048 | +0.049 | +0.052 | +0.056 | +0.063 | +0.068 |

By the close of the fill bar, RTL is 0.02–0.03R ahead of GG in both periods. Since 2020 RTL has
two-thirds of its final edge by then, and GG a third.

| RR 1 fills | GG 2016–19 | RTL 2016–19 | GG 2020–26 | RTL 2020–26 |
|---|---:|---:|---:|---:|
| Distance from the signal close to the buy stop (median) | 0.20R | 0.67R | 0.18R | 0.66R |
| Filled in the first bar after the signal | 90% | 70% | 91% | 71% |
| Minutes from order to fill (median) | 3 | 16 | 2 | 16 |

RTL fills later in its bar than GG (a median 21 minutes before the bar closes, against 28), so at
the fill-bar close an RTL trade has been open for less time. Marking every RR 1 trade at the same
number of minutes after its fill (2026-12-11) gives the same picture. Mean R before costs; open
trades count at that minute's close:

| Minutes after the fill | 5 | 15 | 30 | 60 | 120 | 240 | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| GG 2016–19 | +0.009 | +0.010 | +0.008 | +0.026 | +0.047 | +0.065 | +0.071 |
| RTL 2016–19 | +0.014 | +0.017 | +0.028 | +0.043 | +0.062 | +0.070 | +0.081 |
| GG 2020–26 | +0.012 | +0.016 | +0.021 | +0.030 | +0.045 | +0.060 | +0.064 |
| RTL 2020–26 | +0.024 | +0.034 | +0.041 | +0.050 | +0.053 | +0.062 | +0.068 |

Since 2020 RTL leads by 0.012R at 5 minutes and by about 0.02R from 15 to 60. With 95% intervals
from resampling whole sessions, the lead is above zero up to 30 minutes (+0.020R, +0.001 to
+0.040) and only just includes zero at 60 (−0.001 to +0.042). In 2016–19 the gap points the same
way at 30–120 minutes (+0.015 to +0.020R), but on fewer trades every interval includes zero. By
240 minutes GG has caught up in both periods. At every mark the share of trades in profit is about
the same for both, and so is the share already stopped (RTL's is, if anything, slightly higher).
So RTL's lead is in how far ahead the average trade is, not in how many trades are ahead. An RR
0.1 trade lasts about 40 minutes on average, inside the window where RTL leads. RTL does not turn
down after its rally to the buy stop: the move carries on for a while and then slows. GG's gain
comes later and lasts longer.

### RTL 0.1 against RTL 1, year by year

Net $.

| Year | RTL 0.1 | RTL 1.0 | GG 0.1 | GG 1.0 |
|---|---:|---:|---:|---:|
| 2016 | −1,341 | −972 | −1,487 | −496 |
| 2017 | −659 | +761 | −1,277 | −55 |
| 2018 | −1,712 | +274 | −1,214 | +1,320 |
| 2019 | +1,570 | +4,354 | +1,064 | +2,866 |
| 2020 | **+4,819** | +3,662 | +758 | +8,391 |
| 2021 | −309 | +508 | −904 | +4,469 |
| 2022 | **+5,511** | +4,005 | −3,562 | −43 |
| 2023 | +718 | +4,285 | +1,285 | +7,410 |
| 2024 | +5,468 | +9,040 | +4,441 | +6,683 |
| 2025 | **+6,207** | +5,427 | +1,816 | +7,100 |
| 2026 to 4 Dec | **+4,207** | +2,755 | −2,946 | −1,777 |

GG 0.1 is below GG 1 in all 11 years.

### Costs and slippage

A small-target trade grosses less, so costs take a bigger share of it. Extra slippage per trade,
$0.50 a tick, 2020–December 2026 (net / drawdown):

| | No slippage | 1 tick | 2 ticks |
|---|---:|---:|---:|
| RTL 0.1 | $26,620 / $3,575 | $19,458 / $4,287 | $12,296 / $4,999 |
| RTL 1.0 | $29,681 / $7,348 | $24,299 / $7,671 | $18,917 / $7,994 |
| GG 1.0 | $32,234 / $6,423 | $26,484 / $6,849 | $20,735 / $7,293 |

Two contracts of RTL 0.1 (the user's idea) since 2020: $53,240 net with a $7,150 drawdown, against
$29,681 / $7,348 for one RTL 1 and $32,234 / $6,423 for one GG 1. In 2016–19 the same two contracts
lost $4,283 with an $8,740 drawdown, where one RTL 1 made $4,417 with $2,176.

### The 200-point candle cap

The user's runs cancel orders after M30 bars wider than 200 points. Before 2020 only two bars were
that wide. Since then: 46 in 2020, 14, 97, 15, 46, then 239 in 2025 and 404 in 2026 to 4 December.
A fixed point cap catches more bars as the NQ price rises. Since 2020 each run skips 90 to 180
trades it would otherwise take.

| 2020–Dec 2026 | With the cap | Without |
|---|---:|---:|
| GG 0.1 | $889 / $7,217 | −$3,774 / $8,446 |
| GG 1.0 | $32,234 / $6,423 | $34,766 / $7,120 |
| RTL 0.1 | $26,620 / $3,575 | $28,923 / $3,394 |
| RTL 1.0 | $29,681 / $7,348 | $36,155 / $7,291 |

The cap does not change the GG-versus-RTL picture. It costs RTL 1 $6,474, most of it on 2025–26
trades, so without it RTL 1 leads RTL 0.1 by $7,232 since 2020.

## What this does not say

- RR 0.1 for RTL was picked after seeing 2020–26. The only earlier history that can check it,
  2016–19, disagrees in dollars. Part of that is costs against smaller candles, which favours small
  targets while NQ candles stay large. The result rests on that.
- Drawdown is one number from one path. The lower drawdown at small targets has a structural
  reason (smaller swings per trade), but its size is not established.
- The extra-trade result differs between periods and has no tested explanation.
- Why RTL earns its edge early and GG late is not tested. "RTL enters at the end of a fast move,
  GG near the start of a slower one" describes the timing; it is not a measured cause.

## Checks

- The replay is `rtl_weekly_engine.simulate_m30_ea`, unchanged except for a new optional
  `candle_range` argument for the EA's candle-range filter (off by default, so earlier studies are
  unaffected).
- It matches the user's native GG ledgers at RR 0.1 (16,961 trades) and RR 1 (11,499) trade for
  trade: entry minute, exit minute and profit. The ledgers were copied to the run folder before
  the next tester run could overwrite them.
- It reproduces all three reports exactly: trades, total net profit and balance drawdown, including
  RTL 0.1 (14,324 trades, $41,660.00, $3,110.50), whose ledger the GG 0.1 run had overwritten.
- Gap fills (a minute opening above the buy stop, filled at the stop by the tester) are at most 11
  per period and worth at most $35. They don't explain anything here.
- Before the cap was added, the replay had 79 more GG 0.1 trades than MT5, and the differences
  started on the 200-point candles of March 2020. That is how the filter was found.

## Reproduction

```powershell
.\venv\Scripts\python.exe python\compare_small_targets.py
```

It loads `F:\DATABENTO\MNQ_16_YEARS\NQ_extended_20261205`, checks the native ledgers and the three
report figures, and writes trades per run, `summary.csv`, `decomposition_0.1_vs_1.0.csv`,
`edge_profile_rr1.csv`, `fills.csv`, `yearly.csv`, `slippage.csv` and `candle_cap.csv` to
`Reports/small_targets_20261210/`. [Script](../../../python/compare_small_targets.py)

The same-clock-time check reads those trade files and the minute cache, and writes
`equal_time.csv` to the same folder:

```powershell
.\venv\Scripts\python.exe python\small_targets_equal_time.py
```

[Script](../../../python/small_targets_equal_time.py)
