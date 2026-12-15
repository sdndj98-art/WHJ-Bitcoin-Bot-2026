# WHJ evening research review — 2026-12-15

## Scope and exact repository state

This review separates the research PR from newer scheduled research on `main`.

- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`.
- Research branch: `research/global-evidence-strategy-lab-20261112`.
- PR #122 head at review: `ebdd44bc3eea0944f2c0debd0fd5dd9bad8294cf`.
- PR #122 remains open, draft, unmerged; GitHub reports `mergeable=false`, 82 changed files.
- Main HEAD at comparison: `f9f5988908c8d55b909b470c9f674170a2411118`.
- Compare result: diverged, 395 commits ahead / 1,336 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.

## Exact-head CI

Termux Repository Audit run [#49411837806](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49411837806) was triggered by push on the research branch and tested the exact PR head `ebdd44bc3eea0944f2c0debd0fd5dd9bad8294cf`.

The actual job log records:

- Python 3.13.18.
- Tracked Python compilation: successful.
- Unit tests: **599 passed** in 9.208 seconds.
- `git diff --check`: successful.
- Overall job: success.
- No workflow artifacts were uploaded.

This validates the exact head above; it does not validate subsequent commits.

## Newer BTC multi-strategy artifact on Main — not PR #122 evidence

Main's scheduled BTC multi-strategy run [#49583289038](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49583289038) completed successfully. Its artifact [#16900442609](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49583289038/artifacts/16900442609) was downloaded and its ZIP contents inspected.

- Artifact: `whj-multi-strategy-research-34`; 7,700,925 bytes; GitHub digest `sha256:b221948dade8ab94d47827d48d17bbad08ce0cec09dba5589245d55de64737e5`.
- Source branch/code commit: `main` / `f9f5988908c8d55b909b470c9f674170a2411118`, not the research PR head.
- Coinbase BTC-USD: 36,000 hourly candles; 10,800 OOS candles; dataset SHA-256 `c724ace17e8cd405dd9535db5f7a250a7676623f75cc03d14580e2186dda71fe`.
- Protocol: 70/30 chronological split, prior-completed-close signals, next-open fills, matched buy-and-hold, fixed 0.10% fee and 0.05% slippage per side, and 1x/2x/3x cost stress. It is not rolling retraining.
- All 17 candidates have negative absolute OOS returns at 1x, 2x and 3x. The least-negative, RSI14 mean reversion, returned -1.36% at 1x, -2.17% at 2x and -2.98% at 3x; it had 11 closed trades and periodic-return PF 0.3497. Its conditional block-bootstrap 95% interval was [-3.20%, -0.03%].
- Matched 25%-allocation buy-and-hold returned -19.02% at 1x. The large relative excess for RSI14 is relative outperformance against a sharply declining benchmark, not positive absolute profitability.
- The next four descriptive candidates also had negative 1x returns: Bollinger -7.95%, Z-Score20 -9.95%, volume-confirmed breakout -11.99%, and Donchian55/20 -12.06%.
- CSCV/PBO was not computed because of partition constraints. The manifest marks selection status `UNASSESSED`; the report says no candidate was promoted.
- Semantics limitation: this artifact evaluates Boolean long/flat signal-state proxies; it does not implement full textbook entry/exit state machines for every named family. Fixed percentage costs do not model quoted spread, depth, market impact, latency or partial fills.

These results belong to Main's scheduled run and must not be attributed to PR #122.

## Slow-momentum status

The isolated workflow source at `.github/workflows/slow-momentum-isolated-research.yml` defines only manual dispatch and path-filtered push triggers; it has no schedule. The latest fully inspected slow-momentum archive remains run #32 / artifact #14776180050 from 2026-11-22, previously documented in the adversarial audit. No current-head slow-momentum rerun was found in the inspected Actions run list. No new 56/84/112-day performance claim is made.

## Simulator review

The research-branch `ohlc_execution_lab.py` remains isolated from exchanges, paper ledgers and order pathways. Its documented/source behavior includes next-bar-open signals, adverse opening-gap fills, stop-first same-bar ambiguity, close-to-close and OHLC-envelope drawdown, and a pessimistic bar-low stop sensitivity.

The remaining evidence gap is execution realism: observed bid/ask spread, order-book depth, volume participation/market impact, partial fills, latency and tick-level path reconstruction. The bar-low option is a stress bound, not a forecast of an executable fill. No confirmed runtime defect justified changing the simulator in this review.

## Decision and next safe step

- The Main 17-candidate run remains **0/17 qualified**; no strategy is promoted.
- Keep PR #122 unmerged. Its 82-file diff includes `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`, which add scheduled paper-ledger and deployment behavior outside a narrow isolated-research change. The branch is also 1,336 commits behind Main.
- Next research task: define a separate, deterministic quote/depth execution-cost model with tests for spread-side fills, participation caps, partial fills and latency stress. Keep it disconnected from all account and order pathways. Then evaluate the frozen candidate definitions on a new untouched chronological holdout and an independently sourced matched dataset.

This review and this document are research documentation only. No live orders, exchange secrets, Telegram messages, paper balances/ledgers, configured risk limits or schedules were accessed or changed; no reset, seed, dispatch, deployment, merge or strategy promotion occurred.
