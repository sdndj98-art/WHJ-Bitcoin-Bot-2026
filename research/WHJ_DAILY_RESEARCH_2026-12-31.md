# WHJ Daily Research — 2026-12-31

## وقت المراجعة
2026-12-31 01:37 صباحاً — بغداد (Asia/Baghdad).

## حالة المستودع وPR #122
- Repository: `sdndj98-art/WHJ-Bitcoin-Bot-2026`
- Research branch: `research/global-evidence-strategy-lab-20261112`
- PR [#122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122): Open, Draft, unmerged.
- GitHub compare at review time: branch is diverged, **421 commits ahead / 1,516 behind**; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; compared main ref `739cf0d7c1baab6236b09758d4061f804662911a`.
- PR #122 was last updated 2026-12-29T22:37:58Z in the current lookup. Its issue payload did not expose an exact head SHA; do not infer one from the previous report's head.
- Do not merge or wholesale rebase. The compare still includes paper runner/portfolio, ledger, and Pages deployment files among the research changes.

## Latest CI observations
- [Termux Repository Audit #2390](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52629090990), commit `4a78877496b33c25bbf8a1ec8bdf85ddff824fd7`: completed SUCCESS. Job steps for checkout, Python setup, tracked Python compilation, unit tests, and whitespace validation all succeeded. The job-step response did not expose a numeric test count; no count is claimed.
- [Python tests #620](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52789078849): completed SUCCESS; unit-test job and its compile/test steps succeeded. Numeric stdout was not exposed in the step summary.
- [WHJ Dashboard Validation #648](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52789078842): completed SUCCESS.
- [WHJ Pull Request Tests #488](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52789078758): completed SUCCESS.
- [Paper Safety Tests #668](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52789078782): completed SUCCESS.
- [Termux Repository Audit #2392](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52789078908): completed SUCCESS.
- [WHJ EMA/ADX Independent Exchange Validation #216](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52789078909): completed SUCCESS. Its job completed data-validation, independent Bitstamp historical comparison, and report-upload steps. This is a historical exchange replication workflow, not forward paper evidence.
- These six latter runs are associated with PR #179 head `21887db9166dce5aef89b667d7e66df94a9a164c`, not PR #122's research branch head.

## Bitcoin — 17 candidates
- The last directly verified full-universe artifact remains [run #39 / artifact #17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439).
- Dataset: 36,000 hourly Coinbase BTC-USD bars; 10,800 chronological OOS bars; SHA-256 `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`.
- Descriptive 1x OOS ranking (all returns negative): RSI14 -1.36% (11 trades); Bollinger -7.95% (70); Z-Score20 -9.95% (133); Donchian55/20 -12.10% (176); Volume Breakout -12.32% (227); Volatility Squeeze -12.55% (197); RSI2 -16.30% (216); SMA200 -16.70% (181); ROC60 -17.14% (215); ROC120 -18.18% (198); ATR Channel -19.18% (307); Donchian20/10 -19.85% (339); ROC20 -19.86% (319); SMA20/50 -25.83% (364); EMA12/26 -25.86% (369); OBV -33.92% (547); Stochastic -40.41% (695).
- All 17 remain negative under 1x/2x/3x fixed fee/slippage stress. RSI14 is least negative, not profitable, and has only 11 closed trades. Its OOS slice is already inspected and is not an untouched final holdout.
- [Rolling walk-forward report](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/blob/research/global-evidence-strategy-lab-20261112/research/WHJ_BTC_ROLLING_WALK_FORWARD_RESULTS_2026-11-12.md): four expanding-window folds, 14,400 OOS intervals; adaptive selection portfolio returned -13.40% at 1x vs matched buy-and-hold -2.93%, max open-to-open DD -14.98%, periodic PF 0.90, Sharpe -1.62, 148 closed trades. At 2x: -22.50%; at 3x: -30.65%. It lost in all four folds and underperformed benchmark in three of four.
- No new 17-candidate historical run was found on the current PR #122 head in this review. The historical evidence remains a rejection/insufficient-evidence result, not a strategy approval.

## Slow Momentum and audit
- Re-read `research/WHJ_ADVERSARIAL_STRATEGY_SIMULATOR_AUDIT_2026-11-12.md`, `research/WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md`, and `.github/workflows/slow-momentum-isolated-research.yml`.
- The workflow is manual dispatch plus path-filtered push; it has no daily schedule.
- The report documents Run #32, but a fresh artifact listing returned empty and its reported artifact #14776180050 previously returned HTTP 404. Treat its figures as historical report-only evidence; do not claim a fresh artifact or rerun.
- The audit correctly distinguishes close-to-close DD from intraday DD, fixed costs from execution microstructure, OOS subperiods from true rolling walk-forward, and closed-trade PF from full liquidation economics.

## New qualification-gate issue discovered on PR #179
- [PR #179](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/179) is a separate Draft PR against main, not PR #122 and not the research branch. Its stated evidence from extended historical artifact #275: `ema20_50_daily_sma200_atr3_trailing` had +4.83% aggregate 2x-cost OOS but one stressed walk-forward window at -1.04%.
- Directly inspected its source/test patches: the qualification gate now requires all three 2x-cost walk-forward windows to be nonnegative, and a regression test ensures a positive aggregate cannot hide a losing stress window.
- Its six PR checks completed successfully, including independent Bitstamp validation. This is a sound fail-closed gate correction, but it has not been merged and was not ported to PR #122. Do not conflate the candidate or its artifact with the 17-candidate BTC universe.
- Artifact #275 itself was not downloaded or independently inspected in this run; the +4.83%/-1.04% figures are PR-description evidence only.

## Gold
- Last verified gold evidence remains [GC=F Run #21 / artifact #17334083065](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450): Yahoo Finance continuous COMEX futures, 2,515 daily bars, EMA50/EMA200 + ATR90, 20 closed trades over three folds. Candidate beat matched buy-and-hold in one of three folds only; not qualified.
- `xauusd_broker_data.py` and `research/WHJ_XAUUSD_BROKER_FEED_CONTRACT_2026-11-13.md` require synchronized broker Bid/Ask OHLC, UTC session/DST handling, contract size, commissions, slippage, and rollover. No broker-exported Exness XAUUSD history was located/evaluated in this run.
- Keep GC=F and XAUUSD Spot as separate instruments and cost models.

## Changes and tests this run
- This run added only this daily research report (no strategy/source/test changes). No local checkout/runtime was available to execute a fresh backtest or edit/test research source safely.
- GitHub source, branch comparison, PR metadata, patches, workflow job summaries, and historical reports were inspected directly.
- No strategy promoted; no paper ledger accessed or changed; no live orders, credentials, risk/schedule changes, Telegram, reset, merge, or deployment.

## Next concrete research step
1. Re-run the 17-candidate workflow on a frozen research head and preserve its artifact; add complete state-machine rules and reserve a genuinely untouched final holdout.
2. Compare Coinbase and Bitstamp on identical UTC boundaries and identical next-open fill/cost assumptions, then report per-candidate 1x/2x/3x, regime, drawdown, Sharpe/Sortino, and trade counts.
3. Independently inspect artifact #275 and validate PR #179's stressed-window gate against the actual JSON before considering whether an equivalent research-branch-only change is needed.
4. Obtain Exness XAUUSD Bid/Ask history and versioned contract/session/commission/swap metadata before any spot-gold performance claim.
