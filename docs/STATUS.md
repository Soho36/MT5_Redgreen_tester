# Project status

**[RTL 0.1R + GG 1R on NT8](../nt8/README.md), December 14, 2026.** The single simulation strategy trades one contract per signal and keeps each leg's stop and close threshold separate. It compiled against NT8 8.1.9.0. Offline replay matched all 40,558 native MT5 trades and both fee-adjusted equity drawdowns. The next check is order handling on the NT8 simulator, especially during overlap and re-entry.

**[GG breakeven at an RTL exit](baseline/rtl-gg-continuation/LINKED_BE.md), December 14, 2026.** The tester now offers `GGBeOnRTLProfit`, off by default. With RTL 0.1R and GG 1R, the linked stop reduced recent net profit by $7,873.46 and maximum equity drawdown by $590.32. Net/DD fell from 8.52 to 8.07. In 2016–19 it lost $266.08 after fees. Both periods also trailed the original with an extra tick per round trip.

**[Manual RTL 0.1R + GG 1R tester](baseline/rtl-gg-continuation/MT5.md), December 13, 2026.** The installed `CodexResearch\RTL_GG_Independent` EA runs the two legs independently on M30 in one netting Strategy Tester account. Native runs matched all 40,558 trades across the two periods. At $0.51 per side, the recent run earned $59,628.04 with $7,002.39 maximum equity drawdown. RTL 1R + GG 1R earned $62,582.24 with $11,986.30. Manual runs of that pair and of each single strategy matched the replay to the cent. The EA prints the fee-adjusted figures in the Journal, and the MT5 report shows figures before fees.

**[Two-contract portfolios and merge rules](baseline/rtl-gg-continuation/PORTFOLIOS.md), December 13, 2026.** At $0.51 per side, RTL 0.1R + GG 1R led on net profit per dollar of maximum equity drawdown since 2020 (8.52), ahead of RTL 0.1R + RTL 1R (5.88) and RTL 1R + GG 1R (5.22). Both independent pairs with an early exit lost money in 2016–19 with one extra tick per round trip. Next to GG, RTL 0.1R had a smaller drawdown than RTL 1R in all 7 years since 2020 (12–42%) and earned more in 4, but less in all 4 years of 2016–19. With a full tick of slippage per side, its drawdown was smaller in 5 of 7 years and RTL 1R + GG 1R had the better 2020–2025 ratio (4.84 against 4.61). Through 2025, GG and RTL 1R were equally good partners for RTL 0.1R (8.65 against 8.63). In 2016–19 the fixed fee cost RTL 0.1R 0.06R–0.14R per trade, against 0.012R in 2026, because NQ traded 4–6 times lower. Gating GG improved the ratio only in the earlier period. The hand-off trailed the baseline in both. No baseline change.

**RTL exit comparison, December 11, 2026.** From 2020 through December 4, 2026, at $0.51 per contract per side, both MNQ contracts at 0.1R led on net profit per dollar of realized drawdown (7.66). Both at 1R led on net profit ($60,007). A 0.1R partial with the runner protected at entry earned $55,609 with $7,799 drawdown. In 2016–19 the breakeven split lost $3,013 while both at 1R earned $9,203. [Results and EA settings](baseline/small-targets/RTL_SPLIT_EXITS.md)

