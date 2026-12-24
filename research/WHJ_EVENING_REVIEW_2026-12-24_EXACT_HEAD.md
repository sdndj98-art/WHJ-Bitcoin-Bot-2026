# WHJ evening verification — 2026-12-24

## Scope and safety
Read-only GitHub review of PR #122, its exact head, recent repository activity, Actions validation, the isolated slow-momentum workflow, and the OHLC simulator/audit. No workflow was dispatched or rerun. No paper ledger, balance, risk limit, schedule, credential, deployment, or order path was accessed for mutation. No live or paper orders were placed.

## PR and branch state
- PR #122: open, draft, unmerged, and reported not mergeable; base `main`.
- Exact PR head: `1a6e5e8d7e98073995263fa5adfa4dbb6920d4c3`, commit message `docs(research): record Dec 24 exact-head evidence reconciliation`.
- Changed-file count: 85.
- Current comparison to `main`: diverged; 410 commits ahead and 1,446 behind. Merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Changed files still include `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`, alongside isolated research workflows. Keep this PR unmerged; do not wholesale rebase this divergent branch.

## Exact-head CI
- [Termux Repository Audit #51450132342](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/51450132342) is a successful push run on the exact PR head `1a6e5e8d...`.
- Job `Python syntax and unit tests`: success.
- Log confirms Python 3.13.18, tracked Python compilation passed, **600 tests passed in 8.478 seconds**, and `git diff --check` passed.
- No artifact was uploaded. The pull_request-event lookup for this SHA returned no runs. This is repository validation, not strategy-performance evidence.

## Recent repository activity
The latest repository commits inspected on Dec 24 include generated office handoff, shared-paper portfolio snapshot, and read-only Hyperliquid report refresh commits. Their diffs are operational/reporting updates, not fresh isolated BTC strategy evaluations. They were not modified. No claims about paper performance are made from these generated snapshots.

## Slow momentum
- Current workflow file: `.github/workflows/slow-momentum-isolated-research.yml` (blob SHA `8f6b0d42b2067bc057dbd8223a6f072f4f1d3092`).
- Triggers are `workflow_dispatch` and path-filtered push to the research branch. There is no schedule.
- Workflow source specifies public Coinbase BTC-USD hourly data aggregated into complete UTC daily candles, 56/84/112-day candidates, dataset SHA-256, candidate trial manifests, OOS return streams, moving-block bootstrap, winner-concentration diagnostics, and CSCV/PBO only over its three declared candidate streams. Its own scope warning says this is not the global experiment universe and not an untouched final holdout.
- The latest 100 repository artifacts inspected contain no slow-momentum report/manifest. Recent Actions run listings contain no slow-momentum run. No fresh 8/12/16-week return or PBO result is claimed.
- The available GitHub actions in this session expose fetch/read, logs, artifacts, and reruns, but no workflow-dispatch operation. Manual execution remains pending through a supported dispatch path.

## Simulator review
Source and tests re-read: `ohlc_execution_lab.py` and `tests/test_ohlc_execution_lab.py`.
- Implemented: completed-bar signal at next open; adverse opening-gap fill; stop-first ambiguous stop/target collision; conservative OHLC high-to-low liquidation envelope; separately labelled close-to-close drawdown; fixed fractional fees/slippage; 25% maximum research allocation; validation of OHLC, signals, and execution parameters.
- Remaining model gaps: timestamped bid/ask, depth, market impact, participation/queue effects, partial fills, latency, and tick-level intrabar path.
- The OHLC envelope is a conservative bar-range bound, not a reconstructed executable path. Fixed fractional slippage is not a liquidity model.
- No specific runtime defect was established from the source review, so no simulator source change was justified. Do not synthesize microstructure inputs from OHLC.

## Research evidence and blockers
- Latest historical 17-proxy Coinbase report documented in the existing research record is run #39, not a fresh Dec 24 evaluation. Its candidates were negative at 1x/2x/3x; RSI14 was least negative but not profitable, with only 11 OOS trades. It remains descriptive proxy evidence, not promotion evidence.
- Latest slow-momentum report documented in the repository is historical run #32 (2026-11-22), not a fresh result. Its three variants were negative at 1x/2x/3x, with low trade counts. Its PBO estimate applies only to those three variants and that historical OOS segment.
- Issue #173's independent offline quant worker remains the next engineering milestone: immutable dataset/code identity, frozen entry/exit definitions, causal completed-bar handling, prefix-invariance/no-lookahead tests, matched benchmarks, 1x/2x/3x costs, machine-readable OOS trades/equity, idempotent resume, stale-data fail-closed behavior, and no connection to existing paper ledgers.
- Liquidity-aware simulator work remains blocked until suitable timestamped quote/depth data are available.

## Next safe step
Implement the Issue #173 worker in a separate research-only module, with deterministic tests first. Then run the isolated slow-momentum workflow on a pinned commit through a supported manual-dispatch path and preserve the dataset snapshot, hash, manifest, report, and logs. Keep PR #122 open and unmerged until its large divergent history and operational ledger/deployment workflow changes are separated and reviewed.

No strategy is promoted. No paper state was changed. No live orders, Telegram messages, resets, deployments, or merges occurred.
