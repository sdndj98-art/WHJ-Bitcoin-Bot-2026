# WHJ evening verification — 2026-12-25

## Scope and safety
Read-only review of the latest repository activity, PR #122, research-branch source, available Actions runs/artifacts, slow-momentum evidence, simulator source/tests, and Issue #173. One research-only documentation reconciliation is added below. No workflow was dispatched or rerun. No paper ledger, balance, risk limit, schedule, credential, deployment, or order path was changed. No live or paper orders were placed.

## PR and branch state
- PR #122 remains open, draft, unmerged, and reported not mergeable; base is `main`.
- Exact PR head at review start: `df11115e42eaf4c89f3bdff2ca229b48a3e553b8`; branch: `research/global-evidence-strategy-lab-20261112`.
- Base SHA returned by PR metadata: `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- PR changed-file count: 86. The changed-file list still includes `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`, alongside isolated research files. Keep PR unmerged; do not wholesale integrate this divergent research/operational change set.
- Reviews: none returned. Inline review threads: none returned.

## Exact-head CI
- Push-triggered Termux Repository Audit run #2366: [run 51642400887](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/51642400887).
- The run was returned by the exact-head workflow-run lookup for `df11115e42eaf4c89f3bdff2ca229b48a3e553b8`; PR-event lookup returned no run.
- Job `Python syntax and unit tests` completed successfully.
- Decoded job log confirms Python 3.13.18, tracked Python compilation passed, **600 tests passed in 7.786 seconds**, and `git diff --check` passed.
- Artifact listing for this CI run is empty. This is code validation only, not trading-performance evidence.

## Slow momentum: current source versus retrievable evidence
- Current workflow: `.github/workflows/slow-momentum-isolated-research.yml`. Its source specifies manual dispatch and path-filtered pushes to the research branch; no schedule is present.
- Source protocol: public Coinbase BTC-USD hourly data aggregated into complete UTC daily bars; fixed 56/84/112-day candidates; 70/30 chronological split; next-close fills; fixed fees/slippage; 2x/3x stress; matched 25%-allocation buy-and-hold; three fixed OOS subperiods; dataset hash and per-candidate manifests; moving-block bootstrap, winner concentration, and CSCV/PBO limited to the three declared variants. The three slices are not rolling walk-forward retraining, and PBO is not a future-profit probability or an untouched holdout.
- The latest refresh recorded in `research/WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md` is run #26, code commit `d17474580190ab587ae5f675940a8eaeac625b9d`, generated 2026-11-20. Its report records 1,499 daily observations (2022-10-13 through 2026-11-19), 13 hourly observations imputed and disclosed, and daily dataset SHA-256 `d078cc223c281d1bb91a8a9f6139f46a33271ac835864e3b07605ae3bda600ee`.
- Run #26 normal-cost OOS returns: 56d -2.6896%, 84d -7.8404%, 112d -11.6508%; all negative. At 2x: -3.7718%, -8.3058%, -12.4832%; at 3x: -4.8403%, -8.7681%, -13.3064%. The 56d candidate had 15 closed trades, closed-trade PF 0.6474, 95% block-bootstrap interval [-15.5019%, +13.7127%], and top-1 winner share 89.3424%. PBO was 0.50 across only the three declared variants. Decision: NO CANDIDATE PROMOTED.
- The run #26 job is still listed as successful, but the current artifact-list endpoint returned an empty artifact array. The earlier run #17 artifact lookup also returned no artifacts. Therefore the historical figures above are transcribed from the repository's committed evidence record; the underlying archive cannot be re-downloaded in this review. No fresh December 25 momentum result or newly verified PBO is claimed.
- The available GitHub actions in this session did not expose a workflow-dispatch operation. A fresh manual evaluation remains pending.

## Simulator source and test review
Re-read `ohlc_execution_lab.py` and `tests/test_ohlc_execution_lab.py`.
- Implemented/tested: completed-bar signal at next open; adverse opening-gap fill; stop-first ambiguous stop/target collision; separate close-to-close drawdown and conservative OHLC high-to-low liquidation envelope; optional candle-low worst-case stop-fill sensitivity; fixed fee/slippage; 25% research allocation cap; finite/positive OHLC and parameter validation.
- The test file contains deterministic coverage for next-open timing, gap fills and costs, same-bar collision, wick-sensitive drawdown, realized stop drawdown, worst-case candle-low sensitivity, allocation cap, and invalid numeric inputs.
- Remaining execution-model gaps: timestamped bid/ask, order-book depth, market impact, participation/queue effects, partial fills, latency, and tick-level intrabar path. OHLC envelopes are not reconstructed executable paths; fixed fractional slippage is not a liquidity model.
- No specific simulator runtime defect was established by this source/test review. No simulator code change was justified; do not synthesize missing microstructure inputs from OHLC.

## Recent repository activity and operational caution
- Recent default-branch commits dated Dec 25 include generated shared-paper portfolio snapshots, office handoff state, and a read-only Hyperliquid monitoring report. These are operational/reporting changes, not isolated BTC research results; they were not modified.
- One generated snapshot diff contains negative quote-age values (including -26.8 and -25.8 seconds) for public quote timestamps. This is a timestamp/freshness consistency warning to investigate in the owning read-only market-data/reporting code; it is not a reason to alter any ledger or paper configuration. No balances or ledger state are evaluated or changed in this review.

## Issue #173
- [Issue #173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) remains open; GitHub reports 35 comments and updated_at 2026-12-25T16:47:50Z.
- Its acceptance criteria require a real offline research task on immutable timestamp-validated data, frozen entry/exit rules, source commit and dataset fingerprint, no-lookahead/prefix-invariance, duplicate-candle/idempotent resume, fees/slippage, stale-data fail-closed behavior, matched OOS metrics and isolated-ledger preservation.
- The issue explicitly requires at least 100 closed forward-paper trades plus positive cumulative net P&L, PF >1.2 and drawdown <10% before a candidate can qualify for observation. This is not authorization to mutate existing shared ledgers.

## Next safe step
Implement the independent offline quant worker from Issue #173 as a standalone research module with deterministic tests first. Separately investigate the negative quote-age calculation in the read-only market-data/reporting path, without touching portfolio state. Obtain a fresh slow-momentum run/artifact through a supported dispatch path and preserve the report, dataset snapshot, hash, manifest, and logs. Keep PR #122 open and unmerged until the operational workflows and large divergent history are separated and reviewed.

No strategy is promoted. No paper state was changed. No live orders, Telegram messages, resets, deployments, or merges occurred.
