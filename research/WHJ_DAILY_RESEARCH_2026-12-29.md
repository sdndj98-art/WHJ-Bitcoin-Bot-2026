# WHJ Daily Research — 2026-12-29

## Exact repository state (UTC 2026-12-29 01:18 Baghdad)

- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`
- Research branch: `research/global-evidence-strategy-lab-20261112`
- PR #122: open, draft, unmerged, not mergeable; base `main`.
- Exact PR/branch head: `534be0d19f958d91c9a81471ed70e7f1f3abaf53` (commit message: `docs(research): add Dec 28 evidence reconciliation`, 2026-12-27 22:50:25Z).
- Main head: `4c9274342cafe15999f0f81280327cdd9d459af2` (2026-12-28 21:09:29Z; shared paper snapshot update).
- Compare main...research: diverged; 417 commits ahead, 1,496 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- PR metadata: 417 commits, 90 changed files. Do not merge or wholesale rebase. The diff still includes paper workflow/runner/portfolio and Pages deployment paths; those require separate isolation and review.

## CI on the exact head

- [Termux Repository Audit #52183799601](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52183799601) ran on exact head `534be0d...`, event `push`, completed `success`.
- Job `Python syntax and unit tests`: success.
- Python 3.13.18; tracked Python compilation succeeded; 600 unit tests passed in 6.868 seconds; `git diff --check` succeeded.
- No artifact was uploaded. This is software validation, not strategy-performance evidence.
- No PR-event run was returned for this SHA.

## BTC — 17-candidate historical artifact

- [Run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439), artifact [whj-multi-strategy-research-39 / #17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199).
- Artifact currently reports `expired=false`, 7,713,203 bytes, expires 2027-01-19T00:54:33Z; GitHub digest `sha256:05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`.
- Historical source: Coinbase BTC-USD hourly, 36,000 bars, chronological OOS 10,800 bars; the report's canonical data hash is `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`.
- Descriptive OOS net-return order (1x): RSI14 -1.36% (11 closed trades); Bollinger -7.95% (70); Z-Score20 -9.95% (133); Donchian55/20 -12.10% (176); Volume Breakout -12.32% (227); Volatility Squeeze -12.55% (197); RSI2 -16.30% (216); SMA200 -16.70% (181); ROC60 -17.14% (215); ROC120 -18.18% (198); ATR Channel -19.18% (307); Donchian20/10 -19.85% (339); ROC20 -19.86% (319); SMA20/50 -25.83% (364); EMA12/26 -25.86% (369); OBV -33.92% (547); Stochastic -40.41% (695).
- All 17 have negative absolute OOS returns at 1x/2x/3x in this artifact. RSI14 is only the least-negative descriptive result; its 11 trades are far below the 30-trade screening minimum.
- Scope warning: these are long/flat signal proxies, not 17 canonical fully specified entry/exit state machines. This historical OOS segment has been inspected and is not a pristine final holdout. The report's periodic PF must not be confused with closed-trade PF. No candidate promoted.

## Separate independent BTC evidence

PR #122 description records an independent Bitstamp EMA50/EMA200 + ADX replication on 72,000 hourly BTCUSD candles (2018-08-25 to 2026-11-11): fixed ADX >=15, +9.56% OOS, PF 1.77, max DD 6.51%, 58 closed trades; at 2x costs +7.19%, PF 1.52, DD 7.16%. It was positive in all three chronological subperiods but beat matched buy-and-hold in only two of three and beat the baseline EMA strategy in only two of three. Multiple fixed thresholds were evaluated; no forward-paper test exists. This is separate evidence, not a result for the 17-candidate Coinbase signal batch, and not a promotion.

## Slow momentum

- Current source report: [WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/blob/research/global-evidence-strategy-lab-20261112/research/WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md).
- Latest documented historical workflow run is #32, [run #45076926886](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886), evaluator commit `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`; 1,499 daily bars derived from 36,000 hourly Coinbase bars, 2022-10-15 to 2026-11-21; 13 hourly observations imputed; 450 daily OOS bars; daily data SHA-256 `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6`.
- 56/84/112-day results: 1x -2.0545% / -7.2307% / -11.0823%; 2x -3.1452% / -7.7005% / -11.9214%; 3x -4.2220% / -8.1672% / -12.7512%; closed trades 15 / 7 / 13; max close-to-close DD 7.3557% / 10.2742% / 14.2412%; closed-trade PF 0.7126 / 0.0948 / 0.0423. Matched 25%-allocation buy-and-hold: -11.1813% / -11.2227% / -11.2641%.
- PBO 0.40 across only three declared variants; bootstrap intervals span zero; top-five winners account for all gross winning P&L of the 56-day candidate. These are fixed chronological OOS slices, not rolling retraining; not forward paper results; no candidate promoted.
- The current GitHub artifact lookup for run #32 returned an empty list. Therefore the numbers above are report-documented historical evidence, not newly re-downloaded/reverified from a currently available artifact. Current workflow has manual dispatch and path-filtered push triggers, no schedule.

## Gold

- [Gold Run #21](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450), artifact [whj-gc-f-gold-21 / #17334083065](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450/artifacts/17334083065).
- Artifact currently reports `expired=false`, 61,487 bytes, expires 2027-01-18T22:45:07Z; digest `sha256:07e7f74bbe00165d598b398614ca3c91a6b75ac329a8ba8c57882861d30fa3de`.
- This is Yahoo GC=F futures-reference data, not broker XAUUSD spot. Historical report records 20 closed trades across the three sections for EMA50/EMA200 + ATR90 and underperformance versus matched buy-and-hold. No broker XAUUSD spot performance claim.
- `xauusd_broker_data.py` provides a separate broker CSV Bid/Ask/session/cost contract and tests; no Exness historical Bid/Ask export plus verified contract, session, commission and swap metadata is evidenced. Spot-gold evaluation remains blocked on that dataset.

## Source and simulator audit

- Reviewed [adversarial simulator audit](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/blob/research/global-evidence-strategy-lab-20261112/research/WHJ_ADVERSARIAL_STRATEGY_SIMULATOR_AUDIT_2026-11-12.md), current slow-momentum workflow, multi-strategy workflow, 17-candidate runner/evaluator and XAUUSD broker-data parser.
- The multi-strategy workflow has manual dispatch and path-filtered push triggers. Its evaluator uses completed-close signals and next-open fills, identical rows/cost assumptions and matched buy-and-hold; it emits separate expanding-window walk-forward diagnostics and trial manifests. It explicitly warns that its final 15% is not pristine because earlier 70/30 reports already exposed it.
- The OHLC simulator uses next-open execution, adverse gap fills and stop-first ambiguity, but still lacks real spread/depth/impact/latency/partial-fill/tick-path evidence.
- [Issue #173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) remains open (updated 2026-12-28). It requires a real isolated deterministic research execution, immutable data/code hashes, causal boundaries, OOS trades/equity, costs, and fail-closed tests. Forward qualification requires at least 100 closed forward trades, positive net P&L, PF >1.2, DD <10%, and no unresolved guard failures.

## Changes and blockers this run

- No source, test, workflow, ledger, balance, risk limit, schedule, credential, deployment or order-path changes.
- No new research run or backtest: available GitHub connection exposes read operations and repository file/commit writes, but no workflow-dispatch action. No local repository runtime was available in this session to execute the scripts.
- No new Commit created; this report is an evidence reconciliation only if committed separately by a later authorized action. No live orders, Telegram messages, resets, merges or promotions.
- Next: obtain a supported manual-dispatch path or controlled pinned checkout; execute the 17-candidate offline worker with complete frozen entry/exit state machines, compare Coinbase/Bitstamp on identical UTC intervals, and reserve a truly untouched final holdout. Keep liquidity-aware claims blocked until timestamped quote/depth data exist; obtain broker-exported XAUUSD Bid/Ask plus broker metadata before spot-gold evaluation.
