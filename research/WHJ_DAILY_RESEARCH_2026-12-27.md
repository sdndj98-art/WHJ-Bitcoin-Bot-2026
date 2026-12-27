# WHJ Daily Research Reconciliation — 2026-12-27

## Scope and safety
Read-only research verification plus this documentation-only report. No paper ledgers, balances, risk limits, schedules, credentials, order routes, deployment workflows, or Telegram paths were changed or invoked. PR #122 remains unmerged.

## Repository and PR state
- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`.
- Research branch: `research/global-evidence-strategy-lab-20261112`.
- Exact PR #122 head verified from the PR REST payload: `187b655604aee2823e43694b5361dc202b073441`; base `main`, base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- PR #122 is open, draft, unmerged, and not mergeable; 413 commits and 88 changed files.
- Fresh compare against main: diverged, 413 ahead / 1,473 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Current main HEAD: `bd243780c53262306a65dd6725ef4aa830885a90`.
- Recent main commits on 2026-12-26 are generated shared-paper-portfolio snapshots, read-only Hyperliquid monitoring refreshes, and office-cycle handoffs; these are not isolated historical strategy results.
- The latest Actions listing also showed main-branch scheduled shared $100 seven-strategy paper portfolio run #52017778621 queued. It was not dispatched, inspected for account state, or modified in this research review.

## Exact-head CI
- Exact-head push audit: [Termux Repository Audit #2368](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/51859538562), on `187b655604aee2823e43694b5361dc202b073441`.
- Job completed successfully. The decoded job log confirms Python 3.13.18, tracked Python compilation passed, **600 tests passed in 8.433 seconds**, and `git diff --check` passed.
- No artifact was uploaded by this audit. No pull_request-event run was returned for this exact head.
- This validates code/tests only, not strategy performance.

## BTC 17-candidate evidence
- Latest inspectable batch performance artifact remains [multi-strategy run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439), artifact [#17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199), produced on main commit `be973c53eb46d3cd906ce1b40d4d5b0e1b837ed2`, not this research head.
- Verified snapshot: 36,000 Coinbase BTC-USD hourly bars, 10,800 chronological OOS bars, dataset SHA-256 `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`; 17 long/flat signal candidates.
- All 17 net OOS returns were negative at 1x, 2x and 3x fixed fee/slippage. Historical descriptive order at 1x: RSI14 -1.36% (11 closed trades); Bollinger -7.95% (70); Z-Score20 -9.95% (133); Donchian55/20 -12.10% (176); Volume Breakout -12.32% (227); Volatility Squeeze -12.55% (197); RSI2 -16.30% (216); SMA200 -16.70% (181); ROC60 -17.14% (215); ROC120 -18.18% (198); ATR Channel -19.18% (307); Donchian20/10 -19.85% (339); ROC20 -19.86% (319); SMA20/50 -25.83% (364); EMA12/26 -25.86% (369); OBV -33.92% (547); Stochastic -40.41% (695).
- This is an old, inspected chronological OOS sample, not an untouched final holdout. These are long/flat signal proxies rather than 17 fully specified independent entry/exit state machines. The simplified open-to-open model uses fixed percentage fee/slippage and does not model bid/ask spread, depth, market impact, latency, partial fills or tick path. No candidate qualifies.

## Slow momentum
- Re-read the complete [isolated workflow](../.github/workflows/slow-momentum-isolated-research.yml) and [historical report](WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md).
- Workflow has manual dispatch and path-filtered push triggers; no schedule. It records a Coinbase daily snapshot hash and three declared 56/84/112-day variants, bootstrap uncertainty, winner concentration and a narrow CSCV/PBO diagnostic.
- Latest fully documented report section is run #32, code `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`, dataset SHA-256 `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6`, 1,499 daily bars (2022-10-15 to 2026-11-21), 450 OOS bars, 13 explicitly imputed hourly observations.
- Run #32 results: 56d -2.0545% (2x -3.1452%, 3x -4.2220%, 15 trades, close DD 7.3557%, closed-trade PF 0.7126); 84d -7.2307% (2x -7.7005%, 3x -8.1672%, 7 trades); 112d -11.0823% (2x -11.9214%, 3x -12.7512%, 13 trades). Matched 25%-allocation buy-and-hold was -11.1813% at 1x. CSCV/PBO 0.40 across only three variants, six partitions and ten splits; not a global trial census or future-profit probability.
- The current artifact lookup for run #32 and the earlier run #21 returned empty artifact lists. Therefore these are report-documented historical values, not freshly archive-recomputed results. No fresh slow-momentum run/artifact exists in the exact-head run lookup.

## Gold
- Re-read [GC=F historical report](WHJ_GC_F_GOLD_RESULTS_2026-11-20.md) and [XAUUSD broker contract](WHJ_XAUUSD_BROKER_FEED_CONTRACT_2026-11-13.md).
- GC=F is a Yahoo continuous COMEX futures reference, not broker XAUUSD spot. The documented sample is 2,514 daily bars from 2016-11-21 to 2026-11-18, with three chronological folds.
- EMA50/EMA200 + ATR90 completed 23 trades across folds. Returns were +1.1960%, +3.3208%, +0.0987% at 1x; matched 25%-allocation buy-and-hold was +1.8479%, +16.3894%, +3.1376%. It underperformed the benchmark in every fold and is below the 30-trade screening gate. At 3x its third fold was -0.6239%.
- XAUUSD parser/cost contract requires timestamped broker Bid/Ask OHLC, broker session/DST calendar, contract size, commission, slippage and signed long/short swap. No broker-exported historical XAUUSD dataset and verified broker specifications are evidenced; no spot ranking or backtest is claimed.

## Focused source review and blockers
- Reviewed `strategy_family_runner.py`, `strategy_family_evaluator.py`, the multi-strategy workflow, slow-momentum workflow, adversarial audit, gold report and broker-feed contract.
- Multi-strategy workflow includes expanding-window selection, but its final 15% is explicitly not a pristine holdout because earlier reports exposed that period. PBO is bounded to the declared candidate universe and does not undo prior selection exposure.
- The PR diff still includes operational `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml` alongside research files. Keep the PR unmerged; review/isolate those paths before integration.
- No isolated source defect with an available local runtime/test path was confirmed. No strategy code or tests were changed. The only change in this run is this report.
- GitHub connector can read files, PRs, runs and artifacts but exposes no workflow-dispatch action here; the research-head workflow lookup showed only the exact-head Termux audit. No historical BTC or gold research workflow was manually started.

## Next safe steps
1. Freeze complete entry/exit state machines for the 17 candidates and create a genuinely untouched final holdout before any further selection.
2. Run pinned isolated research on the branch with machine-readable trades/equity, data and code hashes, matched benchmarks, 1x/2x/3x costs, regime splits and rolling train/select/test folds.
3. Replicate on independent Bitstamp data over identical UTC intervals and realistic venue costs.
4. Obtain broker-exported XAUUSD Bid/Ask history and verified contract/session/commission/swap data before implementing a spot evaluator.
5. Reconcile the 413-ahead/1,473-behind divergence and separately review the operational ledger/deployment workflow changes; do not wholesale merge/rebase.

## Decision
No BTC or gold candidate is promoted. Exact-head CI is green, but no fresh performance run on the current research head is evidenced. No paper/live execution, ledger mutation, credential access, risk/schedule change, deployment, merge, reset, or Telegram message occurred.


## Evening verification addendum — 2026-12-27

This addendum supersedes the repository/head and CI statements above where they refer to the earlier 2026-12-26 snapshot.

- PR #122 metadata was re-fetched from GitHub: open, draft, unmerged, `mergeable=false`, base `main`, base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; current PR head is `f7eec9ca918bf7693604fbdab7b6496b50af2361`; 414 commits and 89 changed files. Reviews and inline review threads are empty.
- Current head commit `f7eec9c` changes only `research/WHJ_DAILY_RESEARCH_2026-12-27.md`; its commit was fetched and its changed-file list verified.
- Exact-head push audit [run #52017926912](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52017926912) completed successfully on `f7eec9c`. The job log confirms Python 3.13.18, tracked Python compilation passed, **600 tests passed in 9.154 seconds**, and `git diff --check` passed. The run uploaded no artifacts. No pull_request-event run was returned for this exact head. This is code/test validation, not strategy-performance evidence.
- The current PR still includes the operational paths `.github/workflows/btc-10usd-paper.yml`, `.github/workflows/deploy-dashboard-pages.yml`, `btc_paper_runner.py`, and `dual_portfolio.json`. Keep the PR unmerged; these need separate review and integration isolation.
- Re-read the current slow-momentum workflow, evaluator and tests. The workflow remains manual-dispatch plus path-filtered push only; no schedule. It uses 56/84/112-day lookbacks, a dataset hash, per-candidate manifest, block bootstrap, concentration diagnostics, and CSCV/PBO limited to those three aligned OOS streams. Three OOS subperiods are not rolling walk-forward retraining and the narrow PBO is not a global multiple-testing correction.
- No slow-momentum workflow run or report artifact was returned for the current PR head. The only workflow run associated with this exact head in the push-event lookup was the Termux audit above. The connector exposes no workflow-dispatch action, so a fresh isolated momentum run could not be started. Historical run #32 figures remain report-documented, not freshly archive-recomputed.
- Simulator source and regression tests were re-read. The OHLC lab retains next-open execution, adverse opening-gap treatment, stop-first same-bar collision, and a conservative OHLC high-to-low liquidation envelope. Fixed fees/slippage remain assumptions; actual bid/ask, depth, market impact, queue/participation, partial fills, latency and tick-level path reconstruction remain absent. No specific simulator runtime defect was established; no runtime change is justified without suitable timestamped quote/depth data.
- Issue [#173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) remains open (37 comments; updated 2026-12-27). Its latest acceptance criteria require at least one actual isolated research task execution with source/data fingerprints, frozen parameters, completed-bar boundaries, normal/2x costs, OOS trades and equity, no-lookahead/idempotent-resume/stale-data tests, and proof that existing shared ledgers are not mutated. The office inventory/planning worker's 0-executed-task state is not quantitative research execution.
- No new historical performance result was produced in this run. The previously documented BTC 17-proxy and slow-momentum results remain historical; no candidate is promoted.

### Next safe actions
1. Implement one deterministic offline experiment under Issue #173 with immutable Coinbase data, a frozen entry/exit state machine, timestamp validation, matched benchmark, 1x/2x/3x costs, and machine-readable OOS trades/equity.
2. Add prefix-invariance and stale/duplicate-candle/idempotent-resume tests before running the evaluator.
3. Keep quote-aware simulator enhancements blocked until actual timestamped bid/ask/depth observations and venue cost metadata are available.
4. Keep PR #122 draft and unmerged until the operational ledger/deployment changes and the 414-commit/1,473-behind divergence are separately reconciled.

No live or paper orders were placed. No paper ledger, balance, configured risk limit, schedule, credential, deployment or existing project data was changed; no Telegram message was sent.
