# WHJ Daily Research — 2027-01-01

Timestamp: 2027-01-01 01:18 Asia/Baghdad  
Scope: read-only GitHub evidence reconciliation; research-only, no execution.

## Repository and PR state

- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`
- Research branch: `research/global-evidence-strategy-lab-20261112`
- Exact branch/PR #122 head at inspection: `257c32a42d3f2dc2b6f5574643e19d5b28297312`
- Main head: `b95547f3b3355c608129e8bb03b83fb9d6ebfb61`
- PR #122: open, draft, unmerged, mergeable=false; 423 commits, 93 changed files.
- Compare main...research: diverged, 423 ahead / 1,524 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- No merge, rebase, deployment, ledger mutation, schedule/risk change, secret access, or live execution.

## Exact-head CI

[Termux Repository Audit run 52854643055](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52854643055) ran on exact head `257c32a42d3f2dc2b6f5574643e19d5b28297312`, completed success.

Direct job-log verification:
- Python 3.13.18
- tracked Python compilation: success
- unit tests: **600 passed**, 6.355 seconds
- `git diff --check`: success
- no artifact uploaded.

## Fresh BTC 17-candidate artifact (Main, not PR head)

[Scheduled run 52887411061](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52887411061) completed success on Main commit `f04bf0aa1bd7e3225b02ceec8495d9326e00fce4`, generated 2026-12-31 02:36 UTC.

[Artifact 18297147981](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52887411061/artifacts/18297147981)  
Artifact ZIP SHA-256: `d635ade0ed0e8637d5859dc76cb200c5201c668c527fe8aa0ad1bcff905fa99f` (recomputed from downloaded bytes; matches GitHub digest).

Report metadata:
- Coinbase public BTC-USD hourly spot; 36,000 candles; 10,800 OOS bars; 70/30 chronological split.
- Dataset SHA-256: `8a7e4c6cac26ba5b7abd591182608c7702ea5dda18c8fcbc419b21bf7334c5ef`.
- 17 candidates; 25% maximum allocation; next-open execution; fixed fee/slippage stress 1x/2x/3x.
- CSCV/PBO: not computed (partition constraints).
- Safety flags: `live_orders=false`, `paper_ledgers_read_or_written=false`.
- Important provenance boundary: this scheduled result is from Main commit `f04bf0aa...`, not the current PR #122 head. Its ZIP contains report JSON, Markdown, and trial manifest, but no raw candle snapshot; the dataset hash is recorded, yet the underlying candle file is not bundled, limiting independent recomputation.

### 1x descriptive ranking

| Rank | Candidate | Net OOS | Max DD | Sharpe | Periodic PF | Closed trades |
|---:|---|---:|---:|---:|---:|---:|
| 1 | RSI14 mean reversion | -1.53% | 1.60% | -2.01 | 0.354 | 13 |
| 2 | Bollinger mean reversion | -8.39% | 8.39% | -4.55 | 0.275 | 72 |
| 3 | Volume-confirmed breakout | -10.20% | 11.39% | -3.08 | 0.611 | 217 |
| 4 | Z-Score20 mean reversion | -10.31% | 10.32% | -4.51 | 0.452 | 138 |
| 5 | Donchian 55/20 breakout | -10.38% | 11.27% | -3.95 | 0.476 | 162 |
| 6 | Volatility squeeze breakout | -12.27% | 12.57% | -5.81 | 0.398 | 194 |
| 7 | RSI2 mean reversion | -17.19% | 17.21% | -6.57 | 0.351 | 220 |
| 8 | Donchian 20/10 breakout | -17.74% | 18.93% | -4.79 | 0.533 | 328 |
| 9 | ATR channel breakout | -17.80% | 18.01% | -5.07 | 0.488 | 299 |
| 10 | ROC60 momentum | -18.72% | 20.47% | -2.78 | 0.859 | 219 |
| 11 | SMA200 regime | -18.91% | 20.21% | -2.55 | 0.881 | 185 |
| 12 | ROC120 momentum | -20.17% | 21.26% | -2.94 | 0.855 | 200 |
| 13 | ROC20 momentum | -20.42% | 21.26% | -3.29 | 0.823 | 320 |
| 14 | SMA20/50 trend | -27.12% | 28.55% | -4.34 | 0.776 | 363 |
| 15 | EMA12/26 trend | -27.39% | 28.15% | -3.82 | 0.826 | 370 |
| 16 | OBV trend confirmation | -34.94% | 35.66% | -5.33 | 0.763 | 544 |
| 17 | Stochastic reversal | -40.90% | 41.27% | -11.13 | 0.304 | 709 |

All 17 have negative absolute net return, negative periodic Sharpe, and periodic PF below 1 at 1x. All 17 remain negative under 2x and 3x costs.

### Cost sensitivity — net return %

| Candidate | 1x | 2x | 3x |
|---|---:|---:|---:|
| RSI14 | -1.53 | -2.49 | -3.44 |
| Bollinger | -8.39 | -13.21 | -17.78 |
| Volume-confirmed breakout | -10.20 | -23.72 | -35.21 |
| Z-Score20 | -10.31 | -19.13 | -27.09 |
| Donchian 55/20 | -10.38 | -20.67 | -29.78 |
| Volatility squeeze | -12.27 | -24.16 | -34.44 |
| RSI2 | -17.19 | -29.79 | -40.48 |
| Donchian 20/10 | -17.74 | -35.71 | -49.76 |
| ATR channel | -17.80 | -34.32 | -47.52 |
| ROC60 | -18.72 | -31.07 | -41.54 |
| SMA200 | -18.91 | -29.45 | -38.62 |
| ROC120 | -20.17 | -31.32 | -40.92 |
| ROC20 | -20.42 | -37.43 | -50.81 |
| SMA20/50 | -27.12 | -44.52 | -57.77 |
| EMA12/26 | -27.39 | -45.01 | -58.36 |
| OBV | -34.94 | -56.77 | -71.27 |
| Stochastic | -40.90 | -65.28 | -79.61 |

The matched 25%-allocation buy-and-hold benchmark returned -17.96%, -17.99%, and -18.02% at 1x/2x/3x. RSI14's apparent +16.43 percentage-point excess at 1x must not be interpreted as demonstrated alpha: its time-in-market exposure was only 0.07%, and it still lost 1.53% absolutely. This is a low-exposure/cash-heavy comparison, not an exposure-matched benchmark.

Top-five circular moving-block bootstrap (1,000 samples, 24-hour blocks) intervals were entirely negative:
- RSI14: [-3.14%, -0.15%]
- Bollinger: [-11.92%, -5.12%]
- Volume-confirmed breakout: [-15.56%, -4.32%]
- Z-Score20: [-14.30%, -5.98%]
- Donchian55/20: [-14.33%, -6.05%]

No candidate is promoted. This is one inspected 70/30 OOS segment, not an untouched final holdout; the signal universe is not yet a complete set of independently specified execution state machines.

## Gold — latest downloaded artifact, but GC=F futures

[Gold run 52890845285](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52890845285) completed on Main commit `f04bf0aa...`.

[Artifact 18299278042](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52890845285/artifacts/18299278042)  
ZIP SHA-256: `0ee772ac949722c70f77e1fe043b0e4dd483fbb6811da2c5d1f8e601ccbd4059`, recomputed and matching GitHub digest.

The artifact is named `whj-xauusd-gold-50`, but its JSON explicitly identifies the asset as **COMEX gold futures reference**, sourced from Yahoo Finance `GC=F`; it is not broker XAUUSD spot. This naming mismatch must be corrected in future artifact naming/reporting.

- 2,515 daily candles, 2016-12-30 through 2026-12-30.
- Dataset SHA-256: `f524414d0b369951ef777519a5890ae2ba2be4145454ed86e4e644379e0080c8`.
- EMA50/EMA200 + ATR90, three chronological folds, 20 closed trades total.
- At 1x, fold returns: +3.1845%, +3.3208%, -1.3863%; matched 25% buy-and-hold: +3.6505%, +15.3231%, +1.1690%.
- At 2x: +2.9618%, +3.0204%, -1.7413%.
- At 3x: +2.7398%, +2.7211%, -2.0948%.
- Strategy beats benchmark in none of the three folds for this latest ATR90 variant. No candidate is promoted.
- Costs are fixed proxies, not broker spread/commission/swap. No verified Exness Bid/Ask history is present.

## Slow momentum and audit

Re-read:
- `research/WHJ_ADVERSARIAL_STRATEGY_SIMULATOR_AUDIT_2026-11-12.md`
- `research/WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md`
- `.github/workflows/slow-momentum-isolated-research.yml`
- `.github/workflows/multi-strategy-isolated-research.yml`

Slow-momentum run #32 artifact is still unavailable from the current artifact lookup; its historical report remains documentation, not a fresh execution. Both isolated research workflows are `workflow_dispatch` plus path-filtered push; neither has a daily schedule.

## Current blockers and next steps

1. The newest 17-candidate and gold artifacts are Main-run evidence, not evidence from current PR #122 head.
2. BTC artifact records dataset SHA but does not include the raw candle snapshot, so independent recomputation is blocked without retrieving that exact snapshot from its public source/version.
3. The latest 17-candidate OOS is already inspected; preserve a genuinely untouched final holdout.
4. Add/verify rolling expanding-window selection and stitched OOS equity separately from the single 70/30 report.
5. Obtain broker-exported XAUUSD Bid/Ask history plus versioned contract size, sessions/DST, spread, commission, swap and rollover metadata. Keep GC=F as a separate futures proxy.
6. Issue #173 remains open; its latest issue update is 2026-12-31. It still requires a reproducible isolated task execution and forward-only paper evidence.
7. PR #179 remains a separate open draft and is not merged; its checks must not be attributed to PR #122.

No source, strategy, test, paper ledger, account balance, configured risk limit, schedule, credential, deployment or order path was changed in this run. This commit is documentation-only.
