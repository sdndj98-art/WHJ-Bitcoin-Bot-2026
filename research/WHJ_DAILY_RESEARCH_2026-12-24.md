# WHJ daily research reconciliation — 2026-12-24

## Scope and safety
Research-only review of branch `research/global-evidence-strategy-lab-20261112`, PR #122, current source/report contracts, and exact-head CI. No workflow dispatch, live/paper execution, ledger access, credential access, deployment, reset, or merge was performed.

## Repository and PR state
- PR #122: open, draft, unmerged; head `a8f154f0e444d1cbe2227c826e766db2f508811c`; base `main`.
- Latest branch commit: [a8f154f](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/a8f154f0e444d1cbe2227c826e766db2f508811c), dated 2026-12-23T18:46:42Z, message `docs(research): reconcile Dec 23 exact-head CI and artifact status`.
- Comparison against current main: 409 commits ahead, 1,436 behind; status `diverged`; main head `4099564e1349915998639618bcb2159bb3ad18a5`; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- PR remains unmergeable in the comparison. Changed-file set includes both `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`; do not merge or wholesale rebase.

## Exact-head CI
- [Termux Repository Audit #51410656472](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/51410656472) ran on exact head `a8f154f...` via push.
- Job `Python syntax and unit tests` completed successfully.
- Job log confirms Python 3.13.18, tracked Python compilation passed, **600 tests passed in 8.542 seconds**, and `git diff --check` passed.
- No artifacts were uploaded. This validates code/tests only, not strategy performance.
- No pull_request-event run was returned for this head.

## BTC — 17-candidate evidence
The latest 17-candidate report/artifact located in the audit remains the historical Coinbase run #39, not a fresh evaluation on this PR head:
- [Run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439), [artifact #17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199).
- 36,000 hourly Coinbase BTC-USD bars; 10,800 OOS bars; 17 boolean long/flat proxy streams; dataset SHA-256 `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`.
- All 17 candidates were negative at 1x/2x/3x. Descriptive 1x OOS ranking: RSI14 -1.36% (11 trades, periodic PF 0.350, close-to-close DD 1.41%); Bollinger -7.95% (70); Z-Score20 -9.95% (133); Donchian55/20 -12.06% (176); Volume Breakout -12.28% (227); Volatility Squeeze -12.73% (196); RSI2 -16.27% (215); SMA200 -17.08% (181); ROC60 -17.52% (215); ROC120 -18.20% (198); ATR Channel -19.14% (307); Donchian20/10 -19.95% (338); ROC20 -20.23% (319); SMA20/50 -25.97% (362); EMA12/26 -26.46% (369); OBV -34.64% (547); Stochastic -40.65% (696).
- RSI14 is least negative, not profitable; 11 trades are inadequate. The report states PBO not computed and warns that several named candidates are proxy signals, not canonical independent state machines.
- The current multi-strategy workflow code includes a three-fold expanding-window selector, but its own source explicitly warns that its final 15% is not an untouched holdout because prior reports exposed that interval. No fresh run/artifact on the current PR head was found in this review.

## Slow momentum
- Re-read `.github/workflows/slow-momentum-isolated-research.yml`: triggers are `workflow_dispatch` and path-filtered push; no schedule.
- Re-read `research/WHJ_SLOW_MOMENTUM_OOS_RESULTS_2026-11-12.md`. Latest result documented there is run #32 (2026-11-22), not a new Dec 24 run: 1,499 daily observations aggregated from 36,000 Coinbase hourly bars; 450 OOS daily bars; 13 hourly observations imputed and disclosed; daily snapshot SHA-256 `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6`.
- 56/84/112-day returns: -2.0545% / -7.2307% / -11.0823% at 1x; -3.1452% / -7.7005% / -11.9214% at 2x; -4.2220% / -8.1672% / -12.7512% at 3x. Closed trades: 15 / 7 / 13; PF: 0.7126 / 0.0948 / 0.0423. All negative, fewer than 30 trades, bootstrap intervals span zero. PBO 0.40 applies only to these three declared variants and this historical OOS segment.
- These are fixed historical OOS slices, not rolling walk-forward or forward paper results. No fresh slow-momentum artifact was returned for the current head.

## Gold
- Re-read `research/WHJ_XAUUSD_BROKER_FEED_CONTRACT_2026-11-13.md` and current `xauusd_broker_data.py` contract.
- The parser requires broker-exported XAUUSD Bid/Ask OHLC, timezone-aware ordered timestamps, explicit session/DST calendar, contract size, commission, slippage, swap and triple-swap weekday; it rejects GC=F and invalid/gapped inputs rather than imputing.
- No broker-exported Exness XAUUSD Bid/Ask historical dataset or complete verified broker specification is present. The existing GC=F results are futures-reference research only, not spot XAUUSD evidence. No spot strategy ranking or performance claim is made.

## Blockers and next step
1. GitHub connector exposes fetch/read, logs, artifacts, and reruns, but no workflow-dispatch action; therefore the manual slow-momentum or multi-strategy research workflow could not be started from this run.
2. No current-head BTC performance artifact and no current-head slow-momentum artifact were available; latest verified BTC universe evidence remains run #39 and slow momentum run #32.
3. XAUUSD spot evaluation remains blocked by absent broker Bid/Ask export and verified broker session/contract/cost metadata.
4. Next: run the isolated multi-strategy workflow on a pinned research commit through a supported manual-dispatch path, preserve its dataset snapshot and manifests, then reconcile Coinbase/Bitstamp on identical UTC windows with a genuinely untouched final holdout. Build spot-gold evaluation only after broker data is supplied.

No code, strategy, balance, paper ledger, risk limit, schedule, credential, deployment, or order path was changed. No real orders, Telegram messages, resets, merges, or promotions occurred.
