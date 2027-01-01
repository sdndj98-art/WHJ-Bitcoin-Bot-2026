# WHJ Daily Research — 2027-01-02

Timestamp: 2027-01-02 01:10 Asia/Baghdad  
Scope: GitHub evidence refresh and source-contract review; research-only, no execution.

## Repository and PR #122

- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`
- Research branch: `research/global-evidence-strategy-lab-20261112`
- Exact PR #122 head: `6761badd1525f7d33d07980e4f5f8a6cdf336485`
- PR #122: open, draft, unmerged, mergeable=false.
- PR metadata: 424 commits, 94 changed files; base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Fresh compare `main...research/global-evidence-strategy-lab-20261112`: diverged, 424 ahead / 1,535 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Recent main commits include read-only Hyperliquid report refreshes, shared paper portfolio snapshots, and office-cycle handoffs. These operational updates were not copied into the research branch.
- PR #179 remains a separate open draft and is not merged. Its prior checks must not be attributed to PR #122.

## Exact-head CI

[Termux Repository Audit run 53047496247](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/53047496247) was triggered by push for exact PR #122 head `6761badd1525f7d33d07980e4f5f8a6cdf336485` and completed successfully.

Direct job-log verification:
- Python 3.13.18.
- Tracked Python compilation: success.
- Unit tests: **600 passed**, 9.389 seconds.
- `git diff --check`: success.
- No artifact uploaded.

This is exact-head CI evidence. No local repository checkout or local backtest runtime was available in this session, so no local test or backtest is claimed.

## Research source review

Re-read on the research branch:
- `research/WHJ_ADVERSARIAL_STRATEGY_SIMULATOR_AUDIT_2026-11-12.md`
- `research/WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md`
- `.github/workflows/slow-momentum-isolated-research.yml`
- `slow_momentum_lab.py`
- `strategy_family_evaluator.py`
- `strategy_family_runner.py`
- `research/WHJ_XAUUSD_BROKER_FEED_CONTRACT_2026-11-13.md`

Source-level observations:
- Slow momentum workflow is manual `workflow_dispatch` plus path-filtered push; it has no daily schedule.
- Its manifest records the three variants declared by that workflow, not a global repository-wide experiment count.
- The latest slow-momentum historical report inspected is based on a fixed chronological OOS segment and three fixed OOS slices; these are not rolling retraining walk-forward windows. Its old artifact is not newly retrieved in this run, so its numbers remain report-documented historical evidence.
- The BTC family evaluator applies completed-close signals at the next open and measures the following open-to-open interval. It is an OHLCV approximation; it does not model spread, depth, market impact, latency, partial fills or tick-level intrabar path.
- The family runner caps allocation at 25% and returns descriptive ordering only; it explicitly does not promote a candidate.
- XAUUSD contract requires broker Bid/Ask bars, explicit session calendar, contract size, commission, slippage and signed swap/rollover assumptions. The contract rejects GC=F as an XAUUSD spot symbol.

## BTC — latest available historical evidence, not rerun on PR #122

The latest inspected 17-candidate artifact recorded in the prior evidence ledger is [Main run 52887411061](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52887411061), artifact [18297147981](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52887411061/artifacts/18297147981). It ran on Main commit `f04bf0aa1bd7e3225b02ceec8495d9326e00fce4`, not this PR head.

- Coinbase public BTC-USD hourly spot; 36,000 candles; 10,800 chronological OOS bars.
- Dataset SHA-256: `8a7e4c6cac26ba5b7abd591182608c7702ea5dda18c8fcbc419b21bf7334c5ef`.
- Artifact ZIP SHA-256 previously recomputed and matched GitHub: `d635ade0ed0e8637d5859dc76cb200c5201c668c527fe8aa0ad1bcff905fa99f`.
- The artifact includes report JSON/Markdown and trial manifest, but not the raw candle snapshot; dataset hash is recorded, yet independent recomputation is blocked without the exact raw snapshot.
- All 17 candidate absolute net returns were negative at 1x, 2x and 3x. Descriptive 1x order:
  1. RSI14: -1.53%, 13 closed trades, max DD 1.60%, Sharpe -2.01, periodic PF 0.354.
  2. Bollinger: -8.39%, 72 trades, max DD 8.39%, Sharpe -4.55, PF 0.275.
  3. Volume-confirmed breakout: -10.20%, 217 trades, max DD 11.39%, Sharpe -3.08, PF 0.611.
  4. Z-Score20: -10.31%, 138 trades, max DD 10.32%, Sharpe -4.51, PF 0.452.
  5. Donchian55/20: -10.38%, 162 trades, max DD 11.27%, Sharpe -3.95, PF 0.476.
- Remaining order: Volatility Squeeze -12.27%; RSI2 -17.19%; Donchian20/10 -17.74%; ATR Channel -17.80%; ROC60 -18.72%; SMA200 -18.91%; ROC120 -20.17%; ROC20 -20.42%; SMA20/50 -27.12%; EMA12/26 -27.39%; OBV -34.94%; Stochastic -40.90%.
- Matched 25%-allocation buy-and-hold: -17.96%, -17.99%, -18.02% at 1x/2x/3x. RSI14's low exposure (0.07% time in market) makes benchmark excess a cash-heavy comparison, not demonstrated alpha.
- Top-five block-bootstrap intervals were all below zero in the artifact report. CSCV/PBO was not computed due to partition constraints.
- This is one already-inspected chronological OOS segment, not an untouched final holdout. The 17 entries are signal proxies, not 17 independently specified complete execution state machines.

**BTC decision: no candidate qualified.** Do not call RSI14 profitable or promote any signal.

## Gold — separate futures proxy and spot contract

The latest inspected Gold artifact in the prior evidence ledger is [run 52890845285](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52890845285), artifact [18299278042](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52890845285/artifacts/18299278042), on Main commit `f04bf0aa...`.

- The artifact name contains “xauusd”, but the JSON asset is COMEX `GC=F` from Yahoo Finance. It is futures-reference research, not broker XAUUSD spot.
- 2,515 daily bars, 2016-12-30 through 2026-12-30; dataset SHA-256 `f524414d0b369951ef777519a5890ae2ba2be4145454ed86e4e644379e0080c8`.
- EMA50/EMA200 + ATR90: 20 closed trades across three chronological folds.
- 1x fold returns: +3.1845%, +3.3208%, -1.3863%; matched 25%-allocation buy-and-hold: +3.6505%, +15.3231%, +1.1690%.
- It beat the benchmark in none of the three folds for this latest ATR90 variant. At 2x/3x the third fold remained negative.
- Fixed costs are proxies, not broker spread/commission/swap. No broker-exported historical XAUUSD Bid/Ask dataset or verified contract/session/commission/swap metadata is available in the inspected evidence.

**Gold decision: no candidate qualified.** Keep GC=F and XAUUSD spot as distinct instruments.

## Slow momentum

The report's latest detailed historical section is run #21, with 1,499 daily observations (2022-10-07 to 2026-11-13), Coinbase hourly data aggregated to complete UTC daily bars, 30% chronological OOS, and three fixed chronological slices. It is not rolling retraining. The current workflow has no daily schedule. No new slow-momentum artifact or run was produced in this session; no new performance/PBO claim is made.

## Blockers and next steps

1. A reproducible latest BTC rerun on PR #122 requires a supported manual-dispatch route or controlled checkout/runner; neither was available here.
2. Preserve a genuinely untouched final holdout; current inspected OOS windows have already been read.
3. Bundle or independently retrieve the exact raw BTC snapshot matching the dataset hash so third parties can recompute results.
4. Complete explicit entry/exit state machines for all 17 signals, then run matched Coinbase/Bitstamp tests on identical UTC intervals and realistic venue costs.
5. Obtain timestamped broker XAUUSD Bid/Ask history and versioned session/DST, contract-size, commission, slippage and swap metadata.
6. Keep the PR's paper-ledger, schedule and dashboard deployment changes separately reviewed; the research branch remains 1,535 commits behind Main.

No source, strategy, test, paper ledger, account balance, configured risk limit, schedule, credential, deployment or order path was changed. No live orders, Telegram messages, resets, merges or promotions occurred.