**[Small close targets](baseline/small-targets/RESULTS.md) (2026-12-10, Python minute replay of the user's three MT5 runs): no baseline change.** RiskReward is a bar-close target, so RR 0.1 means "leave at the next bar after the first M30 close at least 0.1R up". Two-thirds of those exits come right after the fill bar and they average +0.6R. 2020 to 4 December 2026, one MNQ, $1.05: GG $889 at 0.1 against $32,234 at 1; RTL $26,620 against $29,681, with a $3,575 drawdown against $7,348. RTL's buy stop is two-thirds of a candle above the signal close and fills in a rally, so it earns much of its edge inside the fill bar. GG's fills in a median 2 minutes and earns its edge over the next hours, which the early exit gives up. Marked at the same clock time after the fill (2026-12-11), RTL still leads by about 0.02R from 15 to 60 minutes and GG catches up by 4 hours; the share of trades in profit is the same for both. In 2016–19 both lose at 0.1 after costs (RTL −$2,141 against +$4,417 at 1): signal candles averaged 10–12 points then, against 37–42 since 2020, so the cost ate the small-target gross. The user's runs used a 200-point candle cap (`MaxCandleRange=20000` at point 0.01), which caught 2 M30 bars before 2020 and 404 in 2026 so far. Holding RTL past its first close in profit ([continuation study](baseline/rtl-gg-continuation/RESULTS.md), 2026-12-13) added $1.90 per continuation in 2016–19 and $2.03 since 2020. That is about twice what a long held at the same clock times earned, and the difference includes zero. GG was long during 72–74% of that time.

**[Stop reversals and a third RTL leg](baseline/rtl-stop-reversal/THIRD_LEG.md) (2026-12-09, native MT5 short, Python third leg): no baseline change.** After an RTL stop, a separate account sells the signal low; if that short stops, a third account buys the high again. From 2016 through September 2026, one MNQ per account, $1.05: the original made $42,817, the short $8,276 and the third long $17,136. Per unit of risk the third long is the RTL trade again (+0.065R against +0.075R before costs), and $12,483 of its $17,746 since 2020 came in the last 12 months. As smoothing, drawdown in months of average profit goes from 17.4 (one account) to 14.7 (two) and 14.7 (three). But losing months rise from 32% to 48%, and the three-account book's worst decline (−$7,776 in 2023) came while RTL was flat. All three lost together before 2016. With one tick of slippage per stop fill, the three-account drawdown since 2016 is $13,995 against $5,995. [Separate-account shorts](baseline/rtl-stop-reversal/INDEPENDENT.md) · [reversal in one account](baseline/rtl-stop-reversal/RESULTS.md).

**[Moving the target after a pullback to the midpoint](baseline/gg-midpoint-retest/PULLBACK_TARGETS.md) (2026-12-09, Python minute replay): keep the original target.** User's idea: once the ask reaches the signal midpoint, recompute the close-confirmed target from there. From 2016 through September 2026, one MNQ, $1.05: a 1:1 target from the midpoint (the signal high) cuts GG from $42,951 to $21,334 and RTL from $42,817 to $34,277, lower in every period and with a higher daily-close drawdown. A 2:1 target gives $36,682 and $37,354, and a stop at the midpoint $10,314 and $21,650. Win rates rise toward 50% as profit falls. The unchanged arm matches both native ledgers trade for trade.

[GG and RTL midpoint entries after a high breakout](baseline/gg-midpoint-retest/CLOSE_TARGETS.md) (2026-12-08, native MT5). After the bid pierces the signal high, a buy limit at the candle's midpoint with the stop at its low. From 2016 through September 2026, GG lost $19,280 with a resting 1R target and $16,623 with the M30 close exit, and made $6,840 with the breakout's own target; RTL made -$5,204 and +$726 with the close exits. The breakouts made $42,951 and $42,817. The limit fills on the two thirds of breakouts that come back and misses the third that run straight to the target. Of breakout trades that pull back to the midpoint, 78% lose after costs, close to the 75% a fair coin gives with the stop half a candle away and the target 1.5 candles away. [GG resting-target run](baseline/gg-midpoint-retest/RESULTS.md).

[M15 for M30 signals over 100 points](baseline/m30-m15-split/RESULTS.md) (2026-11-28, Python minute replay). An M30 signal over 100 points trades through its final M15 candle when that candle is complete, has the same colour and spans at most 100 points; otherwise the setup is cancelled. The worst single loss falls to about $200, but full-history net falls $9,929 for RTL and $7,556 for GG ($7,445 and $8,517 in 2020–September 2026). Trading everything on M15 made $3,744 (RTL) and −$17,045 (GG). Skipping signals under 10 points brings 2010–16 near break-even and changes little since 2020.

[Every green breakout, separate GG exits](baseline/rtl-retest-scale-in/EVERY_GREEN.md) (2026-11-26, native MT5). From 2020 through September 2026, one independently managed contract per green breakout earned $72,249.05, up $32,933.60 from single-position GG. Maximum closed-trade drawdown roughly tripled, from $5,316.10 to $16,150.80, and exposure peaked at eight contracts. Every red plus every green in one account made $122,756.05 with $19,941.85 drawdown and up to ten contracts.

[Every red breakout, separate RTL exits](baseline/rtl-retest-scale-in/EVERY_RED.md) (2026-11-26, native MT5). From 2020 through September 2026, taking one independently managed contract per breakout added 5,519 trades and $12,107.05 net. Maximum closed-trade drawdown rose from $5,781.15 to $8,375.80. Exposure peaked at five contracts.

[Fresh RTL signal on the same account](baseline/rtl-retest-scale-in/FRESH_SIGNAL.md) (2026-11-26, native MT5). A fresh red breakout above the original entry added $741.05 net across 259 recent fills. Maximum closed-position drawdown rose from $5,781.15 to $6,152.50. Both contracts traded on one netting account with independent stops.

[RTL add after a successful retest](baseline/rtl-retest-scale-in/SUCCESSFUL_RETEST.md) (2026-11-26, native MT5). The second contract lost money after costs in all three periods. From 2020 through September 2026, 943 adds reduced net by $622.15 and maximum closed-position drawdown by $47.20. The add's own stop closed 696 trades.

[One retest add to the RTL breakout](baseline/rtl-retest-scale-in/RESULTS.md) (2026-11-26, native MT5). In 2020–September 2026, 2,395 second-contract fills added $7,135.75 net. Maximum closed-trade drawdown rose from $5,781.15 to $7,436.15. Net profit per dollar of drawdown improved in 2016–19 and declined in the recent period.

[RTL buy limit after a confirmed breakout](baseline/rtl-confirmed-retest/RESULTS.md) (2026-11-26, native MT5). From 2020 through September 2026, the separate confirmation candle and retest reduced trades from 10,501 to 2,957, net from $38,400 to $11,063, and maximum closed-trade drawdown from $5,781 to $2,716. An extra tick through the buy limit reduced retest net to $9,256.

[GG green-high sell limit on a falling M30 slope](baseline/gg-green-high-sell-limit/RESULTS.md) (2026-11-25, native MT5). The short lost before costs in all three periods. From 2020 through September 2026, 7,544 trades lost $26,447 after costs, with a $28,782 closed-trade drawdown.

[GG entry at the green close](baseline/gg-close-entry/RESULTS.md) (2026-11-25, native MT5). From 2016 through September 2026, buying on the first quote after a green M30 close reduced net profit from $42,951 to $10,924 and raised maximum daily-close drawdown from $4,882 to $6,903.

**[Five daily closes as a gate for M30 RTL](baseline/rtl-daily-regression-slope/RESULTS.md) (2026-11-25, native MT5).** From 2020 through September 2026, the daily slope gate gave up $20,377.50 in net profit and saved $64.60 in closed-trade drawdown. The 4,510 excluded trades were all on falling-slope days. Keep unfiltered RTL.

**[Seven-close RTL regression slope](baseline/rtl-regression-slope/RESULTS.md) (2026-11-25, native MT5).** Requiring a positive rolling M30 slope cut 2020–Sep 2026 net from $38,400 to $24,235 and maximum closed-trade drawdown from $5,781 to $4,049. The 6,140 baseline trades blocked by slope earned $15,258. The drawdown trade-off was better in 2016–19. Keep unfiltered RTL as the default.

**[Abnormal M1 wick filter](baseline/abnormal-green-m1/WICK_RESULTS.md) (2026-11-24, Python OHLC): the primary 80% body rule removes nearly all profit.** Of the original 446 traded signals, 170 have body >=80% of range; 243 >=70%, 92 >=90%, 21 exactly wickless. Full replays retain 171/246/93 trades at 80/70/90% (newly available entries included), net +$57 / +$1,890 / -$877; marked path DD $2,314 / $1,542 / $2,053, versus baseline +$972 / $2,425. 80% recent net -$133; extra $1/trade makes pooled net negative. No consistent improvement as the body threshold rises; 70% remains exploratory, not selected by its result. Three unfiltered controls exactly reproduced; all 12 paths independently verified; 17 tests pass. Original study preserved, no live/default change.

**[Abnormal green M1 breakout](baseline/abnormal-green-m1/RESULTS.md) (2026-11-24, Python OHLC screen): small positive result, fragile.** Full extended NQ history, June 2010-November 13, 2026; green range >=10x mean of prior 20 M1 ranges, continuous same-session context, high entry, SL one tick below low, immediate 1R TP. One MNQ/$1.05: 2,395 raw signals, 492 eligible, 446 trades, net +$972, PF 1.054, marked path DD $2,425 ($2,885 high-first). Since 2016 +$1,223/313 trades; 2026 -$1,644. Largest winner +$1,202 exceeds all-history profit; extra $2/trade leaves +$80. 348 eligible signals since 2016: no threshold reduction. All signals/entries/exits and path DD independently checked in three paths; 13 tests. Not native MT5; spread not separately modeled, no baseline change. [Protocol](baseline/abnormal-green-m1/PROTOCOL.md).

**[Buy limit at every candle low](baseline/candle-low-buy-limit/RESULTS.md) (2026-11-23, native MT5): loses after costs in all periods.** Any-colour M30 low entry, SL one full range below low, fixed TP at high (1:1); replace pending every candle (user confirmed), one position, usual session flatten. One MNQ/$1.05: net -$17,375 / -$12,080 / -$17,912 (2010-15 / 2016-19 / 2020-Sep2026); recent gross +$10.50, win rate 49.75%, PF 0.972, closed-trade net DD $24,343. Extra tick through entry/TP worsens recent net to -$26,199. Full-history 40,631 trades; all 40,619 after startup exactly replayed to the minute, 10 tests pass. Tester-only EA; no baseline change. [Protocol](baseline/candle-low-buy-limit/PROTOCOL.md).

**[15:30 news first-minute direction](baseline/news-first-minute/RESULTS.md) (2026-11-22, native MT5): no combined edge after costs.** Enter at the first quote after the news M1 closes, follow its color, TP at the favorable extreme and SL at the opposite extreme. Combined CPI/payroll: 333 trades, full-history net -$245.15; 2016–19 +$38.35, 2020–Sep2026 -$244.05 with $788.85 equity DD. Recent win rate 70.9%, but median reward/risk 0.256. Payroll-only recent +$303.15, CPI -$547.20; exploratory subsets. Three native runs, all decisions/trades independently verified, five focused tests. Tester-only EA; no production change.

**[RTL cost floor](baseline/rtl-cost-floor/RESULTS.md) (2026-11-19, exploratory, native MT5): explains the bad early years, no edge added.** Skip signals whose risk is too small for the cost: $1.05 > 10% of risk = red candle under 5.25 points (20% and 5% neighbours). One MNQ, $1.05: 2010-15 net -$7,496 -> -$950 and closed DD $8,254 -> $1,992; 2016-19 $4,417 -> $5,646, DD $2,176 -> $2,208; 2020-Sep 2026 $38,534 -> $38,315, DD unchanged. Pooled $35,454 -> $43,012, DD $8,803 -> $5,781. Neighbours agree; 5% starts costing 2020-26 money. Still only +0.029 gross R in 2010-15. At $0.50 per trade (full-NQ-like costs) the early gain remains. Irrelevant at today's candle sizes; insurance for a low-volatility regime. MES today is not early NQ: it pays 0.03-0.06 R in costs like NQ 2018-19, but has no gross edge (-0.005 R since 2020); a 21-tick floor only reaches break-even. Control byte-identical; thresholds verified. No baseline change. [Protocol](baseline/rtl-cost-floor/PROTOCOL.md).

**[Volatility, costs and a volatility-ramp halt](baseline/volatility-regimes/RESULTS.md) (2026-11-19, descriptive): costs explain the size of the 2010-15 loss, not the missing edge; halting on rising volatility costs more profit than it saves.** RTL ledger, one MNQ, $1.05: cost per trade is 0.19 R in 2010-15 vs 0.02 R since 2020; at 2020s costs 2010-15 is still flat (gross +0.006 R), while 2016-19 (gross +0.08 R) would have been profitable. Smallest signal candles (<~0.5x the typical M30 range) lose only through costs, largest are profitable: no adaptive cap, a minimum would just be a cost filter. Halting sessions whose prior-5 median M30 range is >1.2x the prior-60 cuts 2020-26 DD $5,781 -> $3,834 but net $38,534 -> $23,990 (worse than trading smaller); no DD benefit over random skips in 2016-19. Rising volatility did not reliably precede declines. Ledger omission only; no settings changed. Plot: `python/plot_m30_range_history.py`.

**[M30 RTL with a persistent D1 VWAP gate](baseline/rtl-m30-daily-vwap-gate/RESULTS.md) (2026-11-18, exploratory): lower profit and larger drawdown.** Any daily close below monthly VWAP minus daily A20 halts M30 entries; any close above resumes; state persists across month-end. No colour/breakout requirement or M30 VWAP filter. Native one-MNQ/$1.05: 2016-Nov13 net $40,011 -> $22,838, equity DD $6,584 -> $7,185; lower net in all 11 calendar years since 2016. Skips 12.4% of sessions and 2,087 trades worth +$17,173. Every daily state and post-startup trade independently replayed; control byte-identical, 11 tests pass. The positive daily-trading screen did not transfer to this M30 overlay. No baseline/live changes. [Protocol](baseline/rtl-m30-daily-vwap-gate/PROTOCOL.md).

**[Daily RTL with monthly VWAP](baseline/rtl-daily-monthly-vwap/RESULTS.md) (2026-11-18, exploratory): positive profit screen, mixed drawdown.** User's D1-as-M30 experiment, monthly real-volume VWAP, daily A20, positions held through month-end. Native raw MNQ screen, one contract, $1.05: 2016-19 net $861 -> $2,211; 2020-Sep2026 $11,213 -> $15,791, but recent equity DD rises $8,822 -> $9,948. Pooled 2016-Nov13 net $8,236 -> $17,235; DD barely falls $10,667 -> $10,389. Older 2010-15 worsens; gate improves 6/11 annual nets since 2016. All 4,234 daily features, 524/454 trades and every candidate independently verified; 7 tests pass. Raw roll jumps affect 28/20 held trades: preliminary screen, not executable rolled-futures returns or proof of a daily overlay for M30 RTL. No baseline/live changes. [Protocol](baseline/rtl-daily-monthly-vwap/PROTOCOL.md).

**[RTL completed-week opposite-colour gate](baseline/rtl-weekly-opposite-gate/RESULTS.md) (2026-11-17, exploratory): less profit, lower recent drawdown.** Exact user rule: red weekly close below the latest earlier green low halts entries; green close above the latest earlier red high resumes, even several weeks back. Two native runs through November 13, one MNQ, $1.05: 2016-19 net $4,417 -> -$1,199 and equity DD $2,348 -> $3,590; 2020-Sep2026 net $38,400 -> $19,542 and DD $5,942 -> $3,638. Pooled 2016-Nov13 net $40,011 -> $16,855 (-57.9%), DD $6,584 -> $3,638 (-44.8%); skipped trades earned $23,156. Recent exposure-scaled baseline has almost identical DD and about $4,007 more profit. All 857 weekly decisions and all trades after the startup session independently replayed; historical control matches; 18 tests pass. Separate from the older adjacent-week study; no baseline/live changes. [Protocol](baseline/rtl-weekly-opposite-gate/PROTOCOL.md).

**[NQ history extended](reference/DATA_BUILD.md#nq-extension-imported-2026-11-17) (2026-11-17, data).** New MT5 custom symbol `MNQcontDTBNT20261114`: 5,556,005 M1 bars through 2026-11-13 23:59 on the research clock (+44,040 bars). Earlier history and roll dates are identical; every imported timestamp, OHLC, volume and spread verified against MT5. Existing study symbols and results are preserved.

**[RTL midpoint buy stop](baseline/rtl-midpoint/RESULTS.md) (2026-11-16, exploratory): worse than the high breakout.** User-confirmed high-low midpoint including wicks, buy stops only; same low stop and close-confirmed 1R exit recalculated from entry. Native MT5, one MNQ, $1.05: midpoint -$4,433 / -$879 (2016-19 / 2020-Sep 2026), RTL +$4,417 / +$38,400. Pooled daily closed-balance DD $11,902 versus $5,781; mean net R -0.0476 versus +0.0247. More trades, more stops, weaker gross R and higher costs per R. Control ledger byte-identical; all 39,266 midpoint trades after startup match an independent minute replay; 21 focused/regression tests. New tester-only `RTL_midpoint`, no baseline/live changes. [Protocol](baseline/rtl-midpoint/PROTOCOL.md).


Updated 2026-11-17. **Start here.** All study docs are mapped by setup type in [README.md](README.md). Each study below links to the full evidence.

**[RTL mirrored: sell limit at the red candle's high](baseline/rtl-sell-limit-fade/RESULTS.md) (2026-11-16, exploratory): loses in every period, before costs too.** User's idea: turn RTL around. Sell limit at the red M30 high, stop one candle range above, exit at the low or better; same candles, order lifetime, windows and flatten as RTL. Two readings of the exit, native MT5, one MNQ, $1.05: RTL's bar-close exit mirrored -$12,812 / -$13,456 / -$33,082 (2010-15 / 2016-19 / 2020-Sep 2026), 1 positive year of 17; take profit at the low -$12,142 / -$15,619 / -$47,666, no positive year. RTL on the same history -$7,496 / +$4,417 / +$38,400. Gross R -0.03 to -0.07 per trade: the fill happens at RTL's own entry, so it is the other side of RTL's edge (49 stops for every 45 take-profits of equal size), plus costs. Filled only when price trades one tick through the limit it is worse still (2016-26: -$54,676 / -$71,099). MT5 accepts a sell limit already at the market; 79 such trades were filled above their own stop and "stopped" at a profit no market pays, so the main runs skip those orders. All 24,141 and 28,249 trades match an independent minute replay; 8 tests. New tester-only EA `RTL_red_high_sell_limit`. [Protocol](baseline/rtl-sell-limit-fade/PROTOCOL.md). **Follow-up, only signals closed below VWAP - A20 (replay):** still a loss in every period, -$4,153 / -$4,664 / -$5,299 with the bar-close exit and -$3,333 / -$4,221 / -$3,170 with the take profit, on a quarter of the trades. No settings changed.

**[Review of the whipsaw follow-ups](baseline/whipsaw-native/REVIEW.md) (2026-11-12, descriptive): the work holds up; the next-session edge is mostly more dollars at risk, the rest is not shown.** Every figure of the eight native runs was rebuilt with separate code, drawdowns sample by sample from the raw equity files. On the 174 next sessions one contract already risks 1.65x the usual dollars per trade; at equal risk in the same year the trades are +0.07 R (RTL, -0.01 to +0.15) and +0.05 R (GG, -0.02 to +0.12) better. Of RTL's $8,195 there, $3,171 is normal for that risk and $5,024 "better trades" (-$5.5k to +$14.8k); GG $2,901 + $5,548. Five sessions hold 79% / 63% of the profit; with the label shuffled among equally large days 13% / 19% of shuffles earn as much; ES, YM, RTY average +0.02 R. As many days chosen by the volatility-only forecast do as well (move 0.89 against 0.93; RTL $11,872, GG $8,074 on the sessions after), so it is the volatility, not the whipsaw. The extra contract is no better per drawdown dollar than trading larger every day (RTL $7,721 against $7,079 of drawdown for the same profit, GG $6,483 against $6,728) and doubles the worst swing inside one session ($2.4k to $4.8k). 2R minus 1R per next session: RTL +$13 (-$19 to +$45), GG -$3. Shorts there: nothing. Reading: trade the session after a whipsaw day as normal, treat the flag as a risk warning, add no size and no 2R. Checks: `python/review_whipsaw_native.py`, 4 tests. No settings changed.

**[Whipsaw MT5 overlays: extra size and 2R](baseline/whipsaw-native/RESULTS.md) (2026-11-12, exploratory): profit/risk tradeoff, no adoption.** Normal trading retained. Across 174 next sessions, one extra MNQ adds $8,195 RTL / $8,450 GG, with full-history equity DD rising $5,942 -> $7,721 / $5,622 -> $6,483. Extending extra size to the deduplicated 403 sessions in days 1-3 adds only another $67 for GG while DD reaches $9,094. Next-session 2R bar-close exits add $2,322 to RTL with unchanged maximum DD, but subtract $572 from GG; RTL's incremental-profit interval includes zero. Separate days 1/2/3 average 0.93/0.87/0.81 ATR absolute movement, without a matched persistence comparison. Eight native runs verified; both 2R arms independently replayed; five focused tests. Sizing overlays reconstruct native session equity under identical fills and linear costs. [Specification](baseline/whipsaw-native/PROTOCOL.md). Next attribution check: equal-risk, volatility-matched allocation. No live settings changed.

**[Whipsaw follow-up: volatility forecasts and structure](baseline/whipsaw-followup/RESULTS.md) (2026-11-12, exploratory): no demonstrated forecast improvement.** Keep the original M30 swing rule, add M1 volatility and prior 5/20-session history, and train each annual model only on earlier outcomes. Adding the flag reduces pooled squared forecast error by just 0.05% (2016-19: -0.30%; 2020-26: +0.30%); the paired month interval includes zero. A five-minute sensitivity agrees; adding structure slightly worsens error. Original historical association remains, including a +0.157 ATR adjusted coefficient with the additional volatility histories, but it has not translated into reliable incremental forecasts. Strict initial-geometry labels yield only 9 bounded and 13 expanding events; 8 events have failed breaks of both previous-day boundaries, so those patterns remain unresolved. All 13,870 forecasts independently reproduced; 53 tests pass. [Specification](baseline/whipsaw-followup/PROTOCOL.md), [example charts](baseline/whipsaw-followup/img/geometry_examples.png). No strategy changes.

**[Whipsaw sessions before a large move](baseline/whipsaw-days/RESULTS.md) (2026-11-11, frozen event study): supported.** User's idea: a session of failed breakouts in both directions is often followed by a major move. Rule fixed blind: 3 or more zigzag swings of 0.75 x ATR20 in one session (243 of 4,180 since July 2010; [protocol](baseline/whipsaw-days/PROTOCOL.md)), compared with equally large days of the same year. Next session's open-to-close move, NQ 2016-Sep 2026, in normal-day ranges: 0.93 against 0.57 (all other days 0.50); difference +0.36 (95% interval +0.21 to +0.50), +0.43 / +0.32 by era, +0.33 after correcting for exact size, the same without news sessions; looser and stricter rules +0.21 / +0.51. ES, YM, RTY: +0.22 / +0.20 / +0.15, intervals above zero, not independent of NQ. No direction (signed -0.01), and GG / RTL next-session results are not measurably different, so no rule follows. Checked afterwards: above zero in 10 of 11 years but close to nothing in 2023-25; +0.20 (+0.05 to +0.34) remains after correcting for movement inside the session. Independently recomputed; 33 tests pass. Next: log the unchanged rule forward. No settings changed.

**[GG size cap on outsized signals](baseline/gg-size-cap/RESULTS.md) (2026-11-11, exploratory): does not meet the pre-set screen.** Reject green signals >= 5x the median earlier-session M30 range, with 4x and 6x as fixed neighbours ([protocol](baseline/gg-size-cap/PROTOCOL.md)). 5x: net $3,636 → $3,656 (2016-19) and $39,315 → $37,656 (2020-Sep 2026); equity DD $1,765 → $1,637 and $5,622 → $5,137. 4x and 6x cost $5,022 and $5,313 since 2020, and 6x net/DD is 6.11 against 6.99. Largest risk ($1,245.50), worst trade (-$782.55) and worst-session DD since 2020 are unchanged at every threshold: the biggest candles come in sessions where every bar is large. The 280 trades that replace capped ones lost $1,952 since 2020, so the first look's omission figure below was too kind. Same picture with no entries 16:00-17:00. Eight native runs, both controls byte-identical, every decision and trade independently replayed, 8 new tests. No baseline change.

**16:00-17:00 entry exclusion, review (2026-11-11, descriptive): a risk reducer on RTL, profit traded for drawdown on GG.** Each of the 22 one-hour entry windows closed in turn with the minute simulator, which reproduces the native original, the 16-17 exclusion and both RTL half-hours exactly. RTL: closing an hour usually costs money (19 of 22, median -$1,969 pooled); 16-17 is the best (+$1,912) and in 2016-19 alone 4th for net and 1st for daily DD; weekly bootstrap of the gain -$6,185 to +$9,639. GG: +$1,061 in 2016-19 (2nd), -$3,865 since 2020 (19th), daily DD -$532 (2nd). GG single half-hour bars since 2020: closing 16:00 -$6,384, 16:30 -$1,738, 17:00 -$2,734 with daily DD +$2,678; closing 17-18 is GG's worst hour (-$8,961). Chosen on this history, forward only. `python/review_exclude16_hours.py`; tables in baseline/rtl-open-halves/. No settings changed.

**GG "bad day" filter ideas, first look (2026-11-11, descriptive): nothing picks out the bad trades.** Cuts of the saved normal-GG ledger (2016-Sep 2026, one MNQ, $1.05), no new run. Skips are ledger omissions, not replays; the RTL cash-open replays below show the two can differ in sign. Signals >=3x the session median earned +$1,267 / +$3,754 (2016-19 / 2020-26), with a thinner edge per unit of risk (gross R +0.03 vs +0.07, intervals include zero); >=5x is about break-even (+$420 / -$276). First cash bar as signal: -$566 / -$911, but skipping it raises the recent daily DD $4,882 → $5,935. News sessions earned +$896 / +$3,245. Losses so far in a session predict nothing; a stop after 4 losses costs $1,133 / $3,250 for 12% / 20% less daily DD. No idea beats random skips of equally large trades in both eras. A >=5x cap was the only profit-neutral candidate here; its native replay (above) fails. All cuts: `python/explore_gg_session_filters.py`. No baseline change.

**[RTL ±30-minute news windows](baseline/rtl-news-windows/RESULTS.md) (2026-11-11, exploratory): no consistent improvement.** Recent entry blocking: net $38,400 → $38,196, intraday equity DD $5,942 → $5,578; flattening: $36,707 / $5,886. Both worsen 2016–19. Entry blocking leaves existing positions exposed; flat mode closes at the first available quote. Three native runs and every trade independently replayed against 5.5 million raw minutes; exact disabled control, 12 focused tests pass. Historical timestamps/source bundle saved. No baseline change.

**[RTL cash-open half-hours](baseline/rtl-open-halves/RESULTS.md) (2026-11-11, exploratory).** Four verified native replays: pooled 2016-Sep2026 net/equity-DD baseline $42,817/$5,942; skip16:00-16:30 $43,281/$5,799; skip16:30-17:00 $44,330/$5,990; full hour $44,729/$5,734. Full hour remains best of these four. 555/1,186 positions open at16:30 stop within30 minutes, but whole cohort net is positive; 61% of 17-hour gross profits came from pre-open fills. Stops execute intrabar; profit exits wait for bar close, so exit-hour bars are not entry expectancy. Full-hour net improves in6/11 years and annual equity DD in10/11. Control/full-hour ledgers byte-identical to prior runs; no baseline change.
For the day-by-day history, see [JOURNAL.md](JOURNAL.md).

**[RTL scheduled major-news days](baseline/rtl-news-days/RESULTS.md) (2026-11-10, exploratory): not shown; the recent gain sits in a few days ([review](baseline/rtl-news-days/REVIEW.md)).** Skip whole CPI/payroll/scheduled-FOMC sessions: 2020-Sep2026 net $38,400 → $42,139, equity DD $5,942 → $4,037; 2016-19 net $4,417 → $3,713, DD $2,348 → $2,476. Recent net/DD beats 99.67% of 10,000 year/weekday-matched random exclusions, but profit uncertainty includes zero. Review: skipping only the 15 news days inside the four deepest drawdowns gives the whole result; skipping the other 195 costs $2,344 with no DD change. News-day trades are not worse in R (+0.056 vs +0.046), and $2,912 of the $3,739 was lost by trades closed before the release. With VWAP + exclude16-17 on, news days earned +$2,379 (ledger subtraction). Forward data only; ES/YM/RTY share the dates. Five native runs verified, six tests pass. No baseline change.

**[GG midpoint stop on large session candles](baseline/gg-large-candle-stop/RESULTS.md) (2026-11-10, exploratory): does not improve GG.** At >=3x the median earlier-session M30 range, midpoint stop plus scaled 1R close-exit lowers net from $3,636 to $2,044 (2016-19) and $39,315 to $28,734 (2020-Sep2026). Equity DD rises $1,765 to $2,068 early and stays about $5,620 recently. Both 2.5x/3.5x neighbours also lower net and net/DD. Four full native runs: disabled control byte-identical; every candidate decision, all trades against minute replay, and native gross equity DD verified; 36 focused tests pass. One contract, $1.05 costs; no baseline change.

**[Daily flatten/reopen hold benchmark](baseline/buy-hold/COMPARISON.md) (2026-11-09).** One long per session, normal 23:30/early-close cutoff: 4,203 native MT5 trades, $47,094.85 net and $13,266.05 equity DD over the full dataset. Since 2020: $35,965.20 / $13,266.05. Lower profit and slightly higher DD than rolled holding; removing overnight exposure alone does not reproduce RTL/GG risk reduction. Every fill and native gross DD verified; all comparison tables/chart extended.

**[VWAP variants added to the hold comparison](baseline/buy-hold/COMPARISON.md) (2026-11-08).** Full-history net/equity-DD: RTL + VWAP $43,888/$7,607; adding exclude16-17 $46,899/$6,827. GG + VWAP $37,016/$6,080; adding exclusion $38,833/$4,616. Since 2020 RTL with both filters earns $47,393 with $2,848 DD, beating raw and rolled holding; GG with both earns $36,465 with $4,616 DD, less profit than its baseline. Six native runs verified, earlier comparison unchanged; no extra 16:30 flatten.

**[Buy-and-hold versus RTL/GG](baseline/buy-hold/COMPARISON.md) (2026-11-08).** Matched full dataset, one contract, net/equity-DD: hold with rolls $50,319/$12,808, RTL $35,454/$8,815, GG $37,971/$6,355. Since 2020 both baselines beat rolled hold in profit ($38,534 / $39,444 versus $36,621), with 54–56% lower DD. Early 2010–15 loses and has worse DD than holding. Original unfiltered baselines; all costs included, no settings change.

**[One-contract buy-and-hold benchmark](baseline/buy-hold/RESULTS.md) (2026-11-08).** Full June 2010–October 2026 dataset, no stop: raw continuous hold $57,973 net, or $50,319 when closing/reopening across 66 contract rolls. Native equity DD $12,566 / $12,804. Both exact-start MT5 replays and all fills independently verified; $1.05 per contract position charged afterward. Boundary-roll model excludes old-close/new-open gaps; no strategy change.

**Two MNQ short tests (2026-11-07).** Waiting until the breakout candle closed earned $6,411 net across 2,901 trades. Placing the sell stop immediately on the high break earned $995, and a plain delay lost $3,988. The delayed high-break rule earned $3,510 with an additional $1 per trade, of which just $31 came from 2016–19. Separately, shorting the final half hour of a weak day lost $1,804. A 3:31 p.m. entry made $239 pooled and lost $927 after the published sample ended. [Delayed failed-breakout results](baseline/rtl-delayed-failed-breakout/RESULTS.md) · [Weak-day closing results](baseline/mnq-weak-close/RESULTS.md)

**Failed-breakout red short (2026-11-06, exploratory).** Waiting for the next M30 candle to break the red high before selling one tick below its low improved pooled net from −$31,423 to +$995. It lost $450 in 2016–19 and earned $1,445 in 2020–September 2026. Another $1 per trade turns the pooled result into a $3,956 loss. [Results and execution rules](baseline/rtl-failed-breakout-short/RESULTS.md)

**[Session VWAP lines on the live contract](baseline/rtl-vwap/MT5_EA.md#only-the-two-lines-on-a-live-contract) (2026-11-03, tooling).** New indicator `Session_VWAP_Lines`: blue VWAP and orange VWAP - A20 on the chart's own symbol (`MNQZ26`), M1 to H4, no file. Rebuilt independently within 0.0000000002. Live micro volume is not the research's full-size volume: median VWAP gap 4.4 points, 8 of 530 far-below labels differ.

**[Exclude16:00-17:00, optional flatten16:30: RTL/GG native replays](baseline/rtl-vwap/EXCLUDE_16_RESULTS.md) (2026-11-01): entry exclusion helps the VWAP-filtered paths; extra flatten does not improve pooled equity DD.** Twelve full native jobs. Pooled2016-Sep2026 RTL+VWAP net/equity-DD $50,446/$3,454 to $52,739/$2,848 with entry exclusion; adding flat16:30 gives $51,843/$2,959. GG+VWAP $41,401/$5,798 to $41,959/$4,616; extra flatten $39,180/$4,617. GG recent exclusion profit slips slightly while DD improves. Unfiltered baselines gain extra DD reduction from flattening. All four controls byte-identical; native decisions, forced closes and equity paths verified, gross equity DD matches MT5 for all12. Generic generated-tick intraday DD; no firm simulation or live-default change.

**[RTL blue VWAP slope: full MT5 replay](baseline/rtl-vwap/SLOPE_REPLAY_RESULTS.md) (2026-11-01, exploratory): modest pooled net/DD improvement.** Blue slope only; no price-location condition. NQ 2016-Sep 2026 net $42,817 to $29,262, daily DD $5,781 to $3,823, net/DD 7.41 to 7.65. Replay earns $4,642 more than omission through a changed opportunity set. Early net/DD 2.06 to 4.65; recent 6.64 to 6.89; 2010-15 remains negative. OFF reproduces all 25,833 baseline trades byte for byte; all 77,182 ON candidate decisions, every filled signal and native economics checked. Tester-only research copy; no live adoption.

**[RTL blue VWAP slope only](baseline/rtl-vwap/SLOPE_RESULTS.md) (2026-11-01, descriptive): lower profit and DD in similar proportions.** Rising one-M30-bar VWAP permits entry; falling/flat/unknown blocks, with no price-location condition. NQ 2016-Sep 2026 baseline net/DD $42,817/$5,781 versus rising-only $24,620/$3,296; net/DD 7.41 to 7.47. Mean net R rises +0.0247 to +0.0475, but the skipped down-slope trades earned $17,689. Independent slope identity, labels, metrics and daily paths checked. Scope narrowed to blue slope only at the user's request; prior expanded tables preserved. Omission only; no EA change or native replay.

**[GG signal open versus close at the orange cutoff](baseline/rtl-vwap/GG_OPEN_RESULTS.md) (2026-11-01, descriptive): stricter open filter removes profitable recoveries.** Baseline-trade omission, 2016-Sep 2026: baseline net/DD $42,951/$4,882; close filter $49,272/$5,404; open filter $37,356/$4,456. The 1,870 additional skips earned $11,916.50 and +0.0485 mean net R; pooled net/DD falls. All labels and 189 metric rows independently checked against the frozen features. No native replay or EA change; results do not include trades freed by withheld orders.

**[RTL shorts above VWAP + A20](baseline/rtl-vwap/SHORT_UPPER_RESULTS.md) (2026-11-01, descriptive native MT5): no profitable overextension short edge.** Green signal closes strictly above the upper orange line; sell stop remains at its low. Net -$1,016 / -$4,414 (2016-19 / 2020-Sep 2026), mean gross R +0.006 / -0.025, daily DD $2,079 / $13,913. Combining with gated RTL long reduces net and increases DD. Lower control byte-identical; native decisions and independent arithmetic verified. Separate tester-only upper EA installed, old EA preserved. Same feature file serves every offset; [brief exporter manual](baseline/rtl-vwap/FEATURE_FILE_GUIDE.md) and tested CLI added. Both export routes reproduce all 191,781 historical label rows byte for byte. No adoption.

**[RTL-short blue VWAP versus orange cutoff](baseline/rtl-vwap/SHORT_LINE_RESULTS.md) (2026-10-31, exploratory native MT5): blue is worse in both eras.** Added `VwapFilterLine` to the installed short EA (orange=0/default, blue=1). Blue eligibility uses close < VWAP, while actual entry stays the green candle's low. Blue net -$4,302 / -$1,122 versus orange +$243 / +$1,454; daily DD $4,643 / $7,667 versus $1,089 / $2,772. Long + blue short also loses profit and increases DD versus gated long alone. Orange reproduces the prior ledger byte for byte; both native runs and independent checks pass. Lines and other strategy settings unchanged; no adoption.

**[RTL short only below orange VWAP](baseline/rtl-vwap/SHORT_RESULTS.md) (2026-10-31, exploratory native MT5): small, fragile profit; no short leg adopted.** Existing RTL mirror (green candle, sell stop at low) gated with unchanged close < VWAP - A20: net -$5,492 -> +$243 early / -$3,228 -> +$1,454 recently, PF ~1.024; pooled +$1,697 becomes -$160 with another $1/trade. Mean gross/net R remains negative. Adding it to gated RTL long raises daily DD $986 -> $1,868 / $3,158 -> $4,290 for only 5% / 3% extra profit. OFF reproduces all 27,179 native trades byte for byte; all 92,585 ON decisions checked, plus independent arithmetic verification. Chart lines and long EA unchanged.

**[Far-below VWAP rule on GG, NQ](baseline/rtl-vwap/GG_RESULTS.md) (2026-10-30, exploratory): not consistent with RTL.** Matched on risk, far-below GG signals earn 0.076 R less (interval below zero; RTL -0.091) and skipping them raises net $43.0k to $49.3k, but the 2016-26 drawdown rises $4.9k to $5.4k (one June-July 2026 stretch) and beats only 42% / 33% of random skips. Agreed in advance, this counts against the rule's drawdown claim. RTL + GG account with both gated: DD $9.1k to $5.6k, no placebo control. No further historical tests; forward paper test only. **MT5 replay** (VWAP EA, `SignalCandle=Green`): GG net $43.0k to $41.4k and DD $4.9k to $5.4k, worse than the ledger omission because the trades freed by withheld orders lose; RTL + GG both replayed DD $9.1k to $5.2k (RTL alone gated: $7.0k), descriptive only.

**Stock data imported into research MT5 (2026-10-29).** Ten `<STOCK>_XNAS` custom symbols in `Custom\CodexInstruments`; all 11,663,663 M1 bars read back and verified, including six-decimal prices, volumes and spread. Exchange Stocks calculation, one-share contract size, 0.01 share volume step, USD currencies and 0.000001 tick size/value verified. VWAP labels verified in `Common\Files`. [Usage](baseline/rtl-vwap/MT5_EA.md); evidence `Reports/stock_import_20261029/`. This completes the previously untried stock-import step below.

**[RTL VWAP gate in MT5: EA, indicator and stock data](baseline/rtl-vwap/MT5_EA.md) (2026-10-28, tooling).** User asked for the stock minutes in MT5 import format and an RTL EA that uses or computes VWAP. The ten stocks' 1-minute CSVs are in `F:\DATABENTO\STOCKS\MT5` (May 2018 to 2026-10-27, split-adjusted, New York time). New EA `RR_GG_r_MFE_buy-stop-entry_vwap` (runband plus the gate, any symbol, notional sizing, US-stock early closes) and indicator `RTL_Session_VWAP`. Found: in the Strategy Tester MT5 rebuilds minutes with equal synthetic volume, so a VWAP computed there is a plain price average (NQ: 19,974 trades, $54,939 instead of 20,721, $65,645.50). History runs therefore read label files; live and demo charts compute from real volume. With labels the EA reproduces the replay ON run trade for trade; computed on stored bars it matches the study's VWAP. The stock import and settings were verified in MT5 on 2026-10-29 (see above). The rule's verdicts stand; nothing adopted.

**[RTL far-below VWAP rule on ten Nasdaq-100 stocks](baseline/rtl-vwap/STOCK_RESULTS.md) (2026-10-28, frozen protocol): does not support; tests 1 and 2 pass, test 3 fails.** The unchanged NQ rule on AAPL, MSFT, NVDA, AMZN, GOOGL, META (from June 2022; no FB history), AVGO, TSLA, COST and NFLX, with a pre-market session, gap-aware fills and $10,000 per trade. Matched on risk, far-below trades earn 0.058 R less (interval -0.089 to -0.028), in both eras and 8 of 10 stocks, and also when NQ was not far below. Portfolio drawdown $37,345 to $19,270, beating 100% / 99% of placebos. But from May 2018 to 2019 the rule did no better than random skipping, so the required consistency fails. This is the strongest evidence yet that far-below signals are weaker, but the drawdown benefit depends on the period. Per protocol, the VWAP line closes on history; a forward paper test on NQ remains possible. Independently verified; 6 new tests. [Protocol](baseline/rtl-vwap/STOCK_PROTOCOL.md).

**[RTL MNQ intratrade +2R take profit](baseline/rtl-intrabar-tp/RESULTS.md) (2026-10-27, exploratory): no improvement.** Keep +1R candle-close exit and add a resting +2R TP: net $4,417 -> $3,535 (2016-19) and $38,400 -> $32,429 (2020-September 2026); closed-trade DD $2,176 -> $1,793 / $5,781 -> $5,799. Taking reversals helps, but caps on larger winners cost more. Both arms rerun in MT5; disabled TP exactly preserves all 25,833 baseline trades, simulator matches all 25,872 hybrid trades; 26 tests pass. Separate tester-only EA installed; baseline unchanged. [Protocol](baseline/rtl-intrabar-tp/PROTOCOL.md).

**[RTL far-below VWAP rule on ES, YM and RTY](baseline/rtl-vwap/CROSS_RESULTS.md) (2026-10-27, frozen protocol): does not transfer, 0 of 3 confirm.** The unchanged NQ rule (skip new signals more than one A20 below session VWAP), tested on the existing RTL runs. Matched on risk, far-below trades earn only -0.013 / -0.026 / -0.028 R less (NQ -0.091), and every interval includes zero. Drawdown halves on ES and RTY too, but mostly through timing: the rule's own skips shifted within each month do almost as well (the rule beats 87% / 15% / 89% of those draws; 95% needed). It also fails on NQ 2010-15 (+0.033 R). 65-82% of their far-below trades came while NQ was also far below. Treat the NQ result as specific to its 2016-26 history: no rescue, no live change. The new code reproduces NQ's VWAP panel exactly; independently verified; 11 new tests. [Protocol](baseline/rtl-vwap/CROSS_PROTOCOL.md). **Then (2026-10-28):** the same rule on ten Nasdaq-100 stocks, the last historical instrument test: does not support ([results](baseline/rtl-vwap/STOCK_RESULTS.md)).

**[RTL on weekly MES candles, flattened every session](baseline/mes-weekly-flatten/RESULTS.md) (2026-10-27, exploratory): resolution is no longer the limit, but the buy-stop edge does not appear.** User idea: bigger weekly candles may give ES the resolution its M30 candles lack. Median signal range 185 / 673 ticks on W1 vs 10 / 25 on M30. Weekly RTL on MES: +$3,429 / +$12,614 (2016-19 / 2020-26), +0.36 / +0.28 net R, DD $1,847 / $4,197, where ES M30 RTL loses -$4,653 / -$9,086. But the ES plain weekly long earns $7,281 / $22,767; RTL minus plain long -0.07 / +0.02 R (intervals across zero, 7 of 17 years); RTL's long sessions beat 21% / 57% of random placements. Same as NQ: weekly RTL is drift; the M30 buy-stop gain does not carry to weekly bars on either instrument, so weekly bars cannot settle the ES resolution question. 2010-15 -$777; top 5 trades 84% of 2020-26. Also found: MT5 orders a flat minute by the last minute that moved; with that rule all 78,680 MT5 M30 trades (NQ RTL, NQ GG, ES RTL) and 95 MES W1 trades match exactly; earlier weekly numbers unchanged. [Protocol](baseline/mes-weekly-flatten/PROTOCOL.md).

**[GG on weekly candles, flattened every session](baseline/gg-weekly-flatten/RESULTS.md) (2026-10-27, exploratory): weaker than weekly RTL and than a plain long.** User asked to run GG after the weekly RTL tests; same setup and controls, green signal week. Flattened: $3,544 / $15,996 (2016-19 / 2020-26), +0.33 / +0.18 R per trade, 2020-26 DD $18,760 (2022 -$12,903: 10 stops in 11 trades on bear-market breakouts; recovered May 2026). Held: $3,798 / $16,208. GG minus plain long -0.13 / -0.10 R (6 of 17 years better); GG's long sessions beat 11% / 27% of random placements, 2020-26 DD larger than 98% of them. Buy stop vs market entry on green weeks +0.10 / +0.13 R, intervals across zero. RTL + GG weekly together: 2020-26 $43.3k, DD $23.3k (plain long $37.6k, DD $14.1k). Simulator reproduces all 26,505 MT5 GG M30 trades and all 119 trades of a fresh MT5 GG W1 run; 13 tests pass. [Protocol](baseline/gg-weekly-flatten/PROTOCOL.md). Baseline unchanged.

**[Weekly RTL controls](baseline/rtl-weekly-flatten/CONTROL_RESULTS.md) (2026-10-27, exploratory): no edge beyond being long NQ on weekly bars.** User asked for the plain-long control and random timing. Plain long (buy every week's first open while flat, stop one weekly range below, same exit and flatten): +0.51 / +0.30 R gross per trade vs RTL +0.29 / +0.39; RTL minus plain -0.22 / +0.10 R, intervals across zero, RTL higher in 8 of 17 years; plain earns $8.7k / $37.6k vs $4.6k / $27.2k at 80-85% vs 55-59% time in market. Red-week market entry: RTL minus -0.37 / +0.05 R. Random timing of RTL's own long sessions (from the open; the protocol's version counted breakout fill days, a disclosed look-ahead): beats 52% / 81% of 912 / 1,626 shifts, short of 95%. Left: a smaller 2020-26 DD ($7.6k vs $14.1k plain; below 91% of shifts) — a risk hint. Market-entry path matches 165/166 trades of a fresh MT5 W1 control run (the other is the tester-start trade); 12 tests pass. [Control protocol](baseline/rtl-weekly-flatten/CONTROL_PROTOCOL.md).

**[RTL on weekly candles, flattened every session](baseline/rtl-weekly-flatten/RESULTS.md) (2026-10-27, exploratory): the flatten barely matters; weekly is a different, much bigger-risk trade.** User question: RTL on W1 bars, but flat at every session close and back in at the next open, as a prop account must be. Same roll-adjusted levels, flattened vs held: $4,563 vs $5,043 (2016-19), $27,199 vs $23,826 (2020-26; the recent gain is one trade stopped at 23:32 while held). 103 of 104 trades shared; the cost is mostly commission on ~22 daily round turns. Versus M30 at one contract: net R per trade +0.23 / +0.38 vs -0.01 / +0.05 and robust to +$2 costs, but 25 / 44 trades (2016-19 interval includes zero), median risk $357 / $1,528 per MNQ, recent net $27.2k vs $38.4k with DD $7.6k vs $5.8k. Profit is about in line with being long 55-59% of sessions (see the controls above). A 1-minute simulator reproduces all 25,833 MT5 M30 trades and all 92 trades of a fresh MT5 W1 run exactly; independent session-level re-simulation matches all 103 trades / 2,291 pieces; 9 tests pass. [Protocol](baseline/rtl-weekly-flatten/PROTOCOL.md). Baseline unchanged.

**[RTL VWAP full replay](baseline/rtl-vwap/REPLAY_RESULTS.md) (2026-10-27, exploratory): historical risk benefit survives full engine replay; no live filter adopted.** Exact reproduction of all 25,833 baseline trades, then gate new signals with close < full-session VWAP - A20. Net/DD $4,417/$2,143 -> $4,721/$986 early and $38,400/$5,781 -> $45,725/$3,158 recently. Sampled open-equity DD also falls ($2,348 -> $1,042; $5,942 -> $3,454). Both beat baseline scaled to matching holding time or planned risk. New trades add $887/$729; recent daily DD duration still grows 283 -> 328 days, and extra $1/trade makes early net -$303. Equal-R improvement is smaller; history is reused. Every candidate, execution and economic table independently verified; 22 VWAP tests pass. [Original VWAP study](baseline/rtl-vwap/RESULTS.md); [frozen replay protocol](baseline/rtl-vwap/REPLAY_PROTOCOL.md). Unchanged rule merits prospective validation, not further tuning or automatic adoption. **Evaluation (same day):** trade size and month do not explain it. Placebos that skip as many trades without VWAP, matched on planned risk or keeping the rule's monthly skip pattern, leave DD near baseline. The rule beats 99-100% of them on DD. The profit gain is fragile: it depends on the threshold (worse at -0.75) and on 2022. Next: the same rule on ES/YM/RTY. [Journal](JOURNAL.md); `python/check_rtl_vwap_placebos.py`. **Cross-instrument test, later the same day: does not transfer ([results](baseline/rtl-vwap/CROSS_RESULTS.md)).**

**[Drawdown research synthesis](baseline/rtl-market-regimes/SYNTHESIS.md) (2026-10-25):** accepting manageable drawdowns currently has stronger support than the tested timing filters. This is not proof all filters are exhausted or recovery is guaranteed. Preserve the warning-rule risk hint, distinguish exposure reduction from prediction, and assess account-level survivability and forward execution before deployment. Baseline unchanged.

**[RTL M30 MA agreement](baseline/rtl-ma-agreement/RESULTS.md) (2026-10-25, exploratory): no filter adopted.** Seven SMA lengths, five-of-seven primary agreement, pre-2016 flat bands and four fixed sensitivities. Primary up/down/mixed net $: -901/+2,744/+2,574 early; +13,051/+9,611/+15,738 recent. Skip mixed, skip down and only-up all reduce profit in both eras under every variant. Recent skip-down lowers profit 25% and daily-close DD 32.5%; its modest same-holding advantage does not repeat early and does not equalize dollar risk. Many profitable trades are already open when up-consensus returns; the future-timing split does not establish a live entry rule. Independently verified all 83,340 labelled rows, 159 summaries, 90 policy rows, bootstrap/placement outputs; 18 tests pass. [Plan](baseline/rtl-market-regimes/PLAN.md#ma-agreement-follow-up-authorized-2026-10-24-resumed-2026-10-25) complete; no full replay triggered.

**[RTL weekly signal gate](baseline/rtl-weekly-gate/RESULTS.md) (2026-10-25, exploratory): switching off on weekly sells cuts profit by 52-85%.** User's idea: stop new M30 RTL trades when a week breaks below a green prior week's low, resume when a week breaks above a red prior week's high. Off 33-45% of the time; primary (intraweek touch): $4,417 -> $650 (2016-19), $38,400 -> $16,548 (2020-26). Every sensitivity (week-close timing, close-confirmed, unadjusted prices) loses 52-85%. Skipped trades are better than kept ones in 7 of 8 cases (2020-26: +0.061 vs +0.037 R); no drawdown benefit. Weekly sell periods hold many of RTL's best dip-buying stretches, and both signals arrive late. Verifier 9/9, 9 tests pass. [Protocol](baseline/rtl-weekly-gate/PROTOCOL.md). No gate adopted.

**[RTL warning-based skip rules](baseline/rtl-warning-rules/RESULTS.md) (2026-10-25, exploratory): nothing beats trading every session; daily downtrend filtering looks exhausted for RTL on NQ.** Rule A (stop after a top-10% 5-session rise, resume on a bounce warning or after 20 sessions): +7% / -51% (2016-19 / 2020-26), sitting out 37-47% of sessions; all 18 variants lose 40-51% recently. Rule B (live-zigzag stop, bounce-warning resume): repairs most of the plain zigzag's damage (2%: -22% / -15% versus -82% / -42%) but still loses at 2-3%; at 5% it barely skips (+6% / +0%). No primary rule beats random time off; all "not promising". Rule B at 2% has a better profit-to-drawdown ratio (risk hint only). Verifier 7/7, 9 tests pass. [Protocol](baseline/rtl-warning-rules/PROTOCOL.md). No gate adopted.

**[Pullback and bounce warnings](baseline/rtl-pullback-stats/RESULTS.md) (2026-10-25, price statistics): "down a lot" finds lows, "up a lot" barely finds peaks.** Signals = top/bottom 10% of 5/10/20-session moves (plain and volatility-scaled, cutoffs from pre-2016); a hit = a 2/3/5% zigzag turn within 2 sessions. Bounce warnings: low within 2 sessions 21-53% of the time, 1.8-4.9x the volatility-matched base, all predictors/sizes/eras/sensitivities; still 1.25-2.1x versus simply knowing a fall is confirmed (post-hoc). Pullback warnings: 6-38% hits, 17-84% false alarms; only the 5-session rise for 5% drops passes. Rallies do not get tired: older rallies are less likely to end soon. Fixed rule: RTL test worth designing for 5% drops only. Verifier 10/10, 7 tests pass. [Protocol](baseline/rtl-pullback-stats/PROTOCOL.md). No gate adopted.

**[RTL downtrend crystal ball, early signals](baseline/rtl-downtrend-oracle/EARLY_RESULTS.md) (2026-10-25, exploratory): early costs far less than late; a pullback statistic is worth building.** Stop and resume both two sessions early still add +20% to +59% at every size and era (two late: -9% to +28%); with the resume exactly at the low, stopping up to five sessions early adds +8% to +130%. Fixed rule passes; raw closes agree. Caveats: the resume matters more than the stop (late resumes give up the rebound, the costliest window in dollars); in 2020-26 the early advantage is mostly in dollars, not R per trade; false alarms are not in the ceiling. Independent verification 7/7, 15 tests pass. [Addendum](baseline/rtl-downtrend-oracle/EARLY_PROTOCOL.md). No gate adopted.

**[RTL downtrend crystal ball](baseline/rtl-downtrend-oracle/RESULTS.md) (2026-10-24, exploratory): late, confirmation-based downtrend filters not worth pursuing (early warnings: see the addendum above).** Hindsight zigzag downtrends of 2/3/5/10% on daily closes; skip RTL from peak to trough, then the same signals 1-20 sessions late. On time, net profit would rise 36-202% (2016-19 / 2020-September 2026). One session late cuts the gain by half or more; break-even is 2-3 sessions late for 2-3% drops and fails by 3 sessions in 2016-19 at every size. The live zigzag (no hindsight) reacts 2-21 sessions late and cuts profit 10-82% at every size and era, usually worse than random time off. Fixed decision rule: no size passes at 3+ sessions late in both eras; raw closes agree. Independent verification 12/12, 10 tests pass. [Protocol](baseline/rtl-downtrend-oracle/PROTOCOL.md). No gate adopted.

**[RTL profits within flagged episodes](baseline/rtl-price-structure/EPISODE_RESULTS.md) (2026-10-24, descriptive): blanket chop avoidance removes useful upward moves.** Broad M30 wick/overlap, 20 bars, 2020-September 2026: contained trades net -$26,777; upper excursions +$37,677; total +$10,900. Those path signs repeat across all 18 M30 flag/window/era combinations, and a post-hoc control shows unflagged trades split the same way, so the split describes RTL trades generally, not chop. About 95% of recent winning dollars enter while the original wick flag remains active, so waiting for it to clear would miss most of them. After-clearance exits and late-in-hindsight submissions look better, but a winning move itself tends to clear the flag; causal episode age does not repeat between eras. No timing rule is supported. All 23,569 overlapping attribution rows, episode inventories and 678 summaries independently verified; 16 tests pass. [Plan](baseline/rtl-market-regimes/PLAN.md#profit-location-within-flagged-episodes-2026-10-24) completed for this attribution; MA agreement saved as a separate, untested proposal. No gate adopted.

**[RTL daily/M30 price structure](baseline/rtl-price-structure/RESULTS.md) (2026-10-24, exploratory): no filter adopted.** All four points of the [follow-up plan](baseline/rtl-market-regimes/PLAN.md#price-structure-follow-up-2026-10-24) complete. Fixed pre-2016 cutoffs, 20 bars with 10/40 sensitivities. M30 low-efficiency/high-overlap earns $1,071 / $9,089; high-wick/high-overlap earns $1,135 / $10,900 in 2016-19 / 2020-September 2026. Skipping these sacrifices profit; recent closed-trade drawdown rises. Daily omission retains 97% of recent profit and cuts daily-close DD 14%, but sensitivity/uncertainty and placement controls do not establish a stable filter. All 16,668 study trades, six feature panels, 584 outcome/coverage rows, bootstrap and placement controls independently verified; 12 tests pass. Tested wick dominance is a rolling average, not an exhaustive test of extreme visual patterns.

**[RTL daily trend x volatility](baseline/rtl-market-regimes/RESULTS.md) (2026-10-23, exploratory): no skip condition qualifies.** [Saved plan](baseline/rtl-market-regimes/PLAN.md), steps 1-5 complete. All six primary groups make positive net dollars in 2016-19 and 2020-September 2026; four smaller groups lack independent-week coverage. Mean planned risk rises $21.72 -> $78.95, while mean commission/R falls 0.095 -> 0.024. All 25,833 source trades and 16,668 primary trades independently verified; 16 tests pass. The incomplete Oct1 end-of-test trade is excluded. No gate adopted; conditional replay stages not triggered.

**[Tighter stop with a scaled target](baseline/stop-fraction/RESULTS.md) (2026-10-23, exploratory): rejected.** Stop at entry − 0.75 / 0.5 × candle, 1R target scaled with it, on NQ and YM (k = 1 reproduces the baseline). Gross R the same or lower (NQ 2020–26 +0.072 → +0.052 / +0.064), costs per R up, win rate 43% → 40% / 36%; net R per dollar risked worse in 16–17 of 17 years on both. NQ 2020–26 at one contract $38.4k → $19.3k / $13.7k.

**[The YM experiments on RTY (Russell 2000)](baseline/rty-unseen-instrument/RESULTS.md) (2026-10-23, descriptive): RTY behaves like YM.** CME RTY exists from 2017-07 only; symbol `M2KcontDTBNT20172026` ($0.50 per 0.1 tick, as MNQ/MYM). RTL gross R 2018–19 / 2020–26: RTY +0.019 / +0.025 (NQ +0.103 / +0.072, YM +0.082 / +0.014, ES +0.004 / −0.006). Net 2020–26: RTL −$3.5k, GG −$11.2k, both shorts about −$11–13k. Buy-stop gain over a plain long +0.050 / +0.040 R (intervals above 0); plain long −0.031 / −0.015. RTL H1 2020–26 +$3.1k PF 1.029. Across NQ/ES/YM/RTY (2018–26) the buy-stop gain is +0.04 R on the three others and +0.07 on NQ; only NQ's plain long is not negative.

**[Four baselines on YM (Dow)](baseline/ym-unseen-instrument/RESULTS.md) (2026-10-23, descriptive): a second unseen instrument does not confirm NQ.** Same EAs and settings on NQ, ES (re-imported as `MEScontDTBNT20102026_2`) and YM (`MYMcontDTBNT20102026`, $0.50/pt). Gross R per trade, RTL 2010–15 / 2016–19 / 2020–26: YM +0.036 / +0.056 / +0.014, NQ +0.006 / +0.081 / +0.072, ES −0.118 / −0.040 / −0.006; GG on YM +0.013 / +0.046 / +0.005. After $1.05 (0.06 R on MYM) 2020–26 loses: RTL −$2.5k PF 0.987, GG −$5.7k PF 0.971. RTL-short and GG-short lose on all three instruments in every period (YM 2020–26 −$15.8k / −$18.7k). **Plain-long control (audited):** the buy stop beats a market buy on YM by +0.080 / +0.057 / +0.032 R (intervals above 0, 15/17 years; NQ +0.041 / +0.072 / +0.064, ES +0.029 / +0.042 / +0.035); YM's plain long is slightly negative (−0.044 / −0.001 / −0.018). Recent YM weakness is mostly a smaller gain, about zero in 2025–26. **Ticks / H1:** MYM and MNQ pay the same $0.50 per tick, so commission in R is set by ticks per candle (YM M30 ~35 vs NQ ~74); gross edge does not grow with ticks above ~20 and is lower than NQ's at equal ticks. RTL H1 (correct cutoff) on YM: 2020–26 gross +0.028 R, net +$6.1k PF 1.048 (M30 −$2.5k); all years +$5.4k, 6/17 years positive. Selected after the user's hand runs.

**[MT5 versus prop fills tool and server clock](JOURNAL.md#2026-10-21-mt5-backtest-versus-prop-fills-tool) (2026-10-21, tooling):** `python/compare_mt5_nt8.py` pairs MT5 tester trades with prop fills from NT8's database (both clocks UTC). AMP's live `MNQZ26` runs on UTC, the research symbols on Chicago + 8 h, so both runband EAs got `ServerClock` (Auto: custom symbol = session clock, broker symbol = UTC with US-DST shift). Research ledgers reproduce exactly; on `MNQZ26` the EAs now flatten at 20:30 UTC.

**[Red breakdown versus new-high outside short](baseline/gg-outside/RED_BREAKDOWN_RESULTS.md) (2026-10-21, exploratory):** the marked red candle needs a new n-bar low and enlarged full range; a new high is optional. All 12 no-new-high settings lose net dollars in 2016–19 and 2020–26. At n=3/r=1.25, recent net/PF is −$6,192/0.965 without the new high versus −$10,635/0.774 with it. Both isolated MT5 EAs are available for manual tests; no short rule adopted.

**[Red outside-bar short correction](baseline/gg-outside/RED_SHORT_RESULTS.md) (2026-10-21, exploratory):** the signal is a *red* outside M30 candle; sell stop at its low, stop at its high. All 12 filtered settings lose net money in 2016–19 and 2020–26. Strict n=3: −$1,099 / −$10,252, PF 0.839 / 0.787; the earlier positive short screen used a *green* outside candle. No red-short rule adopted. `GG_red_outside_short` is available for manual MT5 tests with the filter enabled by default.

**[GG outside-bar short mirror](baseline/gg-outside/SHORT_RESULTS.md) (2026-10-20, exploratory):** 12 short-side MT5 filters plus a green-candle short control. Strict n=3 sells below the outside low: 2020–26 +$2,530, PF 1.169 on 190 fills, but 2016–19 −$236, PF 0.882; 2022 accounts for 90% of recent profit and nearby size settings weaken. No short rule adopted. The manually testable `GG_outside_short` EA has `UseOutsideFilter=true` by default.

**[GG full-range outside-bar screen](baseline/gg-outside/RESULTS.md) (2026-10-20, exploratory):** 12 GG-only filtered MT5 runs over n=1/3/5/10 and three size settings. The filter-off control reproduces all 17,570 GG trades. Strict n=1 stays profitable but lowers 2020–26 PF to 1.058 from 1.083; all n=3 settings lose in 2020–26. No GG filter adopted.

**[H1 versus M30, RTL and GG](baseline/timeframe-h1/RESULTS.md) (2026-10-15, exploratory):** eight matched uncapped MT5 runs at RR 0.5/1. H1 cuts recent trades 44–47%. At RR 0.5, H1 earns more in both eras, but recent DD rises 10% (RTL) / 42% (GG). At RR 1, recent net falls 27% / 50%; GG DD rises 50%. M30/RR 1 still earns more recent dollars than either H1 variant. H1 research copies enforce the existing half-hour session cutoff on ticks; all ledger/session audits pass. No baseline change.

**[MaxRedRun on the test extended to 2026-10-01](baseline/maxredrun/RESULTS.md#extended-test-to-2026-10-01-2026-10-13)
(2026-10-13): the red-run cap is dropped. The baseline is now `MaxRedRun = 0` (no cap), user decision.** The original
test stopped at 2026-07-14 although the symbol holds data to 2026-10-01. Extended (net of $1.05): off $38,534, PF 1.091,
DD 5,781; cap 3 $36,322, PF 1.097, DD 5,980; cap 1 (the frozen winner) $29,830, PF 1.125, DD 4,036, still passing. Cap 3
minus off is −$2,212 with an interval of −11,006 to +6,678, so in dollars the two cannot be told apart; per trade the
cap still adds +0.012 R. It helped in 2020–23 and cost money in 2024–26. The 58 new days alone decide nothing.
**Every study dated before 2026-10-13 used cap 3 as its baseline.** They are not rerun: the cap moves results by a few
percent. New studies use no cap.

**[ES minimum 50-tick candle width](baseline/es-minimum-width/RESULTS.md) (2026-10-11, exploratory): does not pass.**
Four full EA reruns use the built-in filter (MinCandleRange = 1250 quote points = 12.5 price points). Recent RTL gross
R falls +0.0018 -> -0.0207, net R improves slightly -0.0418 -> -0.0322 as costs fall; the improvement interval spans zero.
2016-19 is positive but has only 91 trades. Recent trades fall 9,623 -> 1,479; changed order lifetimes alter the entries.
Both baselines reproduce earlier ledgers; 69,422 complete paths audited. No filter adopted and no causal ES attribution.

**[Break-even stop after +1R](baseline/breakeven-stop/RESULTS.md) (2026-10-10, exploratory): rejected.** Baseline unchanged,
stop moved to the entry price once price touches +1R: net $6,485 → $5,404 / $37,981 → $33,727 (2016–19 / 2020–26), average
net R −0.004 → −0.009 / +0.060 → +0.053; 3/11 years better. Differences are within noise, DD is 5–11% lower. The trades it
cuts (touched +1R, came back to entry) are worth about zero in the baseline: 60% stop out, 39% recover to about +1.6R.

**[Baseline trade paths](baseline/trade-paths/RESULTS.md) (2026-10-10, descriptive):** every baseline trade followed quote by
quote. Per 100 trades (2016–26, both periods alike): 50 never touch +1R (44 stop, 6 closed at session end); 33 touch +1R and
never come back to entry (all win); 16 come back to entry (10 stop, 6 win). 45% of losers had been above +0.5R; 60% of winners
had been below −0.25R. At every level from −0.75R to +3R, holding on was worth slightly more than getting out there (mostly
+0.03 to +0.09R), and a trade back at entry is worth about the same whatever it did before. No rule tested; nothing to adopt.

**ES data for unseen-instrument tests (2026-10-08):** continuous ES 1-minute file built with the NQ rules
(`F:\DATABENTO\ES_16_YEARS\MT5_ES_continuous_2010-2026_ohlcv-1m.csv`, 2010-06-07 → 2026-10-07), input checks clean
([DATA_BUILD](reference/DATA_BUILD.md#es-build-2026-10-08)). Do not use the old ES conversion: 3 days hold spread prices.
Two ES-only data holes (2020-02-28, 2020-06-30). Imported as `MEScontDTBNT20102026`.

**[Baseline on MES](baseline/mes-unseen-instrument/RESULTS.md) (2026-10-08): the RTL edge does not transfer.** Unchanged
baseline EA and settings: MES mean R before costs −0.039 / +0.002 (2016–19 / 2020–26) vs MNQ +0.093 / +0.085, 95%
intervals apart. PF net 0.930 / 0.979; 15/17 years lose. The gap already exists before costs; its mechanism remains
unresolved (win rate 2–4 points lower). Treat MNQ results as unconfirmed on independent data.

**[Signal colour + control](baseline/signal-colour/RESULTS.md) (2026-10-08, exploratory): the edge is the buy stop, not the
colour or drift.** On MNQ a market-buy control with the same stop and exit earns ~0 R before costs (+0.009 / +0.007, audited). Green
signals nearly match red (no cap on either: +0.071 / +0.070 vs +0.081 / +0.071 R). RTL + GG together = ~2x net and ~2x DD
([equity chart](figures/rtl_gg_equity.png)). **GG run cap (2026-10-13): none passes, GG runs with no cap.** The RTL
train/test rule applied to green picks cap 5, which is worse than off on 2020–26 (net PF 1.082 vs 1.088, net $36.2k vs
$39.2k); the earlier GG figures used RTL's cap 3 untested. Both with no cap (the baseline since 2026-10-13), 2020–26:
$78.1k net, $9.1k DD on daily closes. At equal size the mix is only slightly smoother (daily swings 9% smaller,
worst month $2.2k vs $3.6k / $2.9k; inside the noise, nothing in 2016–19). In one account it needs two contracts 71% of
the time; split across several one-contract accounts it costs nothing. GG EA:
`mt5/experts/GG_r_MFE_buy-stop-entry_runband.cs`. **Same control on MES:** the buy stop beats the plain long there too,
by +0.029 / +0.044 / +0.042 R (2010–15 / 2016–19 / 2020–26, audited, all intervals above 0), about half the NQ gain. But the
MES plain long itself loses −0.15 / −0.08 / −0.04 R (NQ ≈ 0), so RTL fails there. The market's background decides.

**[Why ES differs](baseline/nq-vs-es/RESULTS.md) (2026-10-08, exploratory): resolution sensitivity, attribution open.**
Artificially coarsened NQ loses RTL performance: MT5 gross R -0.123 / +0.020 / +0.041 (2010-15 / 2016-19 / 2020-26)
versus native NQ +0.005 / +0.093 / +0.085. Coarsening changes signals, entries, stops and targets together. This establishes
sensitivity to the data grid; it does not establish that fewer candle ticks primarily cause ES's weakness. ES's negative
plain-long control remains a separate difference.

**[NQ fixed-grid resolution](baseline/granularity/RESULTS.md) (2026-10-09, exploratory):** all 30 runs, every grid origin:
wider price grids progressively reduce RTL minus control (2020-26 +0.078 -> +0.004 R). Ordered by steps per candle, the
NQ periods line up on roughly one curve (near 0 at ~15 steps, +0.06 to +0.09 R from ~30). This descriptive alignment
strengthens the resolution hypothesis without isolating its mechanism. No cutoff or filter adopted. Logger fix:
market-entry controls omit fast stops; all 2026-10-08 ledgers re-audited (<= 0.005 R change).

**[Complete paths: NQ / coarse NQ / ES](baseline/path-interaction/RESULTS.md) (2026-10-09, exploratory):** recent broad
effective-step comparisons find lower ES +1R reach and more stop-first paths, with similar close retention after +1R.
The plain-long gap versus coarse NQ is concentrated in smaller candles in that comparison. Three-instrument overlap is
limited and native-tick matching changes the population and several conclusions; these are associations, not a resolved
ES mechanism. The subsequent full minimum-width test above does not produce positive recent ES RTL expectancy.

**[Q24 trade-result streaks](baseline/q24-trade-streaks/RESULTS.md) (2026-10-07): no predictive or daily-stop gate passes.**
Current RTL ledger, 14,968 trades, $1.05 costs: after three same-session losses the next-trade win rate
is 41.9%/41.1% (baseline 43.4%/43.0%); mean-R difference intervals include zero. Five-win daily
streaks have only 2/13 next trades. Session stops after 3–5 losses reduce drawdown but improve
dollars in only 5–6/11 years; retain as a risk trade-off, no adoption. Sequence tests and independent
replay of all states/20 policies pass. [Protocol](baseline/q24-trade-streaks/PROTOCOL.md).

**Trendline research (2026-10-04):** Q14 asked the Q11/Q12 questions for rising
trendlines (consecutive higher swing lows, one week). Signals at intact trendline
support do **worse** than every other signal in both periods (PF 1.029/0.950 vs
1.114/1.124); broad contact is worse too. No filter ([results](setups/trendlines/uptrend-bounce-long/q14-trendline-support/RESULTS.md),
[index](setups/trendlines/README.md)). **Q15 falling resistance lines pass the gate** ([results](setups/trendlines/downtrend-breakout-long/q15-falling-resistance/RESULTS.md)):
red signals pressing into an intact falling line from below, PF 1.325/1.332 vs 1.088/1.090,
avg R +0.093/+0.110 vs -0.012/+0.056, 412/693 fills, 8/11 years; sensitivities and broad agree.
Caveats: R intervals include zero, 2023-25 flat, partial 2026 large, gap is in entries below
the line (not true breaks). [Q16 audit](setups/trendlines/downtrend-breakout-long/q16-resistance-concentration/RESULTS.md): broadly spread
(887 lines, max 5 fills per line), survives every year/week deletion and trimming. Next: user chose a
stand-alone candidate-only EA (whole frozen group primary; entry-below-line as a label).
**[Q17](setups/trendlines/downtrend-breakout-long/q17-standalone/RESULTS.md): traded alone, the candidates do not survive** the frozen rule: PF 1.242/1.238
but mean R +0.039/+0.050 vs baseline -0.004/+0.060, 4/11 years. The ~40% of trades freed from
baseline blocking are break-even. Shared trades are identical to the baseline. No filter or sizing.

**Horizontal breakouts (Q18) pass both stages** ([results](setups/horizontal/resistance-breakout-long/q18-breakout/RESULTS.md)): red signals
whose buy stop sits at an intact one-week swing-high level, approached from below. Traded alone
(candidate-only EA, gate verified on all 52,070 signals): 1,083/1,685 trades, PF 1.164/1.204, mean R
+0.062/+0.110 vs baseline -0.004/+0.060, 8/11 years; recent interval excludes zero; freed trades
hold up. Caveats: 2016-19 weak (+$1.7k), 2010-15 negative (worse than baseline 5/6 years), OHLC
only (generated ticks not a stop criterion, user 2026-10-05). Nothing adopted. Manual-run EA:
`mt5/experts/RR_r_MFE_buy-stop-entry_breakout.cs`. [Q19 audit](setups/horizontal/resistance-breakout-long/q19-breakout-concentration/RESULTS.md):
broadly spread (max 5 trades per level), survives every year/week deletion; paired mean-R difference vs
RTL +0.066/+0.050, intervals just include zero per period, exclude it pooled. Next: forward/demo evidence.

**[Q20](setups/trendlines/uptrend-bounce-long/q20-trendline-limit/RESULTS.md) (2026-10-05): a buy limit resting on the Q14 rising line fails.**
Stop 0.5 x ATR, baseline 1R exit, any candle colour: PF 0.773/0.969, mean R -0.238/-0.023 (1,484/2,370 trades);
45% stopped in the fill bar (price goes through the line); trade-through and stop 0.25/1.0 x A sensitivities lose too;
beats the regime-matched random-distance control in 2/9 years. 9 MT5 runs replayed in Python with 0 mismatches.
Nothing adopted.

**[Q21](setups/trendlines/uptrend-breakdown/q21-breakdown-short/RESULTS.md) (2026-10-06): shorting the break of the Q14 rising line fails.**
Red M30 candle closing below a live line -> sell stop at its low, stop at its high, next bar only, 1R bar-close exit
(first short-side study). PF 0.893/0.916, mean R -0.081/-0.025 (558/928 trades); loses before costs too; 51% stops vs
32% targets. Beats "any red bar in the same regime" (C1) in mean R but 6/11 years, bootstrap includes zero; S1 (deeper
break) also loses; every red-candle short loses on NQ (C2 PF 0.84/0.97). 4 MT5 runs replayed, 0 mismatches. Nothing adopted.
Exploratory 2R target (user request, plan fixed first): also fails, PF 0.916/0.891, mean R -0.050/-0.041. Red-candle
shorts lose in bear regimes too (descriptive).

**[Q22](setups/trendlines/uptrend-breakdown/q22-breakdown-rtl/RESULTS.md) (2026-10-06): RTL longs at or after a rising-line break - no gate passes.**
RTL buys on the red breakdown candle are worse than every other signal (PF 1.010/0.831 vs 1.111/1.123, avg R -0.070/-0.069
vs -0.002/+0.065, 7/11 years; 2020-26 interval excludes zero), but the S1 (deeper break) sensitivity disagrees, so no skip
filter. Signals in the 10 bars after a break: no difference. With Q21: the break bar pays in neither direction.
**[Q23](setups/horizontal/support-breakdown-short/q23-support-breakdown/RESULTS.md) (2026-10-07): the Q18 mirror short fails stage 1; short-side level research stops.**
Green signal's sell stop at an intact swing-low level approached from above: better than other green signals (7/11 years)
but PF 0.992/1.038, N = 3 disagrees. The short mirror baseline (stage 0 MT5 run) loses in every period, PF 0.750/0.916/0.974,
confirming the user's manual test. Every short tried in Q21-Q23 loses on NQ.

**[Q25](setups/horizontal/support-reclaim-long/q25-support-reclaim/RESULTS.md) (2026-10-07): buying the reclaim of a broken swing-low level fails.**
Buy stop at the level after a red candle closes below it, stop at its low, 3-bar life: PF 1.042/1.063 but mean R
-0.073/-0.051; worse than the candle-high entry (C1) in 2020-26; 5/11 years. 58% of orders cancelled (low taken first),
a third of fills stopped in the fill bar. Post hoc only: risk >= 1 x ATR positive in both periods. Execution fact: inside a
minute the tester spread is 0.01, so a buy stop fills only when the bid trades at it (14,541 orders replayed, 0 unexplained).
Exploratory follow-up without cancellation on a touch of the low (user's original design): also fails, PF 0.964/1.059,
mean R -0.113/-0.006, below C1 in both periods, 4/11 years; the added low-taken-first trades are mixed (PF 0.855/1.052).

**Level research:** Q13 audited Q12's previous-week-low lead. Its 276 fills
represent 126 weekly events; earlier advantages survive single-year/week
deletions, but recent dollar profit is concentrated in 2025-2026 and the small
recent R advantage is fragile. Trimming/equal-event comparisons stay positive;
cluster intervals include zero. Inconclusive, no filter
([results](setups/horizontal/support-bounce-long/q13-weekly-low/RESULTS.md), [level index](setups/horizontal/README.md)).
Q12's broader swing/session contact comparisons remain inconsistent across periods.
[Speed research is archived](setups/horizontal/support-reclaim-long/q09-reclaim-speed/ARCHIVE.md).

## The strategy (current research baseline)

| | |
|---|---|
| Signal | The last closed M30 candle is red |
| Entry | Buy stop at its high; stop loss at its low; risk = candle range |
| Exit | Market exit after the first bar that closes ≥ entry + **1.0R**; flatten at 23:30 |
| Filter | None since 2026-10-13: `MaxRedRun = 0` (no cap; it was 3 until then), `MinLocation = 0` (off) |
| Session safety | `FlattenFallback = true` + `UseEarlyCloseCalendar = true`: always flat at session end, including early closes |
| Sizing / costs | 1 contract; $1 per round-turn modelled in Python (real cost $1.05) |
| EA | [`mt5/experts/RR_r_MFE_buy-stop-entry_runband.cs`](../mt5/experts/RR_r_MFE_buy-stop-entry_runband.cs) (+ `early_closes.mqh`) |
| Data | `MNQcontDTBNT20102026`: NQ rebuilt from Databento with a consistent clock ([DATA_BUILD.md](reference/DATA_BUILD.md)), priced as MNQ |

**Execution qualification (2026-10-02):** the figures below use one-minute OHLC
modelling. The [averaging study](baseline/averaging-entry/RESULTS.md) found that changing
to finer generated ticks reduced matched baseline net at $1.05/contract from
$6,485 to $612 (2016–19) and $37,981 to $19,435 (2020–26). Both modes use the
same minute data; neither is real-tick validation. The user accepts one-minute
OHLC for further raw screening to avoid slow generated-tick runs. Keep this
execution sensitivity in mind when interpreting results or considering live
sizing. The research baseline rules stay unchanged.

**Current baseline, no cap** (one-minute OHLC, calendar on, net of $1.05, 1 contract, RR 1.0):

| Period | Trades | Net $ | Net PF | Net DD $ | Avg net R |
|---|---:|---:|---:|---:|---:|
| 2020-01-02 → 2026-10-01 | 10,502 | 38,534 | 1.091 | 5,781 | +0.048 |
| 2020-01-02 → 2026-07-13 | 10,165 | 38,890 | 1.097 | 5,781 | +0.047 |
| 2016-01-01 → 2019-12-31 | 6,167 | 4,417 | 1.064 | 2,176 | −0.014 |

**Earlier OHLC results with `MaxRedRun = 3`** (rebuilt data, calendar on, net of $1 commission, 1 contract):

| Period | RR | Trades | Net $ | Net PF | Net DD $ | Avg net R |
|---|---:|---:|---:|---:|---:|---:|
| 2020-01 → 2026-07 | 1.0 | 9,272 | 38,433 | 1.108 | 4,837 | +0.061 |
| 2020-01 → 2026-07 | 2.5 | 7,328 | 40,524 | 1.119 | 4,530 | +0.092 |
| 2016 → 2019 | 1.0 | 5,699 | 6,816 | 1.111 | 1,427 | +0.004 |
| 2016 → 2019 | 2.5 | 4,514 | 8,858 | 1.150 | 1,538 | +0.025 |

The edge is thin, and all of 2015–2026 has been looked at. No untouched data is left for validation.
Data before 2016 had different market hours (trading until ~16:30 Chicago) and is no longer a reference period.

## Decisions

**Adopted**
- **No red-run cap (`MaxRedRun = 0`), decided 2026-10-13.** History: cap 3 was chosen on 2015–19 by a pre-set
  rule and tested frozen on 2020–26 (PF up in 6 of 7 years, DD −17%, profit flat). On clean data
  ([check](baseline/maxredrun/RESULTS.md)) training picked cap 1 (PF +0.036, DD −30%, profit −23%) and the user
  kept cap 3 as the balanced choice (DD −16%, profit −2%) on 2026-10-01. On the test extended to 2026-10-01, cap 3
  no longer lowers drawdown (5,980 vs 5,781 for off) and earns 5.7% less, so the user dropped it. Cap 1 still
  passes and stays the conservative alternative. Per trade the cap still adds about +0.012 R, so look at it
  again if sizing ever moves from a fixed contract count to a fixed dollar risk.
- `FlattenFallback` fix (bug: positions were held up to 6.5 days).
- Rebuilt data (`MNQcontDTBNT20102026`) and the early-close calendar: no trade crosses
  a session any more. Results match the old data closely, so earlier entry findings stand.
- **RR = 1.0** (2026-10-01). On clean data, 2.0–3.0 didn't beat 1.0 in both periods by the
  pre-set rule ([check](baseline/rr-clean-data/RESULTS.md)). Revisit only with a new reason, e.g.
  measured live slippage.

**Rejected** (evidence kept, don't retest without a new reason)
- ES minimum 50-tick candle width ([results](baseline/es-minimum-width/RESULTS.md), 2026-10-11): full rerun remains
  negative before and after costs in 2020-26; earlier positive sample has only 91 trades. No ES filter adopted.
- Q15-Q17 falling trendline resistance: passed the attribution gate (Q15) and the concentration audit
  (Q16), but traded alone (Q17) mean R +0.039/+0.050 does not beat the baseline -0.004/+0.060 and only
  4/11 years; freed trades break-even. No filter, stand-alone strategy or sizing change.
- Q14 rising trendline support ([results](setups/trendlines/uptrend-bounce-long/q14-trendline-support/RESULTS.md),
  [protocol](setups/trendlines/uptrend-bounce-long/q14-trendline-support/PROTOCOL.md)): candidate/rest PF 1.029/1.114 and
  0.950/1.124, avg R -0.029/-0.038; 5/11 years better; two-week and N=3 checks
  also worse recently. Broad unbroken-line contact also worse in both periods. No filter.
- Q12 broad support-origin contact ([results](setups/horizontal/support-bounce-long/q12-broad-support/RESULTS.md),
  [protocol](setups/horizontal/support-bounce-long/q12-broad-support/PROTOCOL.md)): primary contact/rest PF
  1.137/1.061 earlier, 1.084/1.143 recently; mean R difference +0.028/-0.029,
  5/11 years better. Two weeks and N=3 also reverse. No broad filter supported;
  broad previous-week contact remains a distinct small-sample lead, not ruled out.
- Q11 one-week M30 swing-low support ([results](setups/horizontal/support-bounce-long/q11-level-visit/RESULTS.md),
  [protocol](setups/horizontal/support-bounce-long/q11-level-visit/PROTOCOL.md)): candidate/rest PF 1.201/1.087 and
  1.140/1.099, avg R +0.036 / +0.005 better, 7/11 years; all intervals include
  zero and N = 3 disagrees, so no full rerun. Recently, signals with no level
  nearby (PF 1.191) do better than the candidates. Q10's weekly lead not reproduced.
- Q10 support-interaction screen ([results](setups/horizontal/support-bounce-long/q10-support-interaction/RESULTS.md)).
  **Primary, original exit:** current-session interaction/rest PF 1.179/1.079
  earlier versus 1.086/1.114 recently; previous session flips too. Previous-week
  interactions beat the rest in both periods (PF 1.707/1.451, 9/11 years) but
  with only 72/137 fills, so no candidate qualifies. The fixed 1R SL/TP run is
  secondary context and does not replace the original bar-close exit.
- **Archived direction:** Q9 fast-recovery candidate ([results](setups/horizontal/support-reclaim-long/q09-reclaim-speed/RESULTS.md),
  [protocol](setups/horizontal/support-reclaim-long/q09-reclaim-speed/PROTOCOL.md)): 130/218 matched current-session pairs
  show no reliable upward advantage after the M30 close; all candidate gates
  fail. The Q8 two-sided R effect weakens/reverses in lagged-volatility units,
  consistent with smaller reclaim signal ranges. Intrabar/early-minute entry
  follow-ups are parked, not next steps; no EA change.
- Q8 support-reclaim filter ([results](setups/horizontal/support-reclaim-long/q08-breach-reclaim/RESULTS.md),
  [protocol](setups/horizontal/support-reclaim-long/q08-breach-reclaim/PROTOCOL.md)): current-session reclaims more often
  precede a +0.5R endpoint after 90 minutes (+6.1 / +3.1 percentage points), but
  mean price return and filled-trade PF do not improve across both periods.
  A post-hoc check shows the recent excess is two-sided dispersion (-0.5R tail
  also rises); only 2016-19 hints at upward bias. No strategy filter adopted.
- Q6/Q7 first price-level screen ([results](setups/horizontal/support-bounce-long/q06-q07-price-levels/RESULTS.md),
  [protocol](setups/horizontal/support-bounce-long/q06-q07-price-levels/PROTOCOL.md)): previous-session near-support PF rankings
  disagree and the earlier near group is sparse; resistance within 1R remains
  profitable in both periods at all predefined cutoffs. No filter. Current-session
  and previous-week comparisons also provide no reason to avoid nearby highs.
  Pivot zones, level interaction and role reversal remain separate questions.
- Trend-conditioned target RR on the unchanged RTL baseline
  ([results](baseline/trend-rr/RESULTS.md), [protocol](baseline/trend-rr/PROTOCOL.md)):
  primary mild/strong mappings reduce net/DD in both usual comparison periods;
  historical annual selection also fails the required improvement. Fixed 1R stays.
- Minimum red count, drop size, `location` filter, 10 other bar features.
- Q1 interrupted decline, Q2 recovery after a new low.
- Fixed take-profit at 1R (first touch): worse than the bar-close exit in both periods.
- Resting limit above the target to "capture the wick" (estimate from MFE, 2026-10-01).
  Winners give back 0.38R / 0.32R on average from their best point (2015–19 / 2020–26),
  but a limit at 1.5–4R is worse at every level in both periods (2020–26: $30.7–35.5k
  vs $37.4k). It caps the big runners, which are worth more than the give-back.
- Trailing stop after +1R at 0.25 / 0.5 / 1.0R (full MT5 runs, 2026-10-01): clearly
  worse in 2015–19 at every distance; mixed in 2020–26. Rejected by the pre-set rule.
  The bar-close exit stays.
- Break-even stop: stop moved to the entry price once price touches +1R, bar-close exit kept
  ([results](baseline/breakeven-stop/RESULTS.md), 2026-10-10). Worse on net $ and average net R in both
  periods (within noise); DD 5–11% lower for 11–17% less profit. Don't retry other trigger levels.
- Buy-stop-limit entry (an experiment; not used for testing).
- Switching off session blocks (time of day): every block is profitable in both periods, and
  none is consistently weak ([results](baseline/time-of-day/RESULTS.md)). Trade windows unchanged.
- Standalone buy-limit entry near the candle low (offsets 80/90/95%, plus 80% with RR 2):
  loses in every year of 2016–19 at every setting. In 2020–26 it's profitable but weaker than
  the baseline, concentrated in ~20 trades, and positively correlated with it
  ([results](baseline/limit-only/RESULTS.md)).
- One equal-sized averaging limit near the original stop, original target kept
  ([full study](baseline/averaging-entry/RESULTS.md), 2026-10-02): 5/10/20% distances all
  worse in the OHLC model; 10% also worse in both periods with generated ticks.
  The added leg loses money in every year from 2016 through partial 2026.

**Open**
- **Q18 horizontal breakout lead** ([results](setups/horizontal/resistance-breakout-long/q18-breakout/RESULTS.md)): passed attribution and stand-alone
  stages under one-minute OHLC. Q19 audit done (broad, not concentrated). Next: forward/demo evidence; user is making manual MT5 runs.
- **Standalone buy limits** ([results](baseline/limit-only/RESULTS.md)): offsets
  80/90/95% below signal high are profitable in 2020–26 but lose in every
  year of 2016–19. No adoption; retain the separate research EA. Tested the
  archived high-trigger behavior, using one-minute OHLC only.
- **Symbol:** use `MNQcontDTBNT20102026_2` (rebuilt, tail bars dropped) for all new runs.
- **Live sizing:** decide at the end. Real cost is $1.05/contract; slippage is unknown.

## Next steps, in order

1. **Entry-shape questions:** Q1–Q5 all answered, no filter (incl. signal-candle shape).
   New ideas go into the Inbox in [RESEARCH_QUESTIONS.md](reference/RESEARCH_QUESTIONS.md).
   **Price-level context:** Q6/Q7 session/week proximity screen complete, no filter.
   Q8 support reclaim complete: a +0.5R response-frequency association that is
   mostly wider dispersion in signal-R units (both tails), no stable RTL filter.
   Q9 speed is archived. Q10 is complete; its original-exit screen is primary.
   [Q11](setups/horizontal/support-bounce-long/q11-level-visit/RESULTS.md) one-week swing-low support: small, unconfirmed
   edge, no filter. Open inbox ideas: levels approached from below, level history.
   See the [level-study index](setups/horizontal/README.md); no immediate-entry speed work
   is queued. Resistance paths, level history and role reversal remain separate.
2. Execution sensitivity remains unresolved; do not equate OHLC screening
   profits with verified fills. Further tick-generation runs are not planned.
3. Sizing: at the real cost ($1.05/contract), "fixed $200 risk, max 5 contracts" beats
   1 contract on net/DD in 2020–26 but not in 2015–19. Sizing does not change the RR
   answer. Keep 1 contract for research; decide live sizing at the end.

## Study index

| Date | Study | Verdict |
|---|---|---|
| 10-13 | [MaxRedRun, test extended to 2026-10-01](baseline/maxredrun/RESULTS.md#extended-test-to-2026-10-01-2026-10-13) | Cap 3 no longer lowers drawdown and earns 5.7% less; cap dropped, baseline is no cap |
| 10-13 | [GG run cap and RTL + GG equity](baseline/signal-colour/RESULTS.md#gg-run-cap-and-the-combined-equity-curve-2026-10-13) | No cap passes for GG; red and green earn about the same; together = twice the size |
| 10-11 | [ES minimum candle width](baseline/es-minimum-width/RESULTS.md) ([protocol](baseline/es-minimum-width/PROTOCOL.md)) | 50-tick rule fails: recent RTL gross/net negative, paired net improvement uncertain; earlier 91 trades; no adoption |
| 10-10 | [Baseline trade paths](baseline/trade-paths/RESULTS.md) | Descriptive: path tree, where losers and winners had been, level map. Holding is slightly positive at every level; no early cut or take-profit point |
| 10-10 | [Break-even stop after +1R](baseline/breakeven-stop/RESULTS.md) ([protocol](baseline/breakeven-stop/PROTOCOL.md)) | Rejected: worse on net $ and average R in both periods; cut trades are worth about zero in the baseline |
| 10-07 | [Q24: trade-result streaks](baseline/q24-trade-streaks/RESULTS.md) | No reliable next-trade prediction; five wins too sparse; loss-based session stops reduce DD but fail yearly consistency; no rule adopted |
| 10-04 | [Q18: horizontal swing-high breakout](setups/horizontal/resistance-breakout-long/q18-breakout/RESULTS.md) | **Passes both stages** (attribution, stand-alone EA); first level lead to survive own execution; OHLC only, weak 2016-19 |
| 10-04 | [Q17: stand-alone falling-resistance EA](setups/trendlines/downtrend-breakout-long/q17-standalone/RESULTS.md) | Does not survive own execution: PF 1.24 but mean R below baseline recently, 4/11 years |
| 10-04 | [Q15: falling trendline resistance](setups/trendlines/downtrend-breakout-long/q15-falling-resistance/RESULTS.md) | **Passes the gate** in both periods with both sensitivities; qualifies for a full MT5 run protocol; 2023-25 flat |
| 10-04 | [Q14: rising trendline support](setups/trendlines/uptrend-bounce-long/q14-trendline-support/RESULTS.md) | Worse than every other signal in both periods; loses money recently; no filter |
| 10-04 | [Q11: one-week swing-low support](setups/horizontal/support-bounce-long/q11-level-visit/RESULTS.md) | Slightly better than the rest in both periods, but small, intervals include zero, N = 3 disagrees; no filter |
| 10-03 | [Q10: support interaction](setups/horizontal/support-bounce-long/q10-support-interaction/RESULTS.md) | Original exit primary: session levels flip between periods; previous-week better in both but too few fills; no filter |
| 10-03 | [Q9: recovery speed](setups/horizontal/support-reclaim-long/q09-reclaim-speed/RESULTS.md) | Archived direction; evidence retained, no speed/early-entry follow-up queued |
| 10-03 | [Q8: support breach and reclaim](setups/horizontal/support-reclaim-long/q08-breach-reclaim/RESULTS.md) | More +0.5R responses after current-session reclaims; mixed mean return and PF, no filter |
| 10-03 | [Q6/Q7: support proximity and overhead room](setups/horizontal/support-bounce-long/q06-q07-price-levels/RESULTS.md) | No filter from previous-session primary or predefined neighbors; current-session/week sources retained separately |
| 10-02 | [RTL trend-conditioned RR](baseline/trend-rr/RESULTS.md) | Primary mappings and annual selection fail to improve on fixed 1R; no forward test |
| 09-28/29 | [Entry filters and bar features](reference/RESEARCH_RESULTS.md) | Only the red-run cap survives; location and other features don't |
| 09-29 | [MaxRedRun train/test](reference/RESEARCH_RESULTS.md#next-steps) | Cap 3 passes out of sample; the effect is small |
| 09-30 | [Preceding candles Q1/Q2](baseline/q01-q02-preceding-candles/RESULTS.md) ([protocol](baseline/q01-q02-preceding-candles/PROTOCOL.md)) | No filter adopted; the periods disagree |
| 09-30 | [Exit estimate and data review](reference/EXIT_AND_DATA_REVIEW.md) | First-touch exit worse; several data caveats |
| 09-30 | [Exit thresholds](baseline/exit-threshold/RESULTS.md) ([protocol](baseline/exit-threshold/PROTOCOL.md)) | Fixed TP worse; RR comparison distorted by the flatten bug |
| 09-30 | [RR 0.5–5.0 grid](baseline/rr-optimization/RESULTS.md) | Noisy curve; RR>1 gains were mostly multi-day holds |
| 10-01 | [Flatten fallback fix](baseline/flatten-fallback/RESULTS.md) | Bug fixed; baseline barely changes; RR still open |
| 10-01 | [Trailing stop after +1R](baseline/trailing-stop/RESULTS.md) | Rejected at all distances; keep the bar-close exit |
| 10-01 | [Data rebuild](reference/DATA_BUILD.md) | Clean NQ series from Databento source; old data was shifted 1 h in DST-mismatch weeks |
| 10-01 | [Early-close calendar](baseline/early-close-calendar/RESULTS.md) | No overnight holds left; on clean data 2.5R beats 1R in both periods |
| 10-01 | [RR 1.0 vs 2.0 / 2.5 / 3.0, clean data](baseline/rr-clean-data/RESULTS.md) | Rule not met by $78 → RR stays 1.0; higher RR never meaningfully worse |
| 10-01 | [MaxRedRun train/test, clean data](baseline/maxredrun/RESULTS.md) | Cap confirmed (PF up, DD down); cap 1 = safest, cap 3 = balanced |
| 10-02 | [Standalone buy-limit entry](baseline/limit-only/RESULTS.md) ([protocol](baseline/limit-only/PROTOCOL.md)) | Rejected: loses every 2016–19 year at every offset (incl. 80% / RR 2) |
| 10-02 | [Time of day](baseline/time-of-day/RESULTS.md) | No block to switch off; every block profitable in both periods |
| 10-02 | [Q3: overlap vs staircase](baseline/q03-overlap/RESULTS.md) | No group loses in both periods; no filter |
| 10-02 | [Q4: pullback vs broader move](baseline/q04-context/RESULTS.md) | All groups profitable in both periods; no filter |
| 10-02 | [Q5: signal-candle shape](baseline/q05-candle-shape/RESULTS.md) | Doji and full body each lose in one period only; no filter |
| 10-02 | [Near-stop averaging entry](baseline/averaging-entry/RESULTS.md) ([protocol](baseline/averaging-entry/PROTOCOL.md)) | Rejected in both models; also exposes material baseline execution sensitivity |
| 10-02 | [Standalone buy-limit entry](baseline/limit-only/RESULTS.md) ([protocol](baseline/limit-only/PROTOCOL.md)) | Positive recently, negative in every earlier year; no adoption; OHLC only |

## How we test

- Fix definitions and the selection rule **before** running. Keep negative results.
- Use one-minute OHLC for raw screening per the user's 2026-10-02 preference;
  document intraminute uncertainty without automatically launching generated ticks.
- Confirm any filter with a **full MT5 rerun**. Removing rows from a CSV misses the
  changed entries (a skipped trade frees the position for another one).
- Report **both** net $ and average net R, and say which one decides.
- Look for broad regions, not the best single grid step. Neighbouring steps differ by ±$4–5k from noise.
