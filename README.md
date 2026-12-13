# RTL strategy research

**Start with [docs/STATUS.md](docs/STATUS.md)**: the current strategy, what's decided,
what's open, and an index of every study, on one page.
**[docs/JOURNAL.md](docs/JOURNAL.md)** is the short day-by-day log of what we did and found.

MT5 expert advisors, NinjaTrader 8 strategies and Python research tools for bar-only entry experiments.
Run the commands below from this project root. The existing `venv/` stays here.

## Where things live

| Path | Contents |
|---|---|
| `mt5/experts/` | Current MT5 sources, including the base, runband, and feature EAs |
| `mt5/experts/shorts/`, `mt5/experts/window_rr/` | Specialized variants |
| `mt5/archive/` | Older strategies, preserving the user's archived files |
| [`nt8/`](nt8/README.md) | RTL 0.1R + GG 1R in one NT8 simulation strategy, setup and verification |
| `python/` | Analysis and verification command-line scripts |
| `docs/` | Research questions, protocols, findings, and diagrams |
| `data/legacy/` | Historical CSVs with potentially different settings |
| `Reports/` | Generated runs, INIs, compiler logs, CSVs, HTML reports; gitignored |

The legacy `.cs` files under `mt5/` contain **MQL5**. Their names are retained to preserve
history. Compile a copied `.mq5` file with MetaEditor, or use the optional
`SnapshotBars` input in the runband EA for research exports. Installed terminal
copies are separate from these project sources.

Installed EA folders and the shared runner are described in the
[MT5 research EA catalog](docs/reference/MT5_RESEARCH_EAS.md).

All study docs are mapped by setup type in [docs/README.md](docs/README.md); the
current state is in [docs/STATUS.md](docs/STATUS.md). Start with [research results](docs/reference/RESEARCH_RESULTS.md) and the
[question checklist](docs/reference/RESEARCH_QUESTIONS.md). The
[preceding-bar protocol](docs/baseline/q01-q02-preceding-candles/PROTOCOL.md) fixes the definitions
for the first two questions before inspecting their outcomes. Their
[first study is complete](docs/baseline/q01-q02-preceding-candles/RESULTS.md); neither new filter
was adopted.

The [exit and data review](docs/reference/EXIT_AND_DATA_REVIEW.md) reproduces the +1R
first-touch estimate and records the synthetic session clock, outstanding
data-provenance questions, and proposed next research direction.
The subsequent [full MT5 exit study](docs/baseline/exit-threshold/RESULTS.md) compares
five bar-close thresholds and fixed TP 1R. It keeps 1R as baseline pending a
session-clock check of cross-date positions; 2R remains a research candidate.
The later [corrected 46-pass RR optimization](docs/baseline/rr-optimization/RESULTS.md)
uses the intended cap-3 inputs and identifies 2.5R as a profit/drawdown candidate
and 3.5R as the sample's net-profit leader. Current scope is technical strategy
research, with session handling a separate sensitivity and account-policy
studies deferred.

## Existing commands

```powershell
.\venv\Scripts\python.exe python\analyze_features.py --list
.\venv\Scripts\python.exe python\analyze_features.py --feature location --commission 1
.\venv\Scripts\python.exe python\analyze_runlength.py data\legacy\trade_stats_rr_1.0.csv --commission 1
.\venv\Scripts\python.exe python\verify_location_validation.py Reports\location_validation_20260929
.\venv\Scripts\python.exe python\evaluate_maxredrun_train.py Reports\maxredrun_train_20260929
.\venv\Scripts\python.exe python\analyze_preceding_candles.py Reports\preceding_candles_20260930
.\venv\Scripts\python.exe python\analyze_flatten_study.py Reports\flatten_fallback_20261001
.\venv\Scripts\python.exe python\analyze_trailing_study.py Reports\trailing_stop_20261001
.\venv\Scripts\python.exe python\estimate_first_touch.py
.\venv\Scripts\python.exe -m unittest discover -s python -p "test_*.py" -v
```

The legacy CSV is not a matching baseline for the current runs. Scripts in
`python/` import one another from that directory when launched as above.
Pass explicit CSV paths for reproducible research; automatic discovery is a
convenience for older commands. Python research needs NumPy; `analyze_drop.py
--plot` additionally uses matplotlib. Verification uses the standard library.

The current research baseline is `MaxRedRun=0` (no cap, since 2026-10-13; it was 3), `MinLocation=0`. Strategy
defaults are not changed by the research setup. No test shown here establishes
live profitability or untouched out-of-sample confirmation.

The [near-stop averaging study](docs/baseline/averaging-entry/RESULTS.md) (2026-10-02)
rejects one extra contract near the original stop. It also finds material
baseline sensitivity to tick-generation mode. The user accepts one-minute OHLC
for subsequent raw screening; no further generated-tick tests are planned.
Recheck the saved studies with:

```powershell
.\venv\Scripts\python.exe python\analyze_averaging_study.py
.\venv\Scripts\python.exe python\analyze_averaging_study.py Reports\averaging_entry_20261001_ticks
```

The separate [standalone buy-limit screen](docs/baseline/limit-only/RESULTS.md) follows
the archived high-trigger logic and places only a limit at 80/90/95% below the
signal high. All offsets profit recently but lose in 2016–19. The research EA
and its parameters are generated by `python/prepare_limit_only_study.py`.

```powershell
.\venv\Scripts\python.exe python\analyze_limit_only_study.py
```

The [trend-conditioned RR study](docs/baseline/trend-rr/RESULTS.md) changes only the
target distance on the existing RTL baseline. It includes lagged daily regimes,
six mappings, neighboring MA lengths and historical annual selection, using
1-minute OHLC. Trend research scripts additionally use pandas.

```powershell
.\venv\Scripts\python.exe python\analyze_trend_rr_study.py
.\venv\Scripts\python.exe python\report_trend_rr_study.py
```

The [trade-result streak study](docs/baseline/q24-trade-streaks/RESULTS.md) (Q24) measures
same-session and consecutive-trade win/loss sequences, shuffled controls and
daily stopping counterfactuals. No predictive or stopping rule was adopted.

```powershell
.\venv\Scripts\python.exe python\analyze_trade_streaks.py
.\venv\Scripts\python.exe python\verify_trade_streaks.py
.\venv\Scripts\python.exe python\report_trade_streaks.py
```

The last command uses matplotlib for the saved chart.
