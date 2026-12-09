# Do reversal shorts gain during original RTL drawdowns?

From January 2016 through September 2026, the shorts gained during four of the five deepest original RTL declines and five of the deepest ten. The largest offset came in February–April 2025, when the shorts earned $6,196 as the longs lost $4,455. During the largest original drawdown, in early 2026, the shorts covered $1,127 of a $5,781 decline.

![Original and Reversed equity and drawdown from January 2016](equity_2016_onward.png)

## Independent positions

**Original** includes every long from baseline RTL and its own P&L. **Reversed** opens one MNQ short at each original long's stop price, even when an earlier short is still open. Each short's stop is its parent long's entry. It covers at the first subsequent M30 closing bid at least 1R below entry, at its own stop, or at the normal session exit. There were up to four concurrent shorts across the full sample. Each curve pays $1.05 per round trip. The exact closing bid and stop-level fills are idealized assumptions in the minute OHLC replay.

Equity is cumulative realized P&L by exit session. Drawdown is measured at the session close against that curve's preceding high, including starting equity of zero. Each displayed window starts at zero. The shaded intervals run from the last original equity peak to the first deepest trough before recovery. The episode files also include the first recovery date and short P&L from peak to recovery. An empty recovery date means the drawdown was still open at the sample end.

| Window | Original net | Reversed net | Original max DD | Reversed max DD | Max DD if both traded |
|---|---:|---:|---:|---:|---:|
| June 2010–Sep 2026 | $35,320.40 | $1,946.00 | $8,802.95 | $16,641.95 | $19,546.40 |
| Jan 2016–Sep 2026 | $42,816.60 | $9,909.95 | $5,781.15 | $8,894.00 | $5,724.55 |
| 2016–2019 | $4,416.65 | −$3,570.85 | $2,143.15 | $4,149.65 | $4,178.20 |
| Jan 2020–Sep 2026 | $38,399.95 | $13,480.80 | $5,781.15 | $8,672.25 | $5,724.55 |

## Deepest original drawdowns since January 2016

| Original peak | Trough | Original change | Reversed change to trough | Original recovery | Reversed change to recovery |
|---|---|---:|---:|---|---:|
| 2026-01-29 | 2026-03-27 | −$5,781.15 | +$1,127.30 | 2026-05-06 | −$471.40 |
| 2025-02-24 | 2025-04-04 | −$4,455.10 | +$6,195.55 | 2025-04-09 | +$6,996.20 |
| 2020-02-10 | 2020-03-17 | −$3,934.45 | −$363.10 | 2020-05-27 | −$985.75 |
| 2026-06-15 | 2026-09-10 | −$3,610.05 | +$4,225.05 | Open at Sep 30 | — |
| 2022-04-21 | 2022-06-16 | −$3,446.90 | +$1,830.65 | 2022-11-23 | +$3,379.50 |

Daily net P&L correlation was −0.174 over these 2,776 sessions. Each curve's deepest 10% of session-close drawdowns overlapped on only 6 of Original's 278 deepest sessions. The combined maximum drawdown was $56.60 smaller than Original's. Over the full history the two books lost together from the June 2010 original peak to its November 2016 trough, with declines of $8,802.95 for Original and $9,689.25 for Reversed.

![Full-history independent equity and drawdown](equity_full.png)

## Reproduction

Run `python python/rtl_independent_reversals.py`. The replay matches all 25,833 native baseline trades on prices and entry/exit minutes. The reporting window ends September 30 and contains 25,832 original longs and 14,170 independent shorts, including 16,668 longs and 8,991 shorts since January 2016. All 11,010 shared short entries matched exit time, price and exit reason in the separately implemented [single-position experiment](RESULTS.md).

The script writes both trade ledgers, `daily_equity.csv`, `summary.csv`, and the peak/trough/recovery tables `drawdowns_full.csv` and `drawdowns_2016_onward.csv` to `Reports/rtl_independent_reversals_20261209/`. The daily equity CSV uses the full-history starting balance. The 2016 chart and episode table reset the balance at the start of 2016.

## Native MT5 short-only EA

Select `CodexResearch\RTL_reversed_short` in the MT5 Strategy Tester. The reference run uses `MNQcontDTBNT20102026_2`, M30, **1 minute OHLC**, a netting account and `Lots=1.0`. Visual mode shows the virtual RTL state, each open short's close target, and native trade markers. A buy on the chart covers a short.

The EA simulates the original RTL buy stop and long internally. Once the virtual long enters, the EA places a native sell stop at its signal low. A virtual long target or session exit cancels the unfilled sell stop. A filled reversal receives a separate buy stop at its own signal high. The **Short target (reward per unit of risk)** input (`RiskReward`) accepts positive values and defaults to 1.0. With a signal high of 110 and a short entry at 100, a setting of 1.5 requires an M30 close at or below 85. The EA covers on the next bar's first quote. The virtual parent uses the original 1R target throughout.

All 14,170 native short entries matched the independent study on entry price and minute. All exits matched on price, minute and reason after repricing close-confirmed covers to the executable next ask and applying stop/session priority. The largest position was four contracts. At one MNQ and $1.05 per round trip, native net was −$448.50 for June 2010–September 2026, +$8,275.95 from January 2016, and +$12,422.30 from January 2020. A separate visual playback of June 10, 2010 reproduced all four shorts in the nonvisual run.

[EA source](../../../mt5/experts/RTL_reversed_short.mq5) · [Native run](../../../python/run_rtl_reversed_short.py) · [Deal verifier](../../../python/verify_rtl_reversed_short.py)
