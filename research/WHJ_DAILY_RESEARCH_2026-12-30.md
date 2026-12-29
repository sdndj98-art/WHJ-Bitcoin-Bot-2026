# WHJ Daily Research — 2026-12-30

## وقت المراجعة
2026-12-30 01:36 صباحاً — بغداد (Asia/Baghdad).

## حالة المستودع وPR

- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`
- Research branch: `research/global-evidence-strategy-lab-20261112`
- PR [#122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122): Open, Draft, unmerged, not mergeable.
- Exact head before this report: `e295f839bee99787761d79c0d2291a12d3395c7b`.
- Base SHA: `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Compare: diverged, 419 commits ahead / 1,505 behind; merge base `d1890f30...`.
- Main-side compare ref: `ae63e6a9e0e6b3a5401851cb00015698f280cd4c`, committed 2026-12-29T21:19:53Z.
- PR reports 91 changed files. It still contains paper-runner/ledger and Pages deployment changes; keep it unmerged and do not wholesale rebase.

## CI on exact PR head

[Termux Repository Audit #2382](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52397694242) ran on exact head `e295f839...` and completed SUCCESS. Job steps for checkout, Python setup, tracked Python compilation, unit tests, and whitespace validation all completed successfully. The connected job-step response did not expose test stdout/count, so this report does not claim a numeric test count. No artifact was uploaded. Earlier #2381 on `ea0836d6...` was cancelled and is superseded.

## Bitcoin — 17 candidates

Directly downloaded and inspected [artifact #17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199) from [run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439).

- ZIP: 7,713,203 bytes; recomputed SHA-256 `05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`, matching GitHub.
- Dataset: Coinbase BTC-USD hourly, 36,000 bars; 10,800 chronological OOS bars; dataset SHA-256 `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`.
- Run #39 was generated on **main** at `be973c53...`, not on today's PR head.
- Safety flags in JSON: `live_orders=false`; `paper_ledgers_read_or_written=false`.

| # | Candidate | OOS net 1x | Closed trades |
|---:|---|---:|---:|
| 1 | RSI14 mean reversion | -1.36% | 11 |
| 2 | Bollinger mean reversion | -7.95% | 70 |
| 3 | Z-Score20 mean reversion | -9.95% | 133 |
| 4 | Donchian 55/20 | -12.10% | 176 |
| 5 | Volume-confirmed breakout | -12.32% | 227 |
| 6 | Volatility squeeze breakout | -12.55% | 197 |
| 7 | RSI2 mean reversion | -16.30% | 216 |
| 8 | SMA200 regime | -16.70% | 181 |
| 9 | ROC60 momentum | -17.14% | 215 |
| 10 | ROC120 momentum | -18.18% | 198 |
| 11 | ATR channel breakout | -19.18% | 307 |
| 12 | Donchian 20/10 | -19.85% | 339 |
| 13 | ROC20 momentum | -19.86% | 319 |
| 14 | SMA20/50 trend | -25.83% | 364 |
| 15 | EMA12/26 trend | -25.86% | 369 |
| 16 | OBV confirmation | -33.92% | 547 |
| 17 | Stochastic reversal | -40.41% | 695 |

All 17 absolute OOS returns are negative at 1x/2x/3x. RSI14's stress returns are -1.36% / -2.17% / -2.98%; its block-bootstrap interval is [-3.08%, +0.01%]. The matched 25%-allocation buy-and-hold return is -16.85% at 1x. The ranking is descriptive only: the OOS segment has been inspected, there is no untouched final holdout, and the candidates are long/flat signal proxies rather than 17 fully specified trade state machines. **No BTC candidate promoted.**

## Slow Momentum

The current branch report documents run #32 and three lookbacks (56/84/112 days), but a fresh artifact-list request returned an empty list and direct download of reported artifact ID 14776180050 returned HTTP 404. Therefore its documented results remain historical report evidence, not an artifact reverified today. The workflow is manual dispatch plus path-filtered push; it has no daily schedule. No new run or PBO result is claimed.

## Gold

Downloaded and inspected [GC=F artifact #17334083065](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450/artifacts/17334083065) from [run #21](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450).

- ZIP: 61,487 bytes; SHA-256 `07e7f74bbe00165d598b398614ca3c91a6b75ac329a8ba8c57882861d30fa3de`, matching GitHub.
- Yahoo Finance COMEX continuous futures GC=F, 2,515 daily bars; dataset SHA-256 `c711ff74fc697a63f1cd89f64c3ce78deb170574c1151c2c2ecb88f0046f27c0`.
- EMA50/EMA200 + ATR90 completed 20 trades across three folds (4/7/9).
- 1x fold returns: +2.8648%, +3.3208%, -1.3863%; matched 25% buy-and-hold: +2.6804%, +16.6600%, +2.3998%. Candidate beat the benchmark in one of three folds only.
- 2x: +2.6945%, +3.0204%, -1.7413%; 3x: +2.5247%, +2.7211%, -2.0948%.
- Artifact safety flags both false. GC=F is not broker XAUUSD spot and does not validate Exness execution.

The separate `xauusd_broker_data.py` contract requires synchronized broker Bid/Ask OHLC, explicit UTC session/DST segments, contract size, commission, slippage and rollover data. No broker-exported XAUUSD history was available or evaluated today. **No gold candidate promoted.**

## Source review and changes

Reviewed `strategy_family_lab.py`, `strategy_family_evaluator.py`, `strategy_family_runner.py`, the multi-strategy workflow, the gold workflow, the slow-momentum workflow/report, and the adversarial simulator audit.

- Evaluator timing: completed close signal, next-open fill, subsequent open-to-open return.
- Runner allocation cap: 25%; descriptive ranking only.
- Fixed percentage costs do not model spread/depth/market impact/latency/partial fills.
- No new research runtime or repository checkout was available; no new backtest ran.

Files changed this run:
1. `research/WHJ_ADVERSARIAL_STRATEGY_SIMULATOR_AUDIT_2026-11-12.md` — appended exact-head/CI/artifact reconciliation.
2. `research/WHJ_DAILY_RESEARCH_2026-12-30.md` — this report.

No strategy source, test, paper ledger, balance, risk limit, schedule, credential, live-order path or deployment was changed. No Telegram messages, resets, merges or deployments occurred.

## Blockers and next research step

1. Re-run the isolated 17-candidate evaluator on a frozen PR head, with complete entry/exit state machines and a genuinely untouched final holdout.
2. Compare Coinbase and Bitstamp over identical UTC windows and matched benchmarks; report 1x/2x/3x, walk-forward windows, drawdown, risk-adjusted metrics and trade counts.
3. Retrieve a fresh slow-momentum artifact through a supported workflow-dispatch route; the old #32 artifact is currently unavailable.
4. Obtain broker-exported XAUUSD Bid/Ask history and matching contract/session/commission/swap metadata; do not substitute GC=F.
5. Keep PR #122 open and unmerged until the 1,505-commit divergence and operational ledger/Pages workflow changes are separately reviewed.
