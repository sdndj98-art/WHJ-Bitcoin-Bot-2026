# WHJ Daily Research Reconciliation — 2026-12-26

## Scope and safety
Research-only verification. No paper ledgers, balances, configured risk limits, schedules, credentials, order routes, deployment workflows, or Telegram paths were changed or invoked. PR #122 remains unmerged.

## Repository and PR state
- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`
- Research branch: `research/global-evidence-strategy-lab-20261112`
- PR #122: open, draft; target `main`; not merged. Search metadata last updated 2026-12-25T18:20:27Z.
- Current branch comparison against main: diverged; 412 commits ahead, 1,460 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Main HEAD observed by compare: `9e7ae46e247faf7b577c29364bc5e6b703434d5a` (2026-12-25T21:22:41Z, office-cycle handoff).
- Recent main commits include shared paper-portfolio snapshot updates, read-only Hyperliquid monitoring refreshes, and office handoff records. These are operational/reporting changes, not new isolated BTC strategy evidence.
- Exact current PR head SHA was not exposed by the available PR search response. Do not infer it from an earlier report.

## CI evidence
- Exact previously recorded research-head audit: [Termux Repository Audit #51450132342](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/51450132342), commit `1a6e5e8d7e98073995263fa5adfa4dbb6920d4c3`.
- Re-read the job list and decoded job log in this review: Python 3.13.18; tracked Python compilation passed; 600 tests passed in 8.478 seconds; `git diff --check` passed.
- Push-event lookup for that SHA returned this audit; pull_request-event lookup returned no runs.
- This is not validation of an unidentified newer branch head. No new workflow was dispatched in this review.

## BTC 17-candidate evidence
- Latest inspectable historical batch artifact remains [multi-strategy run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439), artifact [#17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199).
- GitHub artifact metadata confirms it is not expired; ZIP digest: `sha256:05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`; artifact was created 2026-12-20 and its workflow head was main commit `be973c53eb46d3cd906ce1b40d4d5b0e1b837ed2`.
- The previously verified JSON-derived report has 36,000 Coinbase BTC-USD hourly candles, 10,800 chronological OOS candles, and 17 long/flat signal candidates. All 17 had negative OOS net returns at 1x, 2x and 3x fixed fee/slippage assumptions. RSI14 was least negative at -1.36% with 11 closed trades; it is not qualified. Its low sample, negative Sharpe and PF below 1 prohibit promotion.
- Important model scope: these are signal-state proxies, not 17 fully specified independent entry/exit state machines. The simplified evaluator uses completed-close signal, next-open fill and open-to-open return, with fixed fractional fee/slippage. It does not model spread, depth, impact, latency, partial fills or intrabar path. The displayed historical OOS window has already been inspected; it is not a pristine holdout.
- No new BTC performance run was evidenced in this review.

## Slow momentum
- Re-read [isolated workflow](../.github/workflows/slow-momentum-isolated-research.yml) and the complete historical report.
- Workflow has manual dispatch and path-filtered push triggers, no schedule. It uses 56/84/112-day variants, immutable daily dataset hash, per-trial manifests, bootstrap intervals, winner-concentration diagnostics, and CSCV/PBO scoped only to its three declared variants.
- Run #32's previously documented metrics are historical only. A fresh artifact lookup for run #32 returned an empty artifact list; no current downloadable archive was available to revalidate. No new performance or PBO number is claimed.
- The report itself distinguishes fixed chronological OOS slices from rolling retraining and says its PBO is not a global experiment census or untouched holdout.

## Gold
- Re-read [GC=F historical report](WHJ_GC_F_GOLD_RESULTS_2026-11-20.md) and [XAUUSD broker-feed contract](WHJ_XAUUSD_BROKER_FEED_CONTRACT_2026-11-13.md).
- Latest documented gold result is Yahoo GC=F futures-reference data, not broker XAUUSD spot: 2,514 daily candles, three chronological OOS folds, 23 trades for the ATR-filtered candidate. It underperformed matched 25% buy-and-hold in every fold and remains below the 30-trade screening gate.
- The XAUUSD parser/cost contract requires timestamped broker Bid/Ask OHLC, broker session/DST calendar, contract size, commission, slippage and signed swap. The repository still has no broker-exported historical dataset and verified broker specification, so no XAUUSD spot backtest or ranking is supportable.
- Gold run #19 artifact lookup returned an empty artifact list in this review; the source report remains the documented evidence, not a fresh artifact revalidation.

## Focused source review
- Reviewed `strategy_family_runner.py`, `strategy_family_evaluator.py`, multi-strategy workflow, slow-momentum workflow, audit opening findings and latest audit reconciliation.
- The multi-strategy workflow contains an expanding-window selector with three contiguous test folds, but its own comments acknowledge the final 15% is not pristine because earlier historical OOS reports exposed it. The PBO/CSCV diagnostic is limited to declared candidates and does not remove prior selection exposure.
- No source defect with a sufficiently isolated, locally testable fix was confirmed in this review; no runtime code was changed.

## Blockers and next steps
1. Resolve the 412-ahead/1,460-behind branch divergence and separately review the PR's persistent paper-ledger and Pages deployment workflow changes; do not merge or wholesale rebase.
2. Run a pinned, fresh isolated 17-candidate job and retain report, trade/equity series, manifest and immutable dataset artifact on the research head.
3. Replace proxy signals with frozen candidate entry/exit state machines and reserve an untouched final holdout before any further selection.
4. Obtain independent exchange data on identical UTC intervals and execution-cost assumptions.
5. Obtain broker-exported XAUUSD Bid/Ask history plus contract/session/commission/swap metadata before building a spot evaluator.

## Decision
No BTC candidate and no gold candidate is promoted. CI success is code validation, not profitability evidence. No paper/live execution, ledger mutation, credential access, schedule change, deployment, merge, or Telegram message occurred.
