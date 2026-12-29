# WHJ Adversarial Strategy and Simulator Audit

Date: 2026-11-12
Scope: research branch `research/global-evidence-strategy-lab-20261112`; read-only source review.
Status: findings and implementation contract. No production strategy, paper ledger, risk limit, schedule, or live-order path was changed.

## Executive decision

**No candidate is approved.** The current EMA/ADX and slow-momentum results are research observations only. The slow-momentum implementation is useful as a baseline, but its reported metrics are not yet strong enough to support a promotion decision. The next engineering priority is simulator validity and experimental governance, not adding more indicators.

## Findings from source inspection

### F1 — Daily slow-momentum simulation marks risk only at closes (high)

File: `slow_momentum_lab.py`, `_simulate`.

The simulator marks liquidation value using daily close only. This cannot measure intraday adverse excursion, gap-through-stop losses, or intraday drawdown. It is acceptable for a close-only signal prototype, but its maximum drawdown must be labelled close-to-close and must not be compared as if it were an intraday risk measure.

Required change:
- Keep close-to-close drawdown but name it explicitly.
- Add a separate OHLC execution/risk simulator before claiming realistic stop or intraday-risk behaviour.
- If stop and target are both touched in one bar and intrabar ordering is unknown, assume the adverse ordering or use lower-frequency data.

### F2 — Cost model is a fixed percentage (high)

The current simulator applies a constant fee and slippage per side. The 2x/3x sensitivity is useful but does not model spread, volatility, traded notional, market impact, latency, or liquidity variation.

Required change:
- Preserve fixed-cost scenarios for reproducibility.
- Add a conservative spread-plus-slippage model, with slippage increasing with volatility and order-notional / observed-volume ratio.
- Report every component separately and clearly label unavailable components as assumptions.
- Never infer realistic fills from candle close alone.

### F3 — OOS sub-windows are not rolling walk-forward retraining (high)

The slow-momentum evaluator partitions the final 30% into three chronological slices. It does not retrain or reselect parameters in successive training windows. Calling these windows "walk-forward" overstates what is tested.

Required change:
- Rename these outputs to `oos_subperiods` or equivalent.
- Implement a separate rolling walk-forward protocol: at each fold, use only prior data for model/parameter selection, freeze the choice, and evaluate the next untouched block.
- Record train/validation/test boundaries and all variants considered in each fold.

### F4 — Profit factor omits any open position at window end (medium/high)

The simulator marks an open position to estimated net liquidation value for final equity, but its closed-trade profit factor is calculated only from completed trades. A reader could misinterpret PF as describing the full window economics.

Required change:
- Keep closed-trade PF, explicitly named as such.
- Report open-position count, unrealized net liquidation P&L, realized P&L, and final net liquidation equity separately.
- Do not synthesize an artificial closed trade merely to inflate the trade count.

### F5 — The fixed 25% allocation is not a risk budget (high)

The slow-momentum candidate allocates 25% of current cash on entry. That is a capital-allocation rule, not a stop-distance or volatility-based risk budget.

Required change:
- Preserve 25% allocation as the original benchmark candidate.
- Add a separately named risk-sized ablation using lagged volatility / ATR and a predeclared per-trade risk budget.
- Apply a hard notional cap no greater than the incumbent limit; the new overlay may reduce exposure but may not raise existing risk limits.
- Include gap and fee stress; a stop does not guarantee a maximum loss.

### F6 — Cost-stress benchmark needs exact matched treatment (medium)

The implementation reruns candidate and benchmark with multiplied fee/slippage, which is directionally correct. Reports must additionally verify that benchmark and candidate use identical window boundaries, capital base, initial allocation, fill timing, and cost assumptions.

Required change:
- Add assertions for identical dates and cost parameters.
- Report benchmark-relative excess return in percentage points for each OOS subperiod and cost scenario.
- Do not treat a candidate as robust if it only beats the benchmark in aggregate but loses in most subperiods.

### F7 — Selection bias and multiple testing are not fully quantified (high)

The research plan correctly warns about backtest overfitting, but the report needs a machine-readable trial manifest. The three fixed lookbacks are not the only trials if other modules, thresholds, data sources, and variants have been explored.

Required change:
- Record every candidate, parameter set, data version/hash, source, commit SHA, and run ID.
- Report total trial count and discarded variants.
- Reserve a final chronological holdout once; do not inspect it repeatedly during iteration.
- Where sample size permits, estimate PBO/CSCV or use a predeclared multiple-testing adjustment. If infeasible, state why.

### F8 — Minimum sample gate is not enough by itself (medium)

Thirty closed trades can still provide very weak evidence, especially for low-frequency daily momentum. A candidate with fewer trades should not fail as a strategy; it should be marked insufficient evidence.

Required change:
- Keep the repository's existing 30-trade gate as a minimum screening rule.
- Require confidence intervals / bootstrap uncertainty and minimum calendar coverage.
- Do not promote a candidate merely because it barely crosses the minimum.
- For sparse strategies, extend the observation period rather than lowering the gate.

## Required report contract

Every candidate report must include:

1. Dataset identity, source, spot/derivatives classification, time range, timezone, row count, gap count, duplicate count, imputed count, and immutable data hash.
2. Code commit SHA, parameter manifest, trial count, and run identifier.
3. Signal timestamp and earliest executable timestamp; explicit handling of incomplete candles.
4. Net return, annualized return, closed-trade PF, Sharpe/Sortino with frequency, max close-to-close drawdown, OHLC drawdown where available, exposure, turnover, time-under-water, tail loss, and open-position liquidation value.
5. Results by chronological OOS subperiod, market regime, normal/2x/3x costs, and independent exchange source.
6. Matched buy-and-hold and flat-cash comparisons using the same windows, capital, allocation, and cost model.
7. Concentration tests: contribution of top 1 / 5 trades and results after removing them (diagnostic only, not a replacement performance estimate).
8. Bootstrap uncertainty and sensitivity to start/end dates and nearby predeclared parameters.
9. Explicit status: `INSUFFICIENT EVIDENCE`, `REJECTED`, or `ELIGIBLE FOR ISOLATED PAPER REVIEW`.

## Revised promotion gates

A candidate is eligible only if all conditions hold:
- At least 30 closed OOS trades, plus adequate calendar coverage and uncertainty reporting.
- Positive net OOS return under baseline and 2x cost stress; 3x stress must be reported and investigated, not hidden.
- Closed-trade profit factor >= 1.20.
- Maximum drawdown <= 10%, with the drawdown measurement type stated.
- All three predeclared OOS subperiods non-negative.
- Beats matched buy-and-hold after costs in aggregate and does not materially underperform it in most subperiods.
- No material dependence on the top few trades.
- No data-integrity, causality, or risk-control violations.
- Independent forward-only paper validation before any promotion discussion.

Passing these gates permits only an isolated paper review. It does not authorize live trading.

## Ordered implementation backlog

### P0 — Correctness and transparency
1. Rename close-only drawdown and OOS subperiod fields to avoid overclaiming.
2. Add explicit realized/unrealized/final-liquidation metrics.
3. Add benchmark alignment assertions and per-window excess return.
4. Add deterministic tests for open positions, costs, window boundaries, and future-data invariance.

### P1 — Realistic execution
5. Add OHLC-aware adverse-excursion / drawdown reporting.
6. Add spread, volatility, and participation-aware conservative slippage scenarios.
7. Add explicit next-bar fill rules and gap-through-stop tests.

### P2 — Research governance
8. Add immutable trial manifest and data hashes.
9. Add true rolling walk-forward selection/evaluation.
10. Add bootstrap uncertainty, trade concentration, and parameter/date sensitivity.

### P3 — Only after P0-P2
11. Compare EMA/ADX, slow momentum, breakout, pullback, and mean-reversion candidates using the same simulator.
12. Test regime gating as a separately named ablation against the ungated strategy.
13. Keep every candidate in isolated research until independently reviewed.

## 2026-11-13 follow-up re-audit

### F9 — OHLC drawdown omitted realized exits (high)

A focused re-read of `ohlc_execution_lab.py` found that `max_intrabar_ohlc_envelope_drawdown_pct` was updated only while a position remained open at the end of the candle. A stop-loss, stop-gap, or next-open signal exit closes the position before that mark, so the realized loss could be omitted from the intrabar drawdown field even while close-to-close drawdown reflected it.

**Research-branch fix:** `close_position()` now records post-exit cash against the preceding intrabar equity peak immediately after every realized exit. This preserves stop/gap execution assumptions and does not change allocation, stop distance, fees, slippage, signals, or any paper account.

Regression coverage:
- A 5% stop on a 25%-allocated position must report a 1.25% realized intrabar drawdown on a flat-price fixture.
- A loss on a next-open signal exit must also contribute to intrabar drawdown.

Commits: source fix `b8667fc95f5b880a8447775c18a52b157f99269c`; regression tests `f4b4fa3e67bf4fb984ee6f0c2877e7f15d226a86`.

Validation completed in Termux Repository Audit run 43518359895 on research head 004eb3836b4508f5f55e04e250b12bfdeec3a04f: 554 unit tests passed, tracked Python compilation passed, and whitespace checks passed. Both realized-stop and next-open-exit OHLC drawdown regressions passed. The patch remains research-only and does not read or write paper ledgers, change risk limits or schedules, or enable execution.

## Safety invariants

- Do not invoke the historical research entry point if it can mutate existing paper state.
- Do not read, reset, seed, or rewrite existing forward paper ledgers for this audit.
- Do not alter existing risk limits, schedules, or live-order pathways.
- No exchange credentials, live orders, or real funds.
- Any failed data-quality or risk-control check must fail closed and be reported, not silently repaired.


## 2026-11-14 follow-up — exact dataset replay

### F10 — a dataset hash without the normalized payload cannot reproduce a historical run (high)

The BTC 17-strategy, slow-momentum, and GC=F artifacts recorded source labels, row counts, and SHA-256 fingerprints, but did not include the exact normalized market-data rows. Public candle endpoints can revise or backfill history; a hash detects a change but cannot reconstruct the input that produced a report.

**Research-branch remediation:**
- Added `research_snapshot.py` with canonical JSON serialization (`sort_keys`, compact separators, non-finite values rejected), SHA-256 over the canonical uncompressed bytes, and deterministic gzip compression.
- The isolated 17-strategy BTC workflow now uploads `btc_hourly_dataset.json.gz`.
- The isolated slow-momentum workflow now uploads `btc_daily_dataset.json.gz`.
- The GC=F futures-reference workflow now uploads `gc_f_daily_dataset.json.gz`.
- Each report identifies its snapshot filename; the reported dataset hash is the hash of the decompressed canonical JSON bytes.
- Snapshots contain only public normalized market-data rows. They do not contain accounts, paper ledgers, credentials, or order data.

Commits: helper `ba2c38a6c4313d2a5bf357f4fbe59017230f0ef1`; tests `be224fd7b5caa28e452d1866599433b96920cd03`; BTC workflow `78b78d1a79f9d08273ab78d397c14d977de8cb97`; slow-momentum workflow `d8f9753b85c14cf32ac4fefccf4f0e688434a16e`; GC=F workflow `b920858d64778e6aa5d2971bef7e49e27a308086`.

Validation completed on 2026-11-13:
- Termux Repository Audit run 43518359895: 554 tests passed; tracked Python compilation and whitespace checks passed.
- BTC 17-strategy workflow run 43518310574 succeeded and uploaded artifact `whj-multi-strategy-research-32` with `btc_hourly_dataset.json.gz`; decompressed canonical-data SHA-256 matched the report exactly (36,000 rows).
- Slow-momentum workflow run 43518319267 succeeded and uploaded `btc_daily_dataset.json.gz`; SHA-256 matched exactly (1,499 rows).
- GC=F workflow run 43518326396 succeeded; its five gold test groups passed (11 + 4 + 4 + 9 + 3 = 31 tests), and `gc_f_daily_dataset.json.gz` matched the report hash (2,515 rows).
- The five focused snapshot tests passed locally and are included in the 554-test CI run.

The broker-specific XAUUSD path still requires a non-secret bid/ask export and broker session/cost specifications; the GC=F snapshot is not a substitute.

## 2026-11-14 follow-up re-audit — same-bar peak before stop exit

### F11 — OHLC drawdown could omit the current bar's high when a stop closed the position (high)

A further source-level review found that the simulator resolved an intrabar stop before marking the current candle's high. The realized-exit fix in F9 compared post-exit cash with the prior bar's peak, but a large same-bar high could still be omitted from the conservative OHLC envelope whenever the stop closed the position before the normal high/low mark.

**Research-branch fix:**
- For a position that survives opening-gap checks, mark the current bar's high as a possible equity peak before resolving intrabar stop/target touches.
- On a stop hit, use the actual stop fill (including configured adverse slippage and fee) as the liquidation trough; do not count a lower wick that may have occurred after the position was stopped out.
- On a target-only exit or a bar that remains open, retain the bar-low liquidation mark.
- Opening-gap exits and next-open signal exits remain processed at the open before the subsequent bar range; execution, allocation, stop/target levels, fees, slippage, and account state are unchanged.

Regression coverage:
- A flat-price stop fixture still reports the 1.25% realized loss for a 5% stop on 25% allocation.
- A same-bar high of 120 followed by a 5% stop fill at 95 records the $1,050 envelope peak and $987.50 stop liquidation, or 5.9524% peak-to-fill drawdown.
- The stop/target collision remains stop-first.

Commits: source 8e8829e1f78c1c71d59336d4adb88bb1daceacb3; regression test d0d00ff42435ba31d0e2d0e792688ae97818d72b; audit documentation commit recorded below.

Validation: source review and deterministic test were added on the research branch. CI for these new commits has not yet been observed; no pass is claimed here.

## 2026-11-15 follow-up — validation, CSCV coverage, and rolling-window instability

### F11 validation closure

The same-bar high-before-stop OHLC envelope correction and its regression fixtures are now covered by the latest repository audit:
- Latest audit run: [43629280670](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43629280670), commit `74d9a15c51571765b19c227506e1662b74a08007`.
- A later repository audit on the research follow-up commit [43649648829](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43649648829), commit `c110b7f330425c894f968eaca066efe88780f8b5`, passed **557 unit tests**, tracked Python compilation, and `git diff --check`.
- The F11 tests are included in that 557-test suite. The prior “CI pending” statement above is superseded by these successful runs.

### F12 — PBO was skipped only because the OOS length was not divisible by the partition count (medium)

The BTC 17-candidate OOS stream contained 10,799 aligned hourly returns, so the original strict CSCV helper skipped PBO for 8, 6, and 4 equal partitions. A reproducible helper was added to trim only the newest remainder and disclose the exact omission:
- Helper: `cscv_probability_of_backtest_overfitting_with_tail_trim()`.
- Eight equal contiguous partitions, 1,349 observations each.
- 10,792 of 10,799 OOS returns used; seven newest observations trimmed.
- 35 complementary CSCV splits across the 17 declared candidates.
- Selection metric inside each split: maximum in-sample Sharpe.
- Result: PBO diagnostic **0.085714**, median logit rank 1.757858.
- The diagnostic is limited to this 17-candidate set and this already-used OOS segment. It is not a future-profit probability, not a global experiment census, and not an untouched final holdout.

Implementation and tests: commit [c110b7f](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/c110b7f330425c894f968eaca066efe88780f8b5). The updated isolated BTC workflow completed successfully as run [43649648836](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43649648836), artifact `whj-multi-strategy-research-33`. The 36,000-row gzip snapshot was downloaded, decompressed, and its SHA-256 matched the report exactly: `110e96bd167f93c0bef58fe3385f71acab9d2da96142ff687f4b4a679a10ee9a`.

### F13 — expanding-window candidate selection is unstable to a one-day rolling data-window shift (high)

Two consecutive 36,000-hour Coinbase snapshots were compared. The newer 1,500-day window shifted forward by one day while the evaluator and walk-forward code remained unchanged:
- Run 32, snapshot `4d0c0345…`: fold 3 selected RSI14; its training excess score was -65.97% versus SMA200 -66.33% (gap about 0.36 percentage points). Fold-3 OOS return was -1.11% on four closed trades.
- Run 33, snapshot `110e96bd…`: fold 3 selected SMA200; its training excess score was -64.01% versus RSI14 -64.26% (gap about 0.25 percentage points). Fold-3 OOS return was -13.17% on 80 closed trades.
- The aggregate stitched walk-forward 1x result moved from -12.89% to -23.29%; 2x moved from -21.98% to -35.01%; 3x moved from -30.14% to -44.95%.

This is a sensitivity finding, not proof that one fold is correct. The near-tie in training selection led to a materially different OOS result after a one-day window shift. Do not tune the selection rule post hoc; preregister a stability/abstention rule and test it on a later untouched period.

### Latest isolated slow-momentum refresh

Run [43649648867](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43649648867), artifact `whj-isolated-slow-momentum-21`, succeeded on the same code commit. Its 1,499-row daily snapshot hash matched the report: `9b3f47270eef545e813e0e73837dad322ac88291b7f5cc4720e31b44fb2793ea`.
- 56-day: -2.95% OOS, 15 closed trades, PF 0.6253, close-to-close DD 8.40%, 95% block-bootstrap CI [-16.46%, +13.74%].
- Matched 25% buy-and-hold: -9.88%.
- 56-day stress: -4.03% at 2x and -5.09% at 3x.
- Three-variant CSCV/PBO: 0.50 over 10 splits and six partitions. This is only a small-universe diagnostic.
- No slow-momentum candidate is promoted; the 15-trade sample remains below the 30-trade screening gate.

### PR scope safety review — do not merge as currently composed

PR #122 also contains `.github/workflows/btc-10usd-paper.yml`, which schedules an hourly paper runner, restores/saves a persistent paper ledger, commits a portfolio snapshot, and deploys GitHub Pages. It also contains `.github/workflows/deploy-dashboard-pages.yml`, which deploys the research-branch dashboard on matching pushes or manual dispatch. Neither workflow was run or modified during this research session. Keep the PR unmerged until these paper-ledger, schedule, and deployment changes are explicitly separated and reviewed against the project's safety constraints.



### F14 — several BTC candidate names imply entry/exit systems that the signal library does not fully implement (high)

A source-level semantics review of `strategy_family_lab.py` found that the current 17-candidate report evaluates boolean long/flat signal states, not necessarily canonical textbook trading systems:
- `donchian_20_10_breakout` only checks whether the current close is above the prior 20-bar high; there is no separate 10-bar-low exit rule.
- `donchian_55_20_breakout` only checks the prior 55-bar high; there is no separate 20-bar-low exit rule.
- `stochastic_reversal` is a one-bar event (`previous_k < 20 <= k`), while the common evaluator interprets booleans as persistent position state. The resulting 683 closed trades and 1.58% exposure therefore describe a one-interval pulse rule, not a conventional stochastic system with an explicit exit.
- `volatility_squeeze_breakout` and `volume_confirmed_breakout` also place compression/volume confirmation inside the position-state condition, so a trade can exit when the entry filter ceases to hold even if a separate exit rule would not have fired.

No code was changed for this finding. The current ranking remains valid only for the exact implemented signal-state definitions and must not be presented as a definitive test of the canonical Donchian 20/10, Turtle 55/20, or full stochastic/volume/squeeze systems. Before the next final candidate evaluation, define explicit entry and exit streams (or rename these candidates as signal proxies), add state-transition tests, freeze the definitions, and rerun all 17 on a new untouched protocol. Do not retrofit exits to the existing OOS report and call the changed rules the same experiment.



### F15 — OHLC cannot distinguish an intrabar stop gap from a continuous stop touch (medium/high)

The default OHLC simulator fills a stop touched after the bar opens at the configured stop price. If the candle opens above the stop and later records a low below it, OHLC alone cannot establish whether price crossed the stop continuously or gapped through it. The existing default is therefore a stop-level fill assumption, not a verified conservative fill for every fast-market path.

**Research-only remediation:**
- Preserve the existing `stop_price` default so earlier baseline results remain comparable.
- Add an explicit `bar_low_worst_case` sensitivity policy that fills an intrabar stop at that candle's low, then applies the same adverse slippage and fee.
- Label the low fill as a pessimistic OHLC bound, not as an expected or guaranteed executable price.
- Keep opening-gap fills at the opening price and retain stop-first ordering when both stop and target are touched.

Regression coverage compares a 5% stop on a 25%-allocated position: the default stop-level fill produces $987.50 final equity, while the candle-low stress at $90 produces $975.00. A separate test rejects unknown policy names.

This changes only the isolated research simulator's optional fill assumption. The default execution model, 25% allocation cap, configured paper risk limits, paper ledgers, schedules, and all order pathways remain unchanged. No strategy is evaluated or promoted by this patch.

### F15 validation closure — 2026-11-16

The optional intrabar stop-gap sensitivity policy and its fee/slippage accounting now have regression coverage on the research branch:

- Test commit: `594a241d26855027fb35f1f2a53e8cfd1f52fc3f`.
- Fixture: a 25%-allocated long enters at 100; the `bar_low_worst_case` policy references the candle low of 90; 0.20% adverse slippage produces a fill of 89.82; 0.10% fee per side produces final net-liquidation equity of $973.6538 (return -2.6346%).
- Repository audit: [run 43771208255](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43771208255) completed successfully on that commit: **560 unit tests passed in 4.455 seconds**, tracked Python compilation passed, and `git diff --check` passed.
- This validates deterministic accounting for the explicit OHLC stress policy only. It does not validate expected broker fills, tick-level paths, or any strategy's market performance.

The latest BTC and slow-momentum historical artifacts remain tied to code commit `c110b7f330425c894f968eaca066efe88780f8b5`. The three commits after that evaluation changed only `ohlc_execution_lab.py`, its tests, and this audit; the BTC strategy signal/evaluator and slow-momentum strategy/evaluator files were unchanged. The historical results therefore remain reproducible for their recorded source commit, but are not a new evaluation on the current branch head.


### F16 — OHLC simulator accepted booleans as numeric execution parameters (low/medium)

Python treats booleans as integers. The OHLC simulator's range checks therefore accepted fee=False and slippage=False as zero-cost settings, and accepted take_profit_pct=True as a 100% target. Non-numeric values could also raise a raw TypeError instead of the simulator's documented validation error.

**Research-only remediation:**
- Validate fee, slippage, allocation, stop percentage, and target percentage as finite numeric values before applying their existing bounds.
- Reject booleans explicitly, even though bool subclasses int.
- Preserve the existing fee/slippage defaults, 25% allocation cap, stop/target defaults, and execution behavior for valid numeric inputs.
- Add regression coverage for boolean, string, NaN, and infinite parameter values.

This is input-contract hardening only. It does not change configured paper risk limits, account balances, ledgers, schedules, trading pathways, or strategy behavior.


### F16 validation closure — 2026-11-16

The numeric-parameter contract hardening is covered by the repository-wide audit on the subsequent research head:

- Source fix: [commit 2ad50d0](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/2ad50d0e6c99bbdb8455a2af75b8e7f7ac51508b).
- Regression tests: [commit b3f8afe](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/b3f8afedd9b85c28a007e4d3cc0b7451210c61a7).
- Latest full repository audit including those tests: [run 43967507318](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43967507318), research head `3874d78df39299effd49e626f31cd3f6bc94144d).
- Result: **565 unit tests passed in 6.918 seconds**; tracked Python compilation and `git diff --check` passed.
- The new tests reject booleans, strings, NaN and infinity for fee, slippage, allocation, stop and target parameters. Valid numeric execution behavior and the 25% research cap remain unchanged.

This closes the input-validation finding only. It does not validate market fills, the OHLC path model, or any strategy's profitability.


### F17 independent 17-candidate Bitstamp replication — 2026-11-16

A new research-only workflow evaluates the same 17 predeclared boolean long/flat signal-state proxies on a separate Bitstamp BTCUSD hourly history. It does not alter any candidate rules and does not access paper state.

- Evaluator: `bitstamp_strategy_family_research.py`; workflow: [WHJ Bitstamp 17-Candidate Independent Research](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43967507369).
- Code commit: [3874d78](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/3874d78df39299effd49e626f31cd3f6bc94144d).
- Artifact: [whj-bitstamp-17-strategy-research-3, ID 14276064048](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43967507369/artifacts/14276064048).
- Workflow result: **success**. Four new report/regime tests passed; all shared strategy/evaluator/rolling/PBO/snapshot/Bitstamp-loader test suites passed; isolated modules compiled; all 17-candidate evaluation and artifact upload succeeded.
- Dataset: 72,000 hourly bars, 2018-08-30T22:00Z through 2026-11-16T21:00Z; gap-free, zero imputed bars, zero duplicate timestamps.
- Canonical dataset SHA-256: `b0113cfd54fe0aa29da724c534a2f6deb241a0ee123aa3efe7a0b59426361fb2`. The downloaded gzip snapshot was decompressed and its canonical bytes re-hashed; it matched the report. The downloaded artifact ZIP digest also matched GitHub's `d4ffea7d4885724d78e98a8b7a05e34085d25d88532078b5f327c18f9dbd2562`.
- Chronological 70/30 split: 50,400 training candles; 21,600 OOS candles and 21,599 OOS open-to-open returns (2024-05-30T22:00Z through 2026-11-16T21:00Z).
- Fixed costs: 0.10% fee + 0.05% slippage per side at 1x; both multiplied by 2x/3x. These match the Coinbase research assumptions to isolate price-series sensitivity; they are **not** Bitstamp account-specific fees, quoted spread, measured slippage or market impact.

#### Bitstamp OOS ranking at 1x

| Rank | Candidate | Net return | Max DD | Period PF | Sharpe | Closed trades | 2x | 3x |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | RSI14 | -3.38% | 3.43% | 0.452 | -1.895 | 37 | -6.03% | -8.60% |
| 2 | Bollinger | -16.84% | 16.88% | 0.370 | -4.418 | 209 | -28.91% | -39.23% |
| 3 | SMA200 | -22.31% | 27.89% | 0.941 | -1.329 | 381 | -41.63% | -56.15% |
| 4 | Z-Score20 | -23.23% | 23.30% | 0.492 | -4.891 | 358 | -41.32% | -55.15% |
| 5 | ROC60 | -25.84% | 32.27% | 0.915 | -1.771 | 481 | -48.31% | -63.97% |
| 6 | ROC120 | -27.10% | 31.77% | 0.918 | -1.767 | 437 | -47.48% | -62.17% |
| 7 | Donchian55/20 | -27.86% | 28.09% | 0.422 | -5.239 | 428 | -47.68% | -62.06% |
| 8 | Volatility Squeeze | -28.44% | 28.44% | 0.350 | -6.312 | 426 | -48.02% | -62.24% |
| 9 | Volume Breakout | -30.71% | 30.93% | 0.457 | -5.098 | 524 | -53.24% | -68.45% |
| 10 | RSI2 | -31.53% | 31.55% | 0.406 | -6.449 | 512 | -53.37% | -68.25% |
| 11 | ATR Channel | -39.44% | 39.58% | 0.425 | -6.447 | 684 | -63.75% | -78.31% |
| 12 | SMA20/50 | -40.50% | 41.88% | 0.825 | -3.476 | 744 | -65.95% | -80.52% |
| 13 | ROC20 | -41.93% | 42.82% | 0.828 | -3.520 | 765 | -67.29% | -81.58% |
| 14 | EMA12/26 | -43.20% | 43.21% | 0.857 | -3.224 | 817 | -69.23% | -83.34% |
| 15 | Donchian20/10 | -44.18% | 44.31% | 0.418 | -7.087 | 769 | -68.66% | -82.40% |
| 16 | OBV | -55.40% | 55.40% | 0.788 | -4.751 | 1,105 | -80.54% | -91.51% |
| 17 | Stochastic | -65.40% | 65.40% | 0.280 | -12.168 | 1,446 | -88.31% | -96.05% |

Matched 25% buy-and-hold returned **+3.56%** at 1x. Every one of the 17 candidates lost money at 1x, 2x and 3x; every candidate also underperformed the matched benchmark at 1x. The best candidate's conditional 24-hour block-bootstrap 95% interval was -5.96% to -1.24% (1,000 resamples); all top-five conditional intervals were below zero, but these intervals are not multiple-testing adjusted.

#### Independent expanding-window walk-forward

- Initial training: 39,600 bars; four contiguous test folds of 7,200 bars each; total 28,800 OOS returns; 3,599 newest bars unused.
- SMA200 was selected in all four folds using training-only excess return.
- Aggregate 1x: strategy **-16.79%**, matched buy-and-hold **+39.09%**, max open-to-open DD **26.58%**, periodic PF **0.971**, Sharpe **-0.640**, 501 closed trades, 13.05% exposure.
- 2x: **-42.87%**; 3x: **-60.78%**.
- Fold 1/2/3/4 strategy returns: -1.13%, +5.04%, -7.62%, -13.34%; matched benchmarks: +20.17%, +14.03%, +16.09%, -12.67%.

#### CSCV/PBO and regime diagnostics

- CSCV/PBO = **0.000000**, 8 contiguous partitions, 35 splits, 2,699 observations per partition, 21,592/21,599 observations used; 7 newest observations trimmed. This means the in-sample selected candidate did not fall below the median relative OOS rank in these splits. It does **not** mean the candidates are profitable or free of overfitting; every candidate's net OOS return is negative.
- OOS regime bars: bearish 8,401; bullish 8,500; sideways/transition 4,698. Regime values are log-return attribution by the regime known at the prior close, not separate regime portfolios.
- SMA200 attributed return: +10.28% in bullish bars, -24.64% in sideways/transition bars, -6.53% in bearish bars; total -22.31%. This illustrates substantial regime dependence despite its repeated training selection.

#### Cross-exchange interpretation

The Coinbase 70/30 run ranked RSI14 at -1.36% versus a -11.14% matched benchmark; the Bitstamp run ranked the same proxy at -3.38% versus a +3.56% benchmark. These OOS windows are not the same calendar interval, so this is not a strict same-date venue spread comparison. It nevertheless shows that relative ranking is highly sample/regime dependent; the absolute RSI14 return was negative on both datasets.

**F17 is closed as an evaluation-pipeline milestone, not as a strategy approval. F14 remains open:** Donchian and Stochastic (and other state proxies) still require explicit, frozen entry/exit semantics before the 17 candidates can be described as canonical trading systems. The cross-exchange run is historical research, not forward paper trading. No candidate is promoted.


### F18 exact same-calendar Coinbase–Bitstamp comparison — 2026-11-16

The full-history Bitstamp 70/30 split above begins earlier than the Coinbase OOS window. To remove that date-window confound, the evaluator now also freezes an exact same-calendar comparison against Coinbase multi-strategy run #33.

- Code: [commit f749a0e](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/f749a0e820a343fceb0fee1e7464c9618cadeef4).
- Workflow: [WHJ Bitstamp 17-Candidate Independent Research, run 43968648454](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43968648454).
- Artifact: [whj-bitstamp-17-strategy-research-6, ID 14276514574](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43968648454/artifacts/14276514574).
- Reference: Coinbase run [43649648836](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43649648836), code `c110b7f`, dataset SHA `110e96bd167f93c0bef58fe3385f71acab9d2da96142ff687f4b4a679a10ee9a`.
- Exact OOS open window: **2025-08-21T22:00:00Z through 2026-11-14T21:00:00Z**; 10,799 open-to-open returns, 10,801 Bitstamp rows including the prior completed signal candle and final endpoint.
- Bitstamp matched-slice SHA-256: `2d695ceb526a69a9816b85ed1f2d7dbe5bd13072eaf2062ab8bdf97a1784e9f6`. The slice was recomputed from the downloaded 72,000-row snapshot and matched. Full Bitstamp dataset SHA remains `b0113cfd54fe0aa29da724c534a2f6deb241a0ee123aa3efe7a0b59426361fb2`; the downloaded ZIP digest also matched GitHub's artifact digest.
- The report explicitly truncates Bitstamp data at the reference endpoint; a regression test changes every later OHLCV row and verifies the matched results and slice hash remain identical. This guards against future-row leakage in the matched comparison.
- Cost assumptions are identical to Coinbase (0.10% fee + 0.05% slippage per side at 1x; 2x/3x stress) to isolate the price series. They remain fixed proxies, not Bitstamp's account-specific fee schedule, spread, or market impact.

#### Same-date 1x comparison

| Rank | Candidate | Coinbase | Bitstamp | Bitstamp DD | Period PF | Sharpe | Trades | Bitstamp 2x | Bitstamp 3x |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | RSI14 | -1.3633% | -1.3451% | 1.39% | 0.355 | -1.873 | 11 | -2.16% | -2.96% |
| 2 | Bollinger | -8.5147% | -8.5148% | 8.51% | 0.281 | -4.632 | 84 | -14.10% | -19.35% |
| 3 | Z-Score20 | -10.6427% | -11.1827% | 11.18% | 0.437 | -4.910 | 146 | -20.40% | -28.66% |
| 4 | Donchian55/20 | -12.3917% | -12.3974% | 12.74% | 0.436 | -4.909 | 194 | -24.27% | -34.53% |
| 5 | Volatility Squeeze | -12.6200% | -13.4058% | 13.41% | 0.358 | -6.644 | 203 | -25.64% | -36.15% |
| 6 | Volume Breakout | -12.1569% | -14.2490% | 14.59% | 0.505 | -4.409 | 254 | -29.13% | -41.43% |
| 7 | SMA200 | -14.4767% | -14.7792% | 17.14% | 0.909 | -2.002 | 182 | -25.66% | -35.15% |
| 8 | ROC60 | -15.7099% | -16.0788% | 16.69% | 0.881 | -2.422 | 231 | -29.44% | -40.67% |
| 9 | ROC120 | -16.4685% | -16.2513% | 18.69% | 0.885 | -2.379 | 198 | -27.81% | -37.78% |
| 10 | RSI2 | -16.7561% | -17.1736% | 17.17% | 0.343 | -7.178 | 229 | -30.25% | -41.27% |
| 11 | ATR Channel | -18.1666% | -18.2922% | 18.59% | 0.480 | -5.385 | 322 | -35.83% | -49.61% |
| 12 | Donchian20/10 | -19.7443% | -19.9192% | 20.21% | 0.486 | -5.677 | 354 | -38.60% | -52.93% |
| 13 | ROC20 | -20.1493% | -19.9646% | 20.71% | 0.828 | -3.307 | 335 | -37.76% | -51.60% |
| 14 | SMA20/50 | -25.0615% | -24.9688% | 26.72% | 0.788 | -4.272 | 370 | -43.16% | -56.94% |
| 15 | EMA12/26 | -26.4535% | -26.7095% | 26.88% | 0.824 | -3.994 | 375 | -44.69% | -58.26% |
| 16 | OBV | -35.3842% | -33.0747% | 33.23% | 0.762 | -5.324 | 533 | -55.14% | -69.93% |
| 17 | Stochastic | -39.4443% | -40.5080% | 40.51% | 0.273 | -12.154 | 710 | -65.08% | -79.51% |

The matched 25% buy-and-hold benchmark was **-11.14%** on both feeds. All 17 candidates lost money at 1x, 2x and 3x. RSI14 and Bollinger beat the benchmark only in relative terms; both still lost capital, had negative Sharpe and PF below 1.

Across the 17 candidate net returns on this exact calendar window:
- Spearman rank correlation: **0.992647**.
- Pearson return correlation: **0.996070**.
- Mean absolute cross-feed return difference: **0.5268 percentage points**; maximum absolute difference: **2.3095 pp** (OBV).
- Candidate order differs only among ranks 4–6; the other 14 ranks match.
- CSCV/PBO: **0.085714** on both feeds (8 partitions, 35 splits, 1,349 observations per partition, 10,792/10,799 used; 7 trailing observations trimmed). This is a relative selection diagnostic, not a profitability probability.
- Conditional 24-hour block-bootstrap 95% intervals for the Bitstamp top five were all below zero; RSI14's interval was -3.1265% to -0.0540%. These intervals are not adjusted for selecting the top five on the same OOS sample.

**F18 closes the same-calendar cross-exchange comparison milestone. It does not close F14 or approve a strategy.** The very high rank/return correlations confirm that the poor results are not just a Coinbase-specific price-feed artifact for this window. The candidates remain the same long/flat signal-state proxies; their entry/exit semantics still require frozen canonical definitions. No forward-paper result or live profitability is claimed.


### F19 — slow-momentum cost-input validation

A source review found that the isolated slow-momentum evaluator reused Python's numeric comparisons without rejecting boolean and non-finite inputs first. In particular, `fee=False` and `slippage=False` were accepted as zero-cost assumptions; NaN could pass the range comparisons, and non-numeric strings could raise a raw `TypeError`. The periodic-return helper had the same cost-input weakness, and the public cost-stress helper did not reject non-finite multipliers.

**Research-only remediation:**
- Require fee and slippage to be finite non-boolean numeric fractions in `[0, 1)` in the evaluator, periodic-return helper, and direct cost-stress helper.
- Require periodic allocation to be a finite non-boolean numeric value in `(0, 0.25]`; the incumbent research cap is unchanged.
- Require the cost multiplier to be finite, non-boolean, numeric, and at least 1.
- Add regression cases for booleans, strings, NaN, positive/negative infinity, and sub-unit multipliers.

This is input-contract hardening only. It does not alter signal definitions, execution timing, normal cost assumptions, allocation, strategy results, paper ledgers, schedules, or trading pathways. The existing isolated slow-momentum workflow path filters include both the source and its test file. The push triggered the dedicated public-data workflow on 2026-11-17; its completed run and artifact are recorded in the validation closure below.


### F19 validation closure — 2026-11-17

- Research fix: [commit 63a82b8](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/63a82b8bf9768ba85bca14c2b00eb08e8567daf4).
- Full repository validation: [Termux Repository Audit run 44151979255](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44151979255), exact head `63a82b8bf9768ba85bca14c2b00eb08e8567daf4).
- Result: **571 tests passed in 7.751 seconds**; the three new F19 regression methods are present in the log and pass. Tracked Python compilation and `git diff --check` also passed.
- Dedicated slow-momentum workflow: [run 44151979400](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44151979400), conclusion `success`, exact same code head.
- Artifact: `whj-isolated-slow-momentum-22`, ID `14359971027`; ZIP digest `3d640f573cab6412447b9d8e2885ac9450018bc8fe5d37aac710fe07055deab3`.
- The artifact's decompressed daily dataset hash was independently recomputed and matched the JSON report and trial manifests: `5feba5d5f2f97eaec192ae058b2a689d09556717a7dabc686e1715a470f765db`.
- The artifact explicitly reports research-only execution disabled, no live orders, and no paper ledgers read or written.

This closes F19's input-validation and CI-verification task. It does not close the OHLC fill-realism findings, establish realistic spread/depth/market impact, create a rolling or untouched holdout, or validate profitability. The new historical results remain negative in absolute terms and no candidate is promoted.


### F20 — chronological timestamp integrity in the 17-signal input contract

A source review found that strategy_family_lab._rows() trusted the caller's row order and ignored timestamps on mapping-shaped candles. Duplicate or out-of-order rows could therefore be accepted by the standalone 17-candidate signal builder, even though the downstream Bitstamp data loader independently enforces hourly continuity.

**Research-only remediation:**
- When timestamps are supplied, require finite numeric, non-boolean values.
- Require timestamps to be present on every row or omitted on every mapping row; reject mixed timestamp coverage.
- Require strictly increasing timestamps, rejecting duplicates and out-of-order bars before indicators are calculated.
- Do not impose a universal gap-free interval in the signal library: timeframe/session-specific gap policy remains the responsibility of each source loader.

**Regression coverage:** four tests cover duplicate and out-of-order sequences, boolean/string/NaN/infinite timestamps, mixed mapping timestamp presence, valid mapping timestamps, and the documented all-omitted mapping case.

**Commits and validation:**
- Source guard and initial tests: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/53c27dbbf28aef950aa4a4a6e72d45375f5c7b40.
- Test-fixture correction (the first fixture removed a required positional timestamp instead of creating a mixed mapping): https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/4808ab87dd5919f5aa63b47e761a74986341225e.
- First validation on 53c27db correctly exposed that test-fixture mistake: 575 tests ran with one assertion failure; the source guard itself and all other tests passed.
- Corrected full repository audit on 4808ab8: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44189928767, **575 tests passed in 6.104 seconds**; compile-all-tracked-Python and git diff --check steps succeeded.
- Independent Bitstamp research workflow on the corrected head: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44189928739; shared strategy/evaluator tests and module compilation passed before the historical evaluation step. Final run conclusion is tracked separately.

This guard prevents silent chronological reordering at the signal-library boundary; it does not validate exchange session calendars, detect missing intervals by itself, change any signal or exit rule, or establish performance. No historical result is re-labelled and no candidate is promoted.


### Verified 17-candidate refresh — 2026-11-17

#### Coinbase run 35

- Workflow: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44189928803
- Artifact: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44189928803/artifacts/14375693324
- Artifact ZIP SHA-256: 775f5e30b1c9f14c2a46f2aacfa23367ca7b15a36f1a45a02d5a5a294d4c8cc2
- Dataset SHA-256 (recomputed from decompressed immutable snapshot): 2c3b21e004f0460b0f2647d995f5204d088811f700c94e95bbec67c31f0cb57e
- Code commit: 4808ab87dd5919f5aa63b47e761a74986341225e; run ID 44189928803.
- 36,000 hourly Coinbase BTC-USD candles; 2022-10-09T22:00Z through 2026-11-17T21:00Z; 25,200 training candles and 10,800 OOS candles (10,799 open-to-open returns); 13 hourly observations explicitly marked imputed.
- All 17 candidates remain negative at 1x, 2x, and 3x. At 1x the descriptive ranking starts RSI14 -1.3633%, Bollinger -8.5147%, Z-Score20 -10.6427%, Volume Breakout -12.1543%, Donchian55/20 -12.3891%; it ends OBV -35.4078%, Stochastic -39.7727%. The matched 25% buy-and-hold return was -11.4733%.
- RSI14: max open-to-open DD 1.4107%, periodic PF 0.3497, annualized hourly Sharpe -1.8879, 11 closed trades, 0.058% exposure. Its 1x/2x/3x returns were -1.3633%/-2.1741%/-2.9786%; low exposure and only 11 trades make relative outperformance weak evidence.
- CSCV/PBO 0.085714 across 17 fixed signal-state candidates, 8 contiguous partitions, 35 splits; 10,792/10,799 observations used and 7 newest observations trimmed. This remains a narrow diagnostic, not a future-profit probability or final holdout.
- The top-five conditional moving-block bootstrap 95% intervals all remained below zero: RSI14 [-3.1427%, -0.0027%], Bollinger [-12.1768%, -5.2190%], Z-Score20 [-14.5668%, -6.9280%], Volume Breakout [-16.9754%, -7.0383%], Donchian55/20 [-16.1004%, -8.6152%].
- Expanding-window walk-forward: four contiguous 3,600-return folds, 14,400 OOS returns, 223 closed trades. Adaptive portfolio -22.8438% at 1x, -34.7329% at 2x, -44.7935% at 3x; matched benchmark -0.7516%/-0.7888%/-0.8260%; 1x max DD 25.3867%, Sharpe -2.4771. Folds selected SMA200 three times and RSI14 once. This is a separate adaptive process, not a fixed-candidate backtest.

#### Independent Bitstamp run 8

- Workflow: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44189928739
- Artifact: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44189928739/artifacts/14375209983
- Artifact ZIP SHA-256: 6855f7c1a5fd2413a5649c2dfcfcb4cb28485d40a361e0fe1c54464f15a5dbff
- Dataset SHA-256 (recomputed from decompressed immutable snapshot): 38f9785f46f041ab4103beef984b0850971c35fa67601581f978088470818626
- Code commit: 4808ab87dd5919f5aa63b47e761a74986341225e; run ID 44189928739.
- 72,000 hourly Bitstamp BTCUSD candles; 2018-08-31T22:00Z through 2026-11-17T21:00Z; 50,400 training candles and 21,600 OOS candles (21,599 open-to-open returns); zero duplicate timestamps, zero hourly gaps, zero imputed candles.
- Full-history 70/30 OOS matched buy-and-hold returned +3.4502%, while all 17 strategy candidates were negative. Ranking starts RSI14 -3.3822% (DD 3.4275%, PF 0.4518, Sharpe -1.8949, 37 trades), Bollinger -16.8386%, SMA200 -22.0246%, Z-Score20 -23.2287%, ROC60 -25.5616%; it ends OBV -55.5558% and Stochastic -65.4366%.
- RSI14 cost stress: -3.3822%/-6.0280%/-8.6022% at 1x/2x/3x. All 17 candidates remain negative under every cost multiplier.
- Important cost caveat: the fixed 0.10% fee and 0.05% slippage per side deliberately match Coinbase to isolate price-series sensitivity. They are not Bitstamp account-specific fees, measured spread, order-book depth, impact, latency, or realized slippage.
- Full-history CSCV/PBO was 0.0 across 17 candidates, 8 partitions and 35 splits (21,592/21,599 returns used; 7 newest observations trimmed). This is only a ranking-selection diagnostic on this fixed universe and sample.
- Expanding-window walk-forward selected SMA200 in all four folds: adaptive portfolio -16.794% at 1x, -42.868% at 2x, -60.777% at 3x, versus matched benchmark +39.677%/+39.625%/+39.572%; 1x max DD 26.584%, Sharpe -0.640, 501 closed trades over 28,800 OOS returns. The four folds are stitched OOS, with a 3,600-bar unused tail.

#### Exact-date cross-exchange refresh

The Bitstamp run 8 matched-calendar section still referenced Coinbase run 33 (ending 2026-11-14), not the newer Coinbase run 35. The reference was therefore updated, without changing candidate rules or cost assumptions, to pin Coinbase run 35:
- run 44189928803, commit 4808ab87dd5919f5aa63b47e761a74986341225e;
- dataset SHA-256 2c3b21e004f0460b0f2647d995f5204d088811f700c94e95bbec67c31f0cb57e;
- OOS first open 2025-08-24T22:00:00Z, last candle 2026-11-17T21:00:00Z, 10,799 open-to-open returns.
- Reference update and pinning regression test: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/97ffc720584362cc6c52603862effbbb435e020a.
- The resulting Bitstamp run 9 was still executing at this report revision; do not treat its same-calendar result as completed until its artifact is uploaded and checked.

**Current promotion decision remains NO CANDIDATE PROMOTED.** Historical OOS and walk-forward results are not forward paper trading. No candidate has sufficient evidence for production use.


### F21 — latest exact-calendar Coinbase/Bitstamp replication closed — 2026-11-17

The updated reference to Coinbase run 35 completed successfully on Bitstamp run 9. This is now the exact same OOS calendar window on both exchanges, not the older run-33 reference.

- Bitstamp workflow: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44190499641.
- Artifact: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44190499641/artifacts/14377350619.
- Artifact ZIP SHA-256: 2aeace368b2a1e9fab5149691bf74c71896e328e68a29fc9414759a062773bcd.
- Artifact dataset SHA-256: 38f9785f46f041ab4103beef984b0850971c35fa67601581f978088470818626 (recomputed from decompressed snapshot; matches report).
- Bitstamp dataset: 72,000 hourly candles, 2018-08-31T22:00Z through 2026-11-17T21:00Z; 0 duplicate timestamps, 0 hourly gaps, 0 imputed candles.
- Coinbase reference: run 44189928803, commit 4808ab87dd5919f5aa63b47e761a74986341225e, dataset SHA-256 2c3b21e004f0460b0f2647d995f5204d088811f700c94e95bbec67c31f0cb57e.
- Exact shared OOS window: 2025-08-24T22:00Z through 2026-11-17T21:00Z; 10,799 open-to-open returns. The matched Bitstamp slice contains 10,801 candles including the prior signal bar and endpoint; slice SHA-256 6f2a6aa261a12626a7ac948fdad202cf61d41c50059a8b91fb1a64ff46f0cd5a.
- Matched buy-and-hold: Coinbase -11.4733%; Bitstamp -11.4888%.
- Across the 17 candidates' cumulative net returns on this same calendar, Spearman rank correlation = **0.985294**, Pearson correlation = **0.997105**, mean absolute return difference = **0.4672 percentage points**, maximum absolute difference = **2.0931 percentage points**; 13 of 17 ordinal positions are identical.
- The matched ranking still has every candidate negative at 1x/2x/3x. Best five Bitstamp 1x: RSI14 -1.3451%, Bollinger -8.5148%, Z-Score20 -11.1827%, Donchian55/20 -12.3958%, Volatility Squeeze -13.4058%. Worst: Stochastic -40.8298%.
- Matched-window CSCV/PBO = 0.114286 across 17 fixed candidates, 8 contiguous partitions and 35 splits; 10,792/10,799 returns used, 7 newest observations trimmed. This remains a narrow selection diagnostic only.
- Full Bitstamp-history 70/30 results and walk-forward remain as recorded in the run-8 section above; the run-9 change only refreshes the exact Coinbase reference window and matched-calendar diagnostics.

**Execution/test evidence:** Bitstamp run 9 completed successfully. It ran 57 tests across the isolated report and shared contracts, compiled the research modules, evaluated all 17 candidates, and uploaded the artifact. Full repository audit run 1676 on commit 32e0b9c passed **576 tests in 7.130 seconds**, with tracked Python compilation and git diff --check successful: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44190910372.

This closes the exact-calendar cross-exchange replication task for the current fixed signal-state definitions. It does not close F14 (entry/exit semantics), actual venue-specific spread/fees/impact, an untouched final holdout, or forward paper validation. It is evidence that the negative candidate ranking is not a Coinbase-only artifact; it is not evidence that any candidate is profitable.


### F22 — machine-readable candidate semantics are now carried by the batch runner — 2026-11-18

F14 correctly identified that several candidate names could be mistaken for canonical trading systems. The signal library and common batch runner previously exposed the limitation in prose/audit documentation, but the runner's machine-readable result did not carry the per-proxy caveats.

**Research-only remediation:**
- `strategy_universe()` now publishes an explicit `signal_semantics` object identifying the common boolean long/flat state interpretation and the known Donchian, stochastic, volume-confirmation, and volatility-squeeze limitations.
- `run_strategy_universe()` carries this object into its returned report metadata.
- Regression tests assert the semantics are present and accurately describe the missing exit rules and one-bar stochastic event.
- No signal calculation, evaluator behavior, historical candidate ID, cost assumption, allocation cap, or paper/live pathway was changed.

This is a reporting-contract correction, not a canonical strategy implementation. Existing historical artifacts remain unchanged and retain their original proxy semantics. A new historical evaluation is not needed solely for this metadata addition; the full repository CI must still validate the code and tests. No candidate is promoted.

### F23 — exact-calendar cross-exchange reference refreshed to Coinbase run 40 — 2026-11-19

The previous Bitstamp run 13/14 artifacts still carried the Coinbase run-35 calendar reference. Coinbase run 40 had a newer immutable 36,000-bar snapshot, so those earlier matched-window summaries must not be described as the latest exact-calendar replication. The pinned reference was refreshed to run 40 and independently re-evaluated on Bitstamp run 17. No candidate rule or cost assumption changed.

**Pinned Coinbase reference**
- Workflow: [Coinbase multi-strategy run 40](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44414511120).
- Code commit: `f71f2427ffbb211d9b44aae2f2bd657bff4c88c8`.
- Dataset SHA-256: `3b1d145f79f21e8e2a84d94e6d1f64b5845fc3c5557cc7d93a806f9cca043804` (recomputed from decompressed canonical JSON and matched the report).
- 36,000 BTC-USD hourly candles; 25,200 train candles; 10,800 OOS candles / 10,799 open-to-open returns; 13 explicitly marked imputed hourly observations.
- OOS first open: 2025-08-25T22:00:00Z; last candle: 2026-11-18T21:00:00Z.
- The 17 fixed signal-state proxies were negative at 1x, 2x, and 3x costs. The best-ranked RSI14 proxy returned -1.3633% at 1x (DD 1.4107%, periodic PF 0.3497, Sharpe -1.8879, 11 closed trades). The matched 25% buy-and-hold benchmark returned -11.3461%.

**Independent Bitstamp refresh**
- Workflow: [Bitstamp 17-candidate run 17](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44415730207).
- Artifact: [whj-bitstamp-17-strategy-research-17](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44415730207/artifacts/14479033160).
- Artifact ZIP SHA-256: `2365639fdafadee4f9de00dcffa358bc89d8a3e4df85203e7a0b85864152babb`.
- Code commit: `631e35ea22ef1a9f15086cc8dd4dd9115dd0383a`.
- 72,000 BTCUSD hourly candles; 50,400 train candles; 21,600 OOS candles / 21,599 open-to-open returns; 0 duplicate timestamps, 0 gaps, 0 imputed candles.
- Dataset SHA-256: `5e9d2343b3ba8484aa1430b5d3055965259ac4298d4a49e0ab2cf380004c054a` (recomputed from decompressed canonical JSON and matched the report).
- Full-history 70/30 OOS benchmark: +2.83%; all 17 candidates negative at 1x/2x/3x. Best RSI14: -3.3822% (DD 3.4275%, PF 0.4518, Sharpe -1.8949, 37 trades).
- Full-history CSCV/PBO: 0.0 across 17 fixed candidates, 35 splits, 8 partitions; 21,592/21,599 returns used and 7 newest observations trimmed. This remains a narrow ranking diagnostic, not a future-profit probability.

**Exact shared calendar — 10,799 returns on both venues**
- Coinbase reference: run 44414511120; Bitstamp run 44415730207.
- Shared window: 2025-08-25T22:00:00Z through 2026-11-18T21:00:00Z.
- Bitstamp matched slice: 10,801 candles including prior signal bar and endpoint; SHA-256 `1130c7411933db15e716e84cca132fc15e5303e3ac6cbff4d641028cc681d675`.
- Matched 25% buy-and-hold: Coinbase -11.3461%; Bitstamp -11.3554%.
- Across all 17 cumulative net returns: Spearman rank correlation **0.985294**; Pearson correlation **0.997082**; mean absolute return difference **0.4702 percentage points**; maximum absolute difference **2.0931 percentage points**; 13/17 ordinal positions identical.
- Matched Bitstamp top five at 1x: RSI14 -1.3451% (11 trades), Bollinger -8.5148% (84), Z-Score20 -11.1827% (146), Donchian55/20 -12.3958% (193), Volatility Squeeze -13.4058% (203). All five, and all remaining candidates, are negative at 1x/2x/3x.
- Matched CSCV/PBO: 0.085714 across 17 candidates, 35 splits, 8 partitions; 10,792/10,799 returns used and 7 newest observations trimmed. This is a fixed-universe selection diagnostic only.
- Walk-forward on full Bitstamp history selected SMA200 in all four folds. Stitched 28,800-bar adaptive OOS: -16.7937% at 1x versus +42.4975% matched buy-and-hold; DD 26.5845%, Sharpe -0.6396, 501 closed trades. At 2x/3x the strategy returned -42.8682%/-60.7772%. This is an adaptive selection process, not one fixed candidate.

**CI and interpretation**
- Repository audit [run 1751](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44415730199): **581 tests passed in 8.874 seconds**; tracked Python compilation and `git diff --check` succeeded.
- Bitstamp run 17: **62 tests passed across 8 test groups**, research-module compilation succeeded, all 17 candidates evaluated, and the artifact uploaded successfully.
- Two earlier attempts on the reference-refresh change failed before research evaluation: one malformed Markdown f-string and one stale run-35 fixture assertion. Both were corrected; the final run 17 and audit run 1751 above are successful.
- The report's regime attribution is bar-level attribution by the regime known at the prior close, not separate regime portfolios. RSI14 has only 25 active signal bars in this matched sample (all in the bullish bucket), so its small trade count is not regime-robust evidence.
- The 17 candidates remain boolean long/flat signal-state proxies, not fully specified canonical entry/exit systems (F14 remains open). Costs are still fixed 0.10% fee + 0.05% slippage per side for controlled cross-venue comparison, not measured Bitstamp fees/spread/impact. There is still no untouched final holdout or sufficient forward-paper evidence.

**NO CANDIDATE PROMOTED.** This refresh corrects the exact-calendar reference and strengthens replication evidence; it does not establish profitability or justify paper/live promotion.


### F24 — Coinbase run 44 refresh and pending Bitstamp exact-calendar replay — 2026-11-19

The current Coinbase isolated research artifact is newer than the Bitstamp matched-calendar artifact previously cited in F23. This section records the exact state and prevents the older Bitstamp overlap from being described as a run-44 replication.

**Coinbase run 44 — verified artifact**
- Workflow: [Coinbase multi-strategy run 44](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44420240828).
- Artifact: [whj-multi-strategy-research-44](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44420240828/artifacts/14481148261); ZIP SHA-256 `58464cdb5f28c43781ffb9a5479ff82451a19bc4cde68b721230d1bd3b2bbc05`.
- Code commit: `b53c64f38c193f42f87e3b3af41791fcab3393f0`; run completed successfully.
- 36,000 Coinbase BTC-USD hourly candles; 25,200 training candles; 10,800 OOS candles / 10,799 open-to-open returns. OOS begins at `2025-08-25T23:00:00+00:00`; final candle is `2026-11-18T22:00:00+00:00`.
- 13 hourly observations are explicitly marked imputed. The canonical decompressed snapshot SHA-256 was independently recomputed from the artifact and matches `ac79d7b801559e74af89e242606b78ebbf35318a1374f98da0bd8cf28972a908`.
- All 17 V1 boolean long/flat proxies lose at 1x, 2x, and 3x fixed costs. Best by 1x net return is RSI14: `-1.3633%`, open-to-open DD `1.4107%`, periodic PF `0.3497`, annualized hourly Sharpe `-1.8879`, 11 closed trades; 2x `-2.1741%`, 3x `-2.9786%`. Matched 25% buy-and-hold is `-11.4976%`.
- CSCV/PBO is `0.085714` across 17 fixed candidates, 35 splits, 8 partitions; 10,792 of 10,799 returns used and seven newest observations trimmed. This is a narrow selection diagnostic, not a future-profit probability.
- Expanding-window four-fold adaptive selection: 14,400 stitched OOS bars; strategy `-22.2890%` versus matched buy-and-hold `-1.0830%`, DD `25.3867%`, periodic PF `0.8805`, Sharpe `-2.3939`, 223 closed trades. Cost-stressed strategy returns: 2x `-34.2636%`, 3x `-44.3966%`.

**Independent Bitstamp run 17 — valid full-history result, stale matched-calendar reference**
- Workflow: [Bitstamp 17-candidate run 17](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44415730207).
- Artifact: [whj-bitstamp-17-strategy-research-17](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44415730207/artifacts/14479033160); ZIP SHA-256 `2365639fdafadee4f9de00dcffa358bc89d8a3e4df85203e7a0b85864152babb`.
- Code commit: `631e35ea22ef1a9f15086cc8dd4dd9115dd0383a`; run completed successfully with 62 tests across eight test groups, module compilation, 17-candidate evaluation, and artifact upload.
- 72,000 Bitstamp BTCUSD hourly candles; 50,400 training candles; 21,600 OOS candles / 21,599 open-to-open returns; zero duplicates, gaps, or imputed bars. Canonical snapshot SHA-256 recomputed from the artifact matches `5e9d2343b3ba8484aa1430b5d3055965259ac4298d4a49e0ab2cf380004c054a`.
- Full-history 70/30 OOS benchmark: `+2.8254%`; all 17 candidates are negative at 1x/2x/3x. Best RSI14: `-3.3822%`, DD `3.4275%`, periodic PF `0.4518`, Sharpe `-1.8949`, 37 closed trades.
- Its embedded matched-calendar block still references Coinbase run 40, not run 44: first OOS open `2025-08-25T22:00:00+00:00`, last Bitstamp candle `2026-11-18T21:00:00+00:00`. It must not be cited as the exact-calendar replication of Coinbase run 44, whose window begins one hour later and ends at 22:00 UTC.

**Current branch reference and validation blocker**
- The research source `bitstamp_strategy_family_research.py` and its regression test now pin Coinbase run 44, commit `b53c64f38c193f42f87e3b3af41791fcab3393f0`, and its dataset hash/window. The immediately preceding code commit `6009c675dffce2206c797b64a9919024717a85e9` updates the reference-pin test; current branch head `33953cdd64b575b9b28cdd1aa2fc2df56281f474` is this documentation-only audit refresh.
- The Bitstamp workflow path filter includes `tests/test_bitstamp_strategy_family_research.py`, so the commit is eligible to trigger a fresh Bitstamp run. However, the available GitHub connector exposes only PR-triggered runs for a commit and returns no run for this push-triggered commit; the combined commit-status endpoint also returns no status entries. The latest observable Bitstamp artifact remains run 17 on the older code commit. Therefore the run-44 Bitstamp replay and CI for commit `6009c675dffce2206c797b64a9919024717a85e9` are **not verified in this audit**. Do not claim that the refreshed exact-calendar comparison passed until a new Bitstamp artifact and its job logs are retrieved.
- The attempted direct public Git clone was blocked by unavailable DNS/network access in the execution container. GitHub file/artifact reads succeeded; no local repository test run is claimed.
- No strategy is promoted. No paper ledger, balance, schedule, risk limit, exchange secret, Telegram path, or live order path was accessed or changed.

**Decision:** keep PR #122 open and unmerged. The next concrete step is to retrieve the Bitstamp workflow run triggered by commit `6009c675dffce2206c797b64a9919024717a85e9`, verify its artifact digest and recomputed data/slice hashes, then compare all 17 candidates on the exact run-44 calendar. If that workflow did not trigger or failed, rerun only the isolated Bitstamp research workflow after confirming its head commit; never run the paper or deployment workflows.


### F25 — overflow-safe numeric validation across isolated evaluators — 2026-11-19

A reproducible Python edge case remained in the F15/F16 OHLC simulator and the F19 slow-momentum evaluator: `math.isfinite(10**1000)` raises `OverflowError` while converting the integer to a float. The validators called `math.isfinite` directly, so this unrepresentable input escaped the modules' documented `ValueError` fail-closed contract.

**Research-only remediation:**
- Both modules now use a strict finite-number helper: booleans and non-`int`/`float` values are rejected; conversion to float is guarded against `OverflowError` and `ValueError` before the finite check.
- OHLC candle prices and execution parameters reject unrepresentably large integers with the intended validation error.
- Slow-momentum evaluator prices, direct signal-helper inputs, periodic-return prices/costs/allocations, and cost-stress multipliers use the same guarded validation.
- Regression tests cover oversized integers across these entry points. Ordinary in-range numeric behavior, strategy signals, execution assumptions, the 25% research cap, and all paper/live pathways are unchanged.

**Validation state:** source and regression tests are committed below. A new repository CI run is required to close F25; no test pass is claimed until the workflow output for the resulting branch commit is inspected. This edge-case fix does not address spread/depth/impact, latency, tick-level path reconstruction, or the pending Coinbase-run-44 exact-calendar Bitstamp replay.

No strategy is promoted. No paper ledger, balance, schedule, risk limit, exchange secret, Telegram path, or order pathway was accessed or changed.


### F26 — fixed-candidate walk-forward evaluation and multi-metric ranking for all 17 (2026-11-20)

**Implementation**
- `rolling_walk_forward.py` now evaluates every fixed candidate on every expanding-window OOS fold, in addition to the existing adaptive fold selector. It emits per-candidate fold metrics, aggregate 1x/2x/3x net results, drawdown, periodic PF, Sharpe, closed trades, and regime attribution.
- Regimes are classified causally at the signal close using close vs SMA200 and the SMA200 value 20 bars earlier. Per-regime net log contributions reconcile to aggregate OOS log growth. They are explicitly descriptive conditional contributions, not independently executable regime portfolios.
- `strategy_ranking.py` adds `rank_fixed_candidate_walk_forward`, with a fixed 100-point relative research score: net return 20%, drawdown control 15%, worst fold 15%, positive-fold consistency 10%, risk-adjusted PF/Sharpe 10%, 2x/3x cost robustness 10%, regime robustness 10%, and trade sample size 10%.
- The strict research screen requires positive 1x/2x/3x returns, max DD <=15%, PF >1, Sharpe >0, at least 30 closed trades, at least 75% positive folds, at least 30 active bars in all three regimes, and positive regime contribution in at least two. A score is not a probability or promotion approval.

**Coinbase run #50**
- [Workflow #50](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44631838327) — success; [artifact](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44631838327/artifacts/14581927987).
- 36,000 hourly BTC-USD candles; 25,200 train candles; 10,800 OOS candles / 10,799 OOS returns; 13 imputed hourly observations disclosed.
- Dataset SHA-256: `25a2ebdce5893d499759b6d990bbe628ee36e52bf22a04277b79e4f9b1f202d1`; artifact ZIP SHA-256: `d9d0f88c23065d77c7a6802e8065f58295326cb6c80e7a3d55e7c2f5fedecbfa`.
- Fixed-candidate WF: four contiguous folds of 3,600 returns each; 14,400 aggregate WF returns; all 17 candidates ranked; 0/17 passed the research screen.
- Best WF score was RSI14 at 46.67, but it had only 18 closed trades, -1.5314% WF return, -2.8525% at 2x, -4.1564% at 3x, one of four positive folds, and active coverage in only one of three regimes. It is not eligible for the next stage.
- Next highest scores: Bollinger 31.83 (-11.1289% WF), Z-Score20 28.27 (-14.6963%), SMA200 25.29 (-20.9631%), and Volatility Squeeze 24.89 (-17.1504%). No candidate had three positive folds; every candidate was negative at 2x and 3x.

| Rank | Candidate | Score | WF 1x | DD | PF | Sharpe | Trades | WF 2x | WF 3x | Positive folds | Regimes covered |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | RSI14 | 46.67 | -1.5314% | 1.7848% | 0.4556 | -1.6000 | 18 | -2.8525% | -4.1564% | 1/4 | 1/3 |
| 2 | Bollinger | 31.83 | -11.1289% | 11.5936% | 0.3543 | -4.3846 | 130 | -19.3893% | -26.8845% | 0/4 | 1/3 |
| 3 | Z-Score20 | 28.27 | -14.6963% | 15.2298% | 0.5018 | -4.6225 | 227 | -28.0571% | -39.3292% | 0/4 | 1/3 |
| 4 | SMA200 | 25.29 | -20.9631% | 26.6593% | 0.9150 | -1.9501 | 266 | -35.2893% | -47.0227% | 1/4 | 2/3 |
| 5 | Volatility Squeeze | 24.89 | -17.1504% | 17.7415% | 0.3982 | -5.3463 | 272 | -32.4470% | -44.9236% | 0/4 | 3/3 |
| 6 | Donchian55/20 | 23.52 | -18.6213% | 19.1099% | 0.4236 | -5.0379 | 279 | -33.9940% | -46.4670% | 0/4 | 3/3 |
| 7 | Volume Breakout | 23.51 | -18.6350% | 19.2864% | 0.4967 | -4.4133 | 324 | -36.1965% | -49.9721% | 0/4 | 3/3 |
| 8 | RSI2 | 19.21 | -22.5325% | 22.9529% | 0.3884 | -6.9758 | 354 | -40.6051% | -54.4660% | 0/4 | 2/3 |
| 9 | ROC120 | 17.63 | -24.4469% | 29.7175% | 0.8858 | -2.4718 | 313 | -40.2853% | -52.8076% | 0/4 | 2/3 |
| 10 | ROC60 | 17.16 | -28.5659% | 32.3442% | 0.8565 | -3.0990 | 354 | -45.2514% | -58.0438% | 0/4 | 2/3 |
| 11 | EMA12/26 | 16.34 | -35.2791% | 38.8803% | 0.8320 | -3.8445 | 549 | -57.1330% | -71.6120% | 0/4 | 3/3 |
| 12 | ATR Channel | 16.26 | -27.0440% | 27.8969% | 0.4294 | -6.1089 | 444 | -47.7171% | -62.5369% | 0/4 | 3/3 |
| 13 | Donchian20/10 | 16.08 | -29.7366% | 30.3622% | 0.4323 | -6.5713 | 493 | -51.4646% | -66.4782% | 0/4 | 3/3 |
| 14 | SMA20/50 | 15.80 | -35.1378% | 38.9688% | 0.7810 | -4.4795 | 522 | -56.1601% | -70.3733% | 0/4 | 3/3 |
| 15 | ROC20 | 15.72 | -33.3836% | 37.0215% | 0.8037 | -4.1243 | 523 | -55.0251% | -69.6405% | 0/4 | 2/3 |
| 16 | OBV | 15.01 | -46.1118% | 48.0480% | 0.7575 | -5.6036 | 763 | -69.6031% | -82.8576% | 0/4 | 3/3 |
| 17 | Stochastic | 14.07 | -49.5913% | 49.6055% | 0.2718 | -12.0113 | 935 | -75.0089% | -87.6135% | 0/4 | 3/3 |

**Bitstamp run #31 (full-history WF and exact-calendar replay pinned to Coinbase run #50)**
- [Workflow #31](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44632509631) — success; [artifact](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44632509631/artifacts/14582333190).
- 72,000 hourly candles; zero duplicate timestamps, zero gaps, zero imputed bars; dataset SHA-256 `ac52bfa3ea7e77cf522a16f7b0c217c1bf836d4d7fa962bf604314276e91c6fa`; artifact ZIP SHA-256 `42b40b3d6e1ee17b0485a22a0e9233f99d915edc953f40d18303f6ef1d93a024`.
- Fixed-candidate WF: four folds of 7,200 returns each; 28,800 aggregate WF returns; 0/17 passed.
- Top WF scores: RSI14 42.71 (-4.9881%, 52 trades, 1/3 regimes); SMA200 27.06 (-17.1323%); ROC120 24.43 (-22.4043%); ROC60 19.87 (-24.9181%); Bollinger 19.65 (-22.9339%). All 17 are negative at 2x and 3x.

| Rank | Candidate | Score | WF 1x | DD | PF | Sharpe | Trades | WF 2x | WF 3x | Positive folds | Regimes covered |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | RSI14 | 42.71 | -4.9881% | 5.1999% | 0.4271 | -1.8534 | 52 | -8.6243% | -12.1225% | 0/4 | 1/3 |
| 2 | SMA200 | 27.06 | -17.1323% | 26.5845% | 0.9708 | -0.6544 | 503 | -43.1860% | -61.0539% | 1/4 | 2/3 |
| 3 | ROC120 | 24.43 | -22.4043% | 29.5473% | 0.9553 | -0.9492 | 562 | -49.1045% | -66.6226% | 1/4 | 2/3 |
| 4 | ROC60 | 19.87 | -24.9181% | 30.0392% | 0.9450 | -1.1347 | 668 | -54.5189% | -72.4548% | 1/4 | 2/3 |
| 5 | Bollinger | 19.65 | -22.9339% | 23.2782% | 0.4117 | -3.9263 | 297 | -38.3306% | -50.6554% | 0/4 | 2/3 |
| 6 | Z-Score20 | 16.36 | -32.3156% | 32.3574% | 0.5014 | -4.7297 | 504 | -53.6304% | -68.2374% | 0/4 | 2/3 |
| 7 | Volatility Squeeze | 15.97 | -34.4332% | 35.1355% | 0.4028 | -5.5870 | 555 | -56.7678% | -71.4989% | 0/4 | 3/3 |
| 8 | Donchian55/20 | 15.73 | -32.8945% | 33.6314% | 0.4822 | -4.6052 | 555 | -55.7532% | -70.8300% | 0/4 | 3/3 |
| 9 | RSI2 | 15.34 | -40.9220% | 41.0810% | 0.4159 | -5.9103 | 698 | -65.0100% | -79.2806% | 0/4 | 2/3 |
| 10 | Volume Breakout | 14.62 | -40.2385% | 40.7338% | 0.4745 | -5.1888 | 731 | -65.4709% | -80.0538% | 0/4 | 3/3 |
| 11 | EMA12/26 | 14.33 | -49.3810% | 52.4316% | 0.8794 | -2.6954 | 1136 | -78.4264% | -90.8083% | 0/4 | 3/3 |
| 12 | ATR Channel | 13.95 | -47.5716% | 48.3791% | 0.4644 | -6.0187 | 906 | -73.4358% | -86.5440% | 0/4 | 3/3 |
| 13 | ROC20 | 13.94 | -45.4083% | 48.6936% | 0.8670 | -2.6669 | 1060 | -75.3584% | -88.8806% | 0/4 | 2/3 |
| 14 | SMA20/50 | 13.92 | -51.0114% | 54.4801% | 0.8325 | -3.2993 | 1074 | -78.1186% | -90.2294% | 0/4 | 3/3 |
| 15 | Donchian20/10 | 12.90 | -52.9174% | 53.6426% | 0.4505 | -6.6854 | 1009 | -77.9188% | -89.6471% | 0/4 | 3/3 |
| 16 | OBV | 12.79 | -61.7577% | 64.0866% | 0.8206 | -3.9686 | 1505 | -87.6389% | -96.0062% | 0/4 | 3/3 |
| 17 | Stochastic | 11.58 | -76.1655% | 76.2606% | 0.2602 | -12.4834 | 1869 | -94.1374% | -98.5587% | 0/4 | 3/3 |

**Critical protocol caveat**
- The 9,000/10,799 Coinbase and 18,000/21,599 Bitstamp overlap figures above describe the superseded four-fold 55%-to-95% selector only. They must not be reused as the overlap count for the later three-fold selector.
- The composite score above uses fixed-candidate walk-forward results only; fixed 70/30 OOS metrics remain separate diagnostics and are not double-counted.
- The three-fold selector was subsequently capped at 55%-to-85% (F33). Because the older fixed 70/30 OOS reports cover 70%-to-100%, the three-fold test still overlaps half of those fixed-OOS returns, and the trailing 15% is not a pristine holdout. See F36 below. A genuinely untouched final holdout must be collected prospectively after the candidate rules and protocol are frozen.

### F27 — Slow Momentum run #24 artifact independently verified (2026-11-20)

- [Slow Momentum #24](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44592930502), successful push-triggered run on `632929b296daf7bf7a923c14875774fc29b97b81`.
- [Artifact](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44592930502/artifacts/14564311691); ZIP SHA-256 `6fc2b8e193863cc80ec37aa12690a84c2c88e597b009b137302bf77ca79d3cd5`.
- Recomputed daily dataset SHA-256 `aa1003c9bdd6d8addb3c05fc9d27990f5dda4c9fff985b2ff685d12dde716f35`; 36,000 hourly source bars, 1,499 daily bars, 13 imputed hourly bars; 450 daily OOS bars.
- OOS 1x returns: 56d -2.8041% (15 trades, DD 7.5232%, PF 0.6375), 84d -7.9504% (7 trades, DD 10.2742%, PF 0.0211), 112d -11.3866% (12 trades, DD 13.8074%, PF 0.0436). All three are negative at 2x and 3x.
- PBO 0.50 across only three declared variants, six partitions, ten splits. Fixed subperiods are not rolling walk-forward; no forward paper evidence exists.
- This resolves the previous “run22 is latest retrievable artifact” note in the report. The report file was updated with the run24 details.

### F28 — XAUUSD numeric input overflow guard validated (2026-11-20)

- `xauusd_broker_data._finite_number` now catches `OverflowError` as well as `TypeError` and `ValueError`, ensuring oversized Python integers fail closed with a clear `ValueError`.
- Added regression coverage for both an oversized broker contract-size input and oversized round-trip lots.
- The Gold Research #18 test step passed these tests; Termux Repository Audit #1776 also passed 592 tests, Python compilation, and `git diff --check`.
- This is parser/accounting validation only. It does not add a broker feed, change contract or cost assumptions, create a ledger, or execute a trade.



### F29 — latest Coinbase/Bitstamp exact-calendar replay (2026-11-20)

- Coinbase reference is now pinned to [run #50](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44631838327), code `3406a98eca240a628dabb760debac4982ab2a904`, dataset SHA-256 `25a2ebdce5893d499759b6d990bbe628ee36e52bf22a04277b79e4f9b1f202d1`.
- [Bitstamp run #31](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44632509631) succeeded and produced [artifact 14582333190](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44632509631/artifacts/14582333190). Artifact ZIP SHA-256: `42b40b3d6e1ee17b0485a22a0e9233f99d915edc953f40d18303f6ef1d93a024`.
- Bitstamp full dataset: 72,000 hourly bars, 2018-09-02 22:00 UTC to 2026-11-19 21:00 UTC, zero duplicates, zero gaps, zero imputed bars; recomputed dataset SHA-256 `ac52bfa3ea7e77cf522a16f7b0c217c1bf836d4d7fa962bf604314276e91c6fa`.
- Exact matched interval: 2025-08-26 22:00 UTC to 2026-11-19 21:00 UTC; 10,801 candles including prior signal and endpoint; 10,799 open-to-open returns. Bitstamp matched-slice SHA-256: `5e764f5a039c0089b68864015b303e1272bd491d24ad8b772e505231d696bb5f`.
- Across the 17 matched candidate cumulative returns: Pearson `0.997018`, Spearman `0.985294`, Kendall `0.955882`; 13/17 ranks identical; mean absolute venue difference 0.4737 percentage points; maximum difference 2.1447 points.
- Matched-window PBO: 0.085714 across 35 CSCV splits, eight partitions, 10,792 observations used, seven newest observations trimmed to form equal partitions. This remains a selection diagnostic only.
- All 17 matched-window candidates were negative at 1x, 2x, and 3x. Best RSI14 returned -1.3633% on Coinbase and -1.3451% on Bitstamp (11 closed trades on each); matched 25%-allocation buy-and-hold returned -11.8554% and -11.8744%, respectively. A less-negative strategy is not a profitable strategy.
- The full-history fixed-candidate WF ranking remains 0/17 passed on both venues. The exact-calendar comparison confirms high cross-venue rank stability, not profitability.

### F30 — transient GC=F OHLC failure resolved by a fresh valid Yahoo response (2026-11-20)

- [Gold Research #18](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44632921334) passed its parser/strategy/shadow tests but the historical evaluation stopped on an impossible Yahoo `GC=F` OHLC relationship; the artifact-upload step was skipped.
- The parser was kept fail-closed. No malformed bar was repaired, silently skipped, or used in a backtest.
- [Gold Research #19](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44633217180) then fetched a refreshed Yahoo response, passed all research steps, and uploaded a verified artifact. This indicates the earlier bad bar was transient in the public response; it does not justify weakening OHLC validation.
- No broker Bid/Ask XAUUSD history is present. GC=F remains a continuous COMEX futures reference, not spot XAUUSD or broker execution evidence.

### F31 — malformed GC=F bar diagnostic context validated

- `gold_market_data.parse_yahoo_chart` now includes the offending array index, UTC timestamp, and OHLC values in its impossible-OHLC exception.
- The regression test asserts that context. Gold Research #19 passed the parser tests and the refreshed historical evaluation; no malformed row was encountered in that run.
- The repository audit #1777 passed 592 tests, all tracked Python compilation, and `git diff --check`.


### F32 — GC=F Gold Research #19 artifact verified (2026-11-20)

- Workflow: [Gold Research #19](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44633217180) — success; [artifact 14581863835](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44633217180/artifacts/14581863835).
- Artifact ZIP SHA-256: `0c478787ebb487b99adaab8456266ea7d4333d26ba0dde7fb3b5401b931f5194`.
- Recomputed dataset SHA-256: `af462b0f734e5ca6508103ad4ccc06127833a2feb0ed87174f9b5e62b0f4c88e`; 2,514 daily candles; 2016-11-21 05:00 UTC to 2026-11-18 05:00 UTC.
- Three chronological non-overlapping OOS folds over the final 45%; each fold starts from $1,000; 260 warm-up bars. Signals use completed daily close and execute at next daily open. 25% maximum allocation, 2% stop, 4% target, no leverage.
- Per-side cost assumptions are `1x=[0.05% fee, 0.05% slippage]`, `2x=[0.10%, 0.10%]`, `3x=[0.15%, 0.15%]`. These are fixed sensitivity proxies, not broker quotes; spread, swap/financing, broker markup, impact, and exact session/holiday differences remain unmodelled.

| Fold | Candidate | 1x return | 2x return | 3x return | Max DD 1x | Trades | PF 1x | Matched 25% buy/hold 1x |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | EMA50/EMA200 | +0.2327% | -0.0926% | -0.4165% | 1.6428% | 6 | 0.7763 | +1.8479% |
| 1 | EMA50/EMA200 + ATR90 filter | +1.1960% | +0.8286% | +0.4630% | 1.6428% | 7 | 1.5594 | +1.8479% |
| 2 | EMA50/EMA200 | +0.9610% | +0.9221% | +0.8832% | 0.5356% | 1 | — | +16.3894% |
| 2 | EMA50/EMA200 + ATR90 filter | +3.3208% | +3.0204% | +2.7211% | 1.3738% | 7 | 4.7491 | +16.3894% |
| 3 | EMA50/EMA200 | -1.6801% | -1.8498% | -2.0192% | 2.1584% | 4 | 0.0465 | +3.1376% |
| 3 | EMA50/EMA200 + ATR90 filter | +0.0987% | -0.2634% | -0.6239% | 2.2564% | 9 | 1.0343 | +3.1376% |

- The ATR90-filtered candidate had 23 closed trades across the three separate folds and remained below the matched buy-and-hold benchmark in every fold; its third fold turned negative at 2x and 3x.
- The unfiltered EMA50/EMA200 candidate had 11 closed trades and also underperformed the benchmark in all three folds.
- Fold returns are not compounded together because each fold is an independent $1,000 reset. No candidate was promoted; these results are historical GC=F research only.
- The report records `live_orders=false`, `paper_ledgers_read_or_written=false`, and `promotion_status=NO_CANDIDATE_PROMOTED`.

## F33 — three-fold walk-forward cap, ranking alignment, and exact Coinbase/Bitstamp replay (2026-11-20)

This refresh replaces the four-fold walk-forward selector that consumed 95% of the historical series with a capped three-fold selector: 55% initial training plus three contiguous 10% OOS folds. The final 15% is excluded from this walk-forward selector. **It is not a pristine holdout**: the older 70/30 historical OOS reports already exposed this same interval. A genuinely untouched final holdout still requires future data collected after this research freeze.

### Protocol implementation and regression

- Commit f4837c68d131380dd59fe323e63d4dd0eec53e50 added optional validated max_folds, unused_tail_start_index, unused_tail_bars, unused_tail_fraction, and an explicit tail-scope warning to rolling_walk_forward.py.
- The Coinbase and Bitstamp research workflows now request three folds and report the unused tail explicitly.
- The first three-fold artifacts, Coinbase #51 and Bitstamp #32, revealed an integration defect: the fixed-candidate ranking helper still defaulted to four required folds, so all 17 candidates were excluded as INSUFFICIENT_WALK_FORWARD_FOLDS. That was a protocol/configuration mismatch, not a candidate performance result.
- Commit 482836838966eb8a70a8c218c3446df2a6358f79 passes the actual walk-forward fold count to the ranking helper and adds regression tests for three-fold ranking. Coinbase #52 and Bitstamp #33 then returned all 17 ranked candidates, zero excluded, zero passing.
- Commit 55219b79f0a7b323d9d8d5da24c5a1e749a12928 pins the Bitstamp exact-calendar replay to the newer Coinbase #52 dataset and its exact timestamps. Bitstamp #34 verifies that pin and recomputes the matched replay.

### Coinbase #52 — latest 17-candidate historical OOS and three-fold WF

- Workflow: [Coinbase Multi-Strategy #52](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635394233)
- Artifact: [whj-multi-strategy-research-52](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635394233/artifacts/14583730899)
- Artifact ZIP SHA-256: d7cc43c55f2bad5086af9ff50107fb148bd10d65c136d2808626c33bed0d508a; recomputed after download and matched the GitHub artifact digest.
- Code commit: 482836838966eb8a70a8c218c3446df2a6358f79.
- Source: public Coinbase BTC-USD spot, 36,000 hourly candles, 2022-10-11 23:00 UTC to 2026-11-19 22:00 UTC; 13 hourly observations are explicitly imputed.
- Canonical dataset SHA-256: a40e6e7271c87e78367cce77f527bd5ffc8d8b39780fc6c212e1954eea42bf90; independently recomputed from the decompressed snapshot and matched the report.
- Fixed 70/30 OOS: 10,799 open-to-open returns. All 17 V1 proxies lose at 1x, 2x, and 3x costs. Best by 1x net return is RSI14 at -1.36%, with only 11 closed trades, 1.41% drawdown, periodic PF 0.350, and Sharpe -1.888.
- Three-fold WF: 19,800 initial training bars plus three 3,600-bar OOS folds; 5,399 trailing bars (15.0%) excluded from this selector only. The adaptive selector chooses SMA200 in all three folds and returns -22.23% at 1x versus -4.56% matched buy-and-hold; -33.94% at 2x and -43.89% at 3x. Aggregate Max DD 25.39%, periodic PF 0.88, Sharpe -2.75, 217 closed trades.
- Fixed-candidate WF ranking: all 17 ranked, none excluded, 0/17 pass. The top relative score is RSI14, but its fixed-WF return is -1.34%, with 13 trades, PF 0.405, Sharpe -1.742, one positive fold out of three, and zero regime coverage under the 30-active-bar rule.

### Bitstamp #34 — independent venue and exact matched calendar

- Workflow: [Bitstamp Independent Research #34](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635718327)
- Artifact: [whj-bitstamp-17-strategy-research-34](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635718327/artifacts/14583636569)
- Artifact ZIP SHA-256: fc251b5f64986d30446ba36bd7be6f8bc42723e0072f10a8f3eadd2ddd95a769; recomputed after download and matched the GitHub artifact digest.
- Code commit: 55219b79f0a7b323d9d8d5da24c5a1e749a12928.
- Source: public Bitstamp BTCUSD spot, 72,000 hourly candles, 2018-09-02 23:00 UTC to 2026-11-19 22:00 UTC; zero duplicates, zero gaps, zero imputed candles.
- Canonical dataset SHA-256: 0196ef6c6d52760c704eebfa3954842e36aa248d03df707e2932f854f304ec1c; independently recomputed and matched the report's data-quality manifest.
- Full-history 70/30 OOS: 21,599 open-to-open returns. Best by 1x net return is RSI14 at -3.38%, versus +2.31% matched buy-and-hold; 37 trades, DD 3.43%, PF 0.452, Sharpe -1.895. All 17 lose under 2x/3x costs.
- Three-fold WF: 39,600 initial training bars plus three 7,200-bar OOS folds; 10,799 trailing bars (15.0%) excluded from this selector only. Adaptive selector return -4.157% at 1x versus +61.685% matched buy-and-hold; -27.828% at 2x and -45.659% at 3x. Max DD 14.891%, PF 0.993, Sharpe -0.154, 378 closed trades.
- Fixed-candidate WF ranking: all 17 ranked, none excluded, 0/17 pass. RSI14 is the top relative score but still returns -3.812%, with 44 trades, PF 0.457, Sharpe -1.776, zero positive folds, and only one covered regime.

### Exact same-calendar Coinbase #52 / Bitstamp #34 replay

The Bitstamp replay now uses the exact Coinbase #52 OOS window and immutable reference:

- Coinbase run ID: 44635394233; code commit 482836838966eb8a70a8c218c3446df2a6358f79.
- Coinbase dataset SHA-256: a40e6e7271c87e78367cce77f527bd5ffc8d8b39780fc6c212e1954eea42bf90.
- First OOS open: 2025-08-26T23:00:00+00:00; final candle: 2026-11-19T22:00:00+00:00; exactly 10,799 open-to-open returns.
- Bitstamp matched-slice SHA-256: 0f25af4eeb8fa155ea75b0fdc65b52aa28b416b556a6e6038fde90e886f19d0d.
- Cross-venue candidate-return correlation across all 17 proxies: Pearson 0.997020, Spearman 0.985294, Kendall 0.955882; 13/17 candidates have exactly the same rank; mean absolute venue difference 0.4734 percentage points, maximum 2.1447 pp.
- All 17 candidates lose on both venues over this exact calendar at 1x, 2x, and 3x. The best relative candidate remains RSI14: Coinbase -1.36%, Bitstamp -1.3451%, with only 11 closed trades on each series. The matched-window Bitstamp ranking has 17 candidates, PBO 0.085714 over 35 CSCV splits; this is diagnostic only, not a future-profit probability.

### CI verification for this refresh

- [Termux Repository Audit #1782](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635718344): **594 tests passed in 8.176 seconds**, tracked Python compilation passed, and git diff --check passed.
- [Coinbase #52](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635394233): 12 ranking tests passed; research evaluation and artifact upload succeeded.
- [Bitstamp #34](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44635718327): 79 tests passed across nine groups; isolated module compilation, 17-candidate evaluation, and artifact upload succeeded.
- No strategy is promoted. All results are historical; no forward paper-trading evidence is added by these runs. Candidate definitions remain v1_boolean_long_flat_state_proxy; F14 canonical entry/exit semantics remain open. Costs still omit venue-specific bid/ask spread, depth, impact, latency, and tick-level execution.

**Decision: no Bitcoin candidate qualified.** The new three-fold selector makes the trailing 15% unavailable to its adaptive selection, but historical exposure means a truly untouched final holdout must be gathered prospectively after this freeze.


## F34 — direct slow-momentum signal helper accepted non-positive prices (low/medium)

`momentum_signals()` is a public helper used by the isolated evaluator and can also be called directly. Its input check rejected booleans and non-finite numbers, but it still accepted zero or negative finite values. The higher-level evaluator and periodic-return helper already require positive prices, so direct calls had a weaker input contract.

**Research-branch correction:** `momentum_signals()` now rejects any non-finite or non-positive close before building signals. Regression coverage checks both zero and negative prices.

This is validation-only: all valid positive-price signal outputs, lookbacks, execution timing, fees, allocation, and historical performance calculations are unchanged. The isolated slow-momentum workflow path filter includes both the source and test file, so the branch push should request a fresh isolated run. The latest available historical artifact before this change is run #22; no post-F34 performance result is claimed until a new artifact is retrieved and checked.


## F35 — post-F34 isolated slow-momentum run #26 independently verified (2026-11-21)

- [Workflow run #26](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44792072224) completed successfully on code commit `d17474580190ab587ae5f675940a8eaeac625b9d`; its single job completed evaluation and artifact upload successfully.
- [Artifact 14657465785](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44792072224/artifacts/14657465785), `whj-isolated-slow-momentum-26`, is 59,033 bytes. Downloaded ZIP SHA-256 `5d9fac2ddcfb0f833a22bfb8560e4c9e3270787715c159264aa8ce3a536b0a63` was recomputed and matched GitHub's artifact digest.
- The decompressed canonical daily snapshot SHA-256 was independently recomputed as `d078cc223c281d1bb91a8a9f6139f46a33271ac835864e3b07605ae3bda600ee`, matching the JSON report and each of the three trial manifests.
- Dataset: Coinbase public BTC-USD hourly spot aggregated to 1,499 UTC daily bars from 2022-10-13 through 2026-11-19; 36,000 hourly source bars; 13 hourly observations explicitly imputed; 450 daily OOS bars after the 70/30 chronological split.
- Normal-cost OOS: 56d -2.6896% (DD 7.5257%, closed-trade PF 0.6474, 15 trades); 84d -7.8404% (DD 10.2742%, PF 0.0214, 7 trades); 112d -11.6508% (DD 14.1759%, PF 0.0401, 13 trades). Matched 25%-allocation buy-and-hold: -11.1290%.
- Cost stress remained negative for all three: 56d -3.7718% / -4.8403%; 84d -8.3058% / -8.7681%; 112d -12.4832% / -13.3064% at 2x/3x respectively.
- The 56d moving-block bootstrap 95% interval was -15.5019% to +13.7127%; its top winner contributed 89.3424% of gross winning P&L and its top five contributed 100%. The 84d variant had only seven trades and one winner; the 112d variant had 13 trades. CSCV/PBO 0.50 is computed across only these three variants (six partitions, ten splits, 75 observations per partition), and is a narrow selection-bias diagnostic only.
- This post-F34 run supersedes the prior report's “latest artifact is #22/#24” notes. It validates the positive-price input guard under the isolated workflow but does not validate profitability. The three fixed OOS subperiods are not rolling walk-forward; no forward paper evidence exists. No candidate is promoted.

### CI verification for the F35 evidence refresh

- Prior [Termux Repository Audit #1786](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44792078120), on branch head `c7012d5b1afea8ffb724aa14aaaee011f5079d27`: **595 tests passed in 9.090 seconds**, tracked Python compilation passed, and `git diff --check` passed.
- After the F35 report/audit documentation commits, [Termux Repository Audit run #1827](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44832310742) completed successfully on commit `0d0072892c2e2e1f34937f5e36df8ce41089e235`: **595 tests passed in 6.778 seconds**, tracked Python compilation passed, and `git diff --check` passed. The downloaded job log explicitly reports `Ran 595 tests ... OK`.
- Slow Momentum #26 completed successfully, and its report, trial manifest, and dataset snapshot were downloaded and inspected directly.
- The branch head is documentation-only after the F34 source commit; the #26 research job ran against the F34 source commit `d174745...`. No new 17-candidate BTC evaluation was triggered by this documentation-only update.

**Safety and decision:** the slow-momentum workflow uses the isolated historical evaluator and public Coinbase data. Its report states `live_orders=false` and `paper_ledgers_read_or_written=false`. No paper ledger, balance, schedule, risk limit, exchange secret, or order pathway was accessed or changed. No candidate is promoted.


## F36 — exact overlap after the three-fold walk-forward cap (2026-11-21)

A boundary audit of the verified Coinbase #52 and Bitstamp #34 artifacts corrects the overlap interpretation after F33 changed the selector from four folds to three:

- Coinbase #52: the fixed 70/30 OOS stream contains 10,799 open-to-open returns beginning at index 25,200. The three-fold walk-forward test interval spans indices 19,800–30,600; their intersection is 5,400 returns, or **50.0%** of the fixed OOS stream.
- Bitstamp #34: the fixed 70/30 OOS stream contains 21,599 returns beginning at index 50,400. The three-fold walk-forward test interval spans indices 39,600–61,200; their intersection is 10,800 returns, or **50.0%** of the fixed OOS stream.
- The final 15% excluded from the three-fold selector (85%–100%) was nevertheless already exposed by the fixed 70/30 OOS experiment and earlier research. It is therefore an unused selector tail, **not an untouched final holdout**.
- The older 83.3% overlap values remain historically correct for the earlier four-fold selector, but are superseded for current three-fold overlap accounting.

This does not invalidate either historical report; it limits the independence claim. The fixed 70/30 OOS and three-fold walk-forward results are overlapping historical diagnostics, not independent replications. A final holdout must consist of future observations collected only after V1/V2 candidate definitions, parameters, ranking rules, and cost assumptions are frozen. Do not tune on that prospective holdout, and report its sample size and calendar coverage separately.

No code or strategy rule changed for this boundary audit. No candidate is promoted and no paper/live execution is enabled.


## F37 — gap-through-stop cost-path regression and isolated CI (2026-11-21)

The existing OHLC gap regression asserted that a stop gap uses the opening price rather than the stop level, but it used zero fees and zero slippage. A separate intrabar-low test covered costs, but did not exercise the opening-gap branch. Added a deterministic test that covers both together:

- Entry reference open: 100; entry slippage: 0.20%; fee: 0.10% per side.
- Stop: 5% below the slipped entry fill; the next bar opens at 90, below the stop.
- Required gap exit reference: 90 (not the stop level of 95.19).
- Required exit fill after adverse slippage: 89.82.
- Required final net-liquidation equity: $973.6538 from $1,000; close-to-close return: -2.6346%; recorded OHLC-envelope drawdown: 2.7308%. The envelope is larger because the entry candle's $101 high is marked before the next candle gaps through the stop; the prior 2.6346% drawdown expectation incorrectly treated final return as peak-to-trough drawdown.

Added `.github/workflows/ohlc-execution-lab-tests.yml` as a dedicated, isolated regression workflow. It is limited to pushes on this research branch that touch the OHLC simulator, its tests, or the workflow itself, plus manual dispatch. It has read-only contents permission, no schedule, no secrets, no network/data acquisition, and runs only module compilation, the focused OHLC test file, and a whitespace check. The existing regime-EMA workflow targets `regime_ema_ohlc_lab.py` and its tests; it did not provide a focused trigger for `ohlc_execution_lab.py`.

This is regression coverage and CI isolation only. No simulator source, strategy rule, allocation, stop/target parameter, paper balance, ledger, risk limit, or schedule was changed. The new workflow result must be inspected before claiming this added test passed. Spread, depth, market impact, latency, partial fills, and tick-level path reconstruction remain unresolved.

## F38 — direct cost-stress helper now shares evaluator input validation (2026-11-22)

Source review found that `evaluate_cost_stress()` validated fee, slippage, and the cost multiplier, but did not validate the supplied candidate collection or the minimum/quality contract for its price history. In particular, an empty lookback collection returned an empty candidate report, while duplicate lookbacks were silently collapsed by the result dictionary.

The helper now accepts only a list/tuple of lookbacks, normalizes it to a tuple, and calls the same `_validate()` contract used by `evaluate_slow_momentum()` before running stress scenarios. This rejects empty or duplicate candidates, booleans/non-positive lookbacks, invalid prices, and insufficient history consistently.

Regression coverage checks empty, duplicate, boolean, zero, and wrong-container lookbacks; insufficient price history; and a valid list input. This is validation-only: valid candidate calculations, signal timing, fee/slippage multipliers, allocation, and historical results are unchanged.

The slow-momentum isolated workflow path filter already includes both `slow_momentum_lab.py` and `tests/test_slow_momentum_lab.py`, so a branch push touching these files requests a fresh isolated evaluation. The available GitHub connector exposes PR-triggered runs only, not the push-run listing; the post-F38 workflow result and artifact must be retrieved before claiming validation or new performance evidence. No strategy is promoted.

## F39 — malformed nested lookback leaked TypeError from uniqueness check (2026-11-22)

A follow-up review of the shared slow-momentum validator found that it built `set(lookbacks)` before checking that each lookback was an integer. A malformed but iterable value such as `([56],)` therefore raised Python `TypeError` for an unhashable list instead of the documented `ValueError` validation response.

The validator now checks that lookbacks are positive non-boolean integers before checking uniqueness. Regression tests exercise both the main evaluator and the direct cost-stress helper with a nested unhashable value. Valid lookback sets and all strategy calculations remain unchanged.

This is input-contract hardening only. The post-F39 isolated slow-momentum workflow and its artifact remain pending; no new performance result is claimed.


## F39/F40 validation closure — 2026-11-22

### F39 — nested unhashable lookbacks

- The type-before-uniqueness correction is present in `slow_momentum_lab.py`; nested unhashable lookbacks now raise the documented `ValueError` rather than leaking `TypeError`.
- Isolated slow-momentum run [#30](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45058432829) succeeded and uploaded artifact [14767834613](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45058432829/artifacts/14767834613). The later run #32 below supersedes its data/report refresh.

### F40 — main evaluator accepted non-sequence lookback containers until tuple conversion

A final API-contract pass found that `evaluate_slow_momentum()` converted `lookbacks` to a tuple before checking its container type. A scalar integer or `None` therefore raised `TypeError`, unlike `evaluate_cost_stress()`, which already returned the documented `ValueError` for non-list/tuple input.

**Research-only correction:** the main evaluator now checks for a list/tuple before conversion. Regression coverage verifies that integer, `None`, string, and dictionary containers fail with `ValueError`. Valid list/tuple candidates and all valid strategy calculations are unchanged.

Commits:
- [ab5f061 — validate the lookback container](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/ab5f061db361394760296be33ea34918d1e125d1)
- [f27c762 — add invalid-container regression coverage](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/commit/f27c762ce52cb0c2bb714dfdd7d88d2f33890608)

### Latest post-F40 evidence

- [Termux Repository Audit #2276](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926931), commit `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`: **597 tests passed in 6.507 seconds** under Python 3.13.18; tracked Python compilation and `git diff --check` passed. The log explicitly shows `test_validation_rejects_bad_prices_and_parameters ... ok`.
- [Isolated Slow Momentum #32](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886) completed successfully and uploaded artifact [14776180050](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886/artifacts/14776180050). Its ZIP SHA-256 was independently recomputed as `4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8`; the decompressed 1,499-row daily snapshot SHA-256 `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6` matched the report and all three manifest entries.
- Latest 56/84/112-day OOS returns were -2.0545%/-7.2307%/-11.0823%; 2x costs -3.1452%/-7.7005%/-11.9214%; 3x costs -4.2220%/-8.1672%/-12.7512%. Closed trades were 15/7/13, PF 0.7126/0.0948/0.0423, and max close-to-close DD 7.3557%/10.2742%/14.2412%. The 56-day bootstrap interval remains wide (-14.8577% to +15.2223%) and its top five winners contribute 100% of gross winning P&L.
- PBO 0.40 covers only the three declared lookbacks on this 30% OOS return stream; it is not a global trial census or future-profit probability. The 30-trade screening gate is not met by any variant. No candidate is promoted, and the artifact confirms no paper ledger access or live orders.

The latest test and isolated research workflows validate the input-contract correction and reproduce the same data hash; they do not convert the historical OOS result into rolling walk-forward or forward paper evidence.


## F41 — current main-branch paper telemetry is separate from the 17-candidate historical evaluation (2026-11-22)

Read-only review of the current main-branch scheduled outputs distinguishes existing paper telemetry from the research-branch backtests:

### Shared multi-asset paper snapshot

- [WHJ Shared $100 Multi-Asset Paper Engine #63](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45074791112) completed successfully on main. Artifact [14774073543](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45074791112/artifacts/14774073543), `whj-shared-100usd-paper-63`, ZIP SHA-256 independently matched: `9065811f8c4bd2595c98bda6f5e37c3671cc66e3da49e0840297eb509577fbb0`.
- Only `state/multi_asset_paper_report.json` and `dual_portfolio.json` were read. The artifact also contains `state/shared_paper_100usd.json`; that ledger file was deliberately not opened, copied, or changed.
- The report is `PAPER_ONLY`, `live_trading_enabled=false`, `orders_submitted=false`; initial cash $100, cash $50.4286, marked equity $100.7102, P&L +$0.7102, 55 closed trades, 25 open positions, 63 markets scanned, 530 processed closed candles, zero report errors, and zero markets seeded during this run.
- The shared engine contains eight strategy families, not the 17 isolated V1 candidate proxies. Its diagnostics are mostly signal/block counts (many entries blocked by `MIN_TRADE_OR_INSUFFICIENT_CASH`); the snapshot is not a 17-candidate forward ranking and does not establish per-strategy profitability.
- BTC sleeve summary: $100 initial equity, $99.9511 marked equity (-0.0489%), 13 closed trades, one open position, 7,200 hourly candles (7,195 observed and 5 imputed; 0.0694%), feed marked healthy. This is a small forward-paper sample and is not the same protocol or candidate universe as Coinbase #52/Bitstamp #34 historical OOS.
- Gold sleeve summary: labelled XAU/USD spot, but $0 initial equity, $0 P&L, zero closed trades, no independent ledger, no entry event, and null bid/ask fields. Its reference price came from Gold-API spot plus goldprice.dev daily bars; the quote timestamp was 20.4 seconds later than the report's run clock (negative reported quote age), which requires clock/quote-age validation before using it for execution research. This is not broker Bid/Ask forward evidence.

### Isolated ADX forward-paper gate

- [WHJ Isolated ADX Forward Paper #276](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45077231290) ended with workflow conclusion `success`, but its job log reports: “No ADX ledger cache yet; waiting for the one-time manual bootstrap.”
- Restore completed; the explicit refusal-to-reseed guard completed; safety tests, forward evaluation, ledger save, summary, and artifact upload were skipped. There is no artifact and no new ADX forward sample.
- No bootstrap was attempted: creating/seeding the missing ledger is prohibited by the current research-session safety instructions.

These snapshots are observational only. No paper ledger, balance, risk limit, schedule, or account state was modified during this audit. Do not combine the shared multi-asset snapshot with the isolated 17-candidate historical ranking, and do not promote a BTC or gold candidate from these small/incomplete forward samples.


## F42 — refreshed main paper telemetry and isolated ADX cache gate (2026-11-23)

Read-only review of the latest main-branch paper workflow and the scheduled isolated ADX forward-paper workflow:

### Shared $100 paper engine run #76

- [Run #76](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45236304416) completed successfully on main commit `546710cc5d28301b5a811eafa16345756fe576ac` (scheduled 2026-11-23 18:14 UTC).
- Artifact [14850096852](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45236304416/artifacts/14850096852), `whj-shared-100usd-paper-76`, is 502,059 bytes. Recomputed ZIP SHA-256 `235239a794cb2fd6cdf2372742450389c8443606d68e1926b32011a4a3e5d187` matches GitHub's artifact digest.
- Only `state/multi_asset_paper_report.json` and `dual_portfolio.json` were extracted/read. The archive also contains `state/shared_paper_100usd.json`; that ledger was deliberately not opened, copied, or changed.
- The report states `mode=PAPER_ONLY`, `live_trading_enabled=false`, and `orders_submitted=false`. It records $100 initial cash, $50.8386 cash, $101.2341 equity, +$1.2341 P&L, 116 closed trades, 25 open positions, 65 markets, 890 processed closed candles, zero market errors, and no seeded markets.
- BTC sleeve: $100 initial equity, $99.9511 equity (-$0.0489 / -0.0489%), 13 closed trades, one open position, and a healthy Coinbase hourly feed. The 7,200-candle window contains 7,195 observed and five imputed bars (0.0694%).
- Gold remains a zero-capital/zero-trade shared-wallet research sleeve with no independent ledger. Its public spot quote has timestamp `2026-11-23T18:15:12Z`, reported quote age `-13.3` seconds, and no bid/ask fields. This is not broker execution evidence; timestamp/clock validation and executable bid/ask data remain prerequisites for any execution-quality research.
- The eight-family shared-wallet telemetry is not the same universe or protocol as the 17 isolated historical BTC candidate proxies. Its aggregate positive P&L must not be used to rank or promote those 17 candidates.

### Isolated ADX forward-paper run #289

- [Run #289](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45238428902) completed with workflow conclusion `success` on main commit `58429cc12d94655f6c29d0b560810fda191e3892`.
- The job log reports a cache miss for `whj-adx-forward-v1` and explicitly says: `No ADX ledger cache yet; waiting for the one-time manual bootstrap.`
- The explicit refuse-to-reseed guard completed. ADX safety tests, forward evaluation, ledger save, summary, and artifact upload were all skipped. The run has no artifacts and contributes no new forward-paper sample.
- No bootstrap was attempted. Creating or seeding the missing ledger is outside this research review and remains prohibited by the session's preservation requirements.

### Branch/PR context

- After the F42 evidence refresh, PR #122 remains open, draft, unmerged, and not mergeable. Its current head is `a9d5afc979b74c18f75ae4e2d92d6a436b88a5a8`; current main is `58429cc12d94655f6c29d0b560810fda191e3892`.
- Current main-versus-research comparison is diverged: research is 345 commits ahead and 698 behind, with merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Do not rebase, merge, or replace portfolio state as part of this audit.
- This section is a documentation-only evidence refresh. No ledger file was opened or modified; no paper balance, risk limit, schedule, credential, or order pathway was changed. No strategy is promoted.


## F43 — PR workflow overlap with the active shared paper engine (2026-11-23)

A read-only workflow comparison identifies an operational conflict that must be resolved before PR #122 can be considered for merge:

### Existing main-branch engine

- Main's `.github/workflows/whj-100usd-multi-asset-paper.yml` is scheduled at minute 17 of every hour.
- It restores and saves the existing shared simulated $100 wallet cache, runs `multi_asset_paper_runner.py`, uploads the report and portfolio snapshot, and assembles/deploys the paper dashboard through GitHub Pages.
- Its paper-engine job has `contents: read`; its separate deploy job has Pages write and OIDC permissions. Its Pages concurrency group is `pages` with `cancel-in-progress: false`.
- The latest inspected run was #76 (F42), which completed successfully. Its artifact is the current run evidence; the tracked `dual_portfolio.json` is committed separately and can lag the artifact snapshot.

### Additional workflows proposed by PR #122

- `.github/workflows/btc-10usd-paper.yml` also schedules at minute 17 every hour. It restores a separate `state/btc_10usd_rsi14_mean_reversion.json` cache, runs `btc_paper_runner.py`, saves that independent ledger, commits `dual_portfolio.json` back to `main`, and deploys another Pages dashboard. It requests `contents: write`, `pages: write`, and `id-token: write`.
- `.github/workflows/deploy-dashboard-pages.yml` adds another Pages deployment from the research branch on pushes to `index.html`, `dual_portfolio_dashboard.html`, `dual_portfolio.json`, or the workflow itself. It requests Pages write and OIDC permissions and uses the same `pages` concurrency group with `cancel-in-progress: true`.
- The latest 100 research-branch workflow runs returned no run named for this new dashboard workflow. The connector did not expose a workflow-specific run-history endpoint, so older run history was not exhaustively checked; no claim is made that this Pages workflow has or has not deployed previously.

### Merge blocker

The PR's `dual_portfolio.json` still defines separate $10 BTC and $10 Gold sleeves as `CONFIGURED_NOT_ACTIVE` / `BLOCKED_PENDING_VALIDATED_XAUUSD_FEED`. Main instead has a $100 shared BTC wallet, with Gold configured as a zero-capital shared-wallet market and no independent ledger. The two snapshots and account models are not interchangeable.

Merging the PR unchanged would add a second hourly BTC paper engine at the same scheduled minute, introduce a separate persistent ledger and automatic main-branch portfolio commits, and add competing Pages deployment definitions alongside the active shared-wallet dashboard. This is an operational architecture conflict, not a strategy-performance question.

**Required before any future merge review:** choose one authoritative paper-wallet architecture; remove or redesign the duplicate schedule, ledger persistence, snapshot writer, and Pages deployment; document migration without resetting or replacing existing state; then run a fresh full CI and inspect the exact deployment/workflow permissions. This review makes no such operational changes.

This finding is documentation-only. No workflow was dispatched, no paper ledger was opened or modified, no balance or schedule was changed, and no Pages deployment was initiated. PR #122 remains draft and unmerged; no strategy is promoted.


## F44 — Sortino risk metric and latest Coinbase/Bitstamp evidence (2026-11-24)

### Risk-metric and report correction

- The common BTC evaluator now reports downside deviation and an annualized Sortino ratio using a zero minimum-acceptable-return threshold: `sqrt(mean(min(return, 0)^2))` over all OOS bars, annualized with `sqrt(bars_per_year)`.
- A positive-mean series with zero downside is serialized as `"infinite"`; a flat series reports `null`. This avoids non-standard JSON infinity values.
- Fixed-candidate walk-forward scoring now averages the Sharpe, Sortino, and periodic profit-factor sub-scores in its risk-adjusted component. Positive Sortino is also a screening requirement. The method identifier is `FIXED_CANDIDATE_WALK_FORWARD_EVIDENCE_SCORE_V2_SORTINO`.
- Coinbase and Bitstamp Markdown reports now expose Sortino in the 17-candidate OOS and fixed-candidate walk-forward tables. Regression tests cover mixed/positive/flat returns, ranking sensitivity, walk-forward propagation, and Bitstamp report rendering.

### Coinbase 17-candidate refresh — run #62

- [Isolated multi-strategy run #62](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280464657) completed successfully on commit `a60685becdc5b7693fa461ee17b8bafea3e04f06`.
- Artifact [14869271782](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280464657/artifacts/14869271782), ZIP SHA-256 `721c71865c2e76f830db5867d4a4d62dc06ff1c7a70868ac0f1a7c9a5246760f`, independently matched GitHub's artifact digest.
- Coinbase public BTC-USD hourly snapshot: 36,000 rows, 2022-10-15 22:00 UTC through 2026-11-23 21:00 UTC; 13 explicitly flagged/imputed hourly candles; 10,800 OOS candles and 10,799 open-to-open returns. Dataset SHA-256 `f3f4f857e54a402c98b03cf971f1a1aa00223c6912e0ea793bd6d31c30c554f9` matched the decompressed snapshot. Timestamps are strictly increasing at one-hour intervals.
- All 17 candidates remain negative at 1x, 2x, and 3x. The least-negative OOS candidate is RSI14: -1.363% net, 1.411% DD, Sharpe -1.888, Sortino -2.069, PF 0.350, 11 closed trades; 2x -2.174%, 3x -2.979%. Matched 25% buy-and-hold is -11.501% at 1x. RSI14 is not eligible: its risk metrics are negative and its trade count is far below the 30-trade screen.
- Three-fold expanding-window walk-forward: 19,800 initial training bars, three contiguous 3,600-bar tests, 10,800 aggregate OOS bars, and 5,399 trailing bars excluded from this selector (not an untouched holdout). Adaptive selected strategy: -23.584% at 1x versus -6.904% matched buy-and-hold; -35.092% at 2x and -44.870% at 3x; 25.387% DD, Sharpe -2.966, Sortino -3.984, 217 closed trades.
- Fixed-candidate ranking evaluated all 17 and passed 0/17. CSCV/PBO is 0.085714 across 17 trials and 35 splits, using 10,792 of 10,799 observations and trimming seven newest observations to form equal partitions; it is a selection-bias diagnostic, not a future-profit probability. OOS regime counts: 4,828 bearish, 3,699 bullish, 2,272 sideways/transition.

### Independent Bitstamp 17-candidate run #41

- [Bitstamp run #41](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280464513) completed successfully on the same source commit. Artifact [14867739214](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280464513/artifacts/14867739214), ZIP SHA-256 `ab8169864827dd60ec0fefc5df1d84e195ba350577fb1b6f908bcf4bf480bf3b`, independently matched.
- Bitstamp public BTCUSD hourly snapshot: 72,000 rows, 2018-09-06 22:00 UTC through 2026-11-23 21:00 UTC; zero duplicate timestamps, zero gaps (the loader rejects any gap), zero imputed candles; 21,599 full-history OOS open-to-open returns. Dataset SHA-256 `d3e10765c9a4fccd17a3d90520fe3262b58b159172e809ea7828112e4f378492` matched the decompressed snapshot.
- All 17 candidates were negative at 1x/2x/3x on the full Bitstamp OOS split. RSI14 was least negative: -3.382%, 3.427% DD, Sharpe -1.895, Sortino -2.164, PF 0.452, 37 closed trades; 2x -6.028%, 3x -8.602%. Matched 25% buy-and-hold was +1.226% at 1x, so RSI14 underperformed by about 4.608 pp.
- Bitstamp three-fold walk-forward adaptive result: -7.486% at 1x versus +52.525% matched buy-and-hold; -30.492% at 2x and -47.782% at 3x; 15.417% DD, Sharpe -0.323, Sortino -0.458, 381 trades. Fixed-candidate ranking passed 0/17.
- The #41 exact-calendar overlap still referenced the earlier Coinbase #52 window. On that older matched window, the 17-candidate net-return ranks had Pearson 0.9970, Spearman 0.9853, and Kendall 0.9559 correlation. This is useful venue-series robustness evidence, but the overlap reference was subsequently advanced to the latest Coinbase #62 snapshot.

### Current reference pin and CI state

- The Bitstamp overlap contract is now pinned to Coinbase run #62, code commit `a60685becdc5b7693fa461ee17b8bafea3e04f06`, dataset hash `f3f4f857e54a402c98b03cf971f1a1aa00223c6912e0ea793bd6d31c30c554f9`, first OOS open `2025-08-30T22:00:00+00:00`, last candle `2026-11-23T21:00:00+00:00`, and 10,799 returns.
- The first two reference-pin reruns (#45/#46) failed because one additional immutable-provenance test still expected Coinbase #52. Both stale test pins were updated to #62. The final rerun #47 completed successfully and its artifact and refreshed exact-calendar overlap were verified directly; see F45.
- [Termux Repository Audit #2301](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45281368946) passed 599 tests in 8.116 seconds on Python 3.13.18; tracked Python `py_compile` and `git diff --check` passed.

### Separate slow-momentum and gold status

- [Slow Momentum #32](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886) remains the latest completed slow-momentum report; artifact [14776180050](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886/artifacts/14776180050) was verified previously. Its 56/84/112-day variants returned -2.0545%/-7.2307%/-11.0823% at 1x, with 15/7/13 trades and no candidate meeting the 30-trade gate. The workflow is manual/push-triggered, not scheduled.
- [GC=F Gold Research #19](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44633217180) artifact [14581863835](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/44633217180/artifacts/14581863835) was re-downloaded and verified. It contains 2,514 daily Yahoo GC=F futures-reference bars (2016-11-21 through 2026-11-18), not spot XAUUSD. The EMA50/EMA200 + prior-180-bar ATR90 filter returned +1.1960%, +3.3208%, and +0.0987% in the three 1x folds versus +1.8479%, +16.3894%, and +3.1376% matched buy-and-hold; 23 total trades is below the 30-trade gate. At 3x, fold 3 returned -0.6239%.
- `xauusd_broker_data.py` and its tests provide a separate Bid/Ask, contract-size, session/DST, commission, slippage, and swap data contract. No real broker XAUUSD Bid/Ask history or verified broker cost schedule is present, so there is still no defensible XAUUSD spot backtest. Do not substitute GC=F or generic BTC cost assumptions for it.

No strategy was promoted. No live order path, paper balance, ledger, risk limit, schedule, credential, Telegram channel, or deployment was accessed or changed during this evidence refresh.


## F45 — refreshed exact-calendar Bitstamp replication against Coinbase #62 (2026-11-24)

- [Bitstamp run #47](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45281368923) completed successfully on commit `7e45cc1f0634538a5c120ae1a8e5255c571199fd`. It passed the Bitstamp report/regime tests (10), shared 17-candidate signal/evaluator/runner tests (11), fixed-candidate walk-forward ranking tests (13), and module compilation before the historical evaluation.
- Artifact [14869976306](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45281368923/artifacts/14869976306), `whj-bitstamp-17-strategy-research-47`, SHA-256 `beb971c0f8e9bfe3e1da6805f69f80e96e60e8f408fddf3297c727fb8dcfc2db`, independently matched the GitHub artifact digest.
- The full Bitstamp dataset remains 72,000 hourly bars with zero duplicates, zero gaps, and zero imputed bars; decompressed data hash `d3e10765c9a4fccd17a3d90520fe3262b58b159172e809ea7828112e4f378492` was reverified. Full 70/30 OOS remains 21,599 returns; all 17 candidates are negative at 1x/2x/3x and the fixed-candidate walk-forward gate remains 0/17.
- The exact matched window now uses Coinbase run #62, not the stale #52 reference: 10,799 open-to-open returns from 2025-08-30 22:00 UTC through 2026-11-23 21:00 UTC. Bitstamp uses 10,801 candles including the prior signal candle and final endpoint; the matched-slice SHA-256 `9b20610b52cd14c76a0ddc519414ebd79e32febf2e93eaa9ed947907af73186c` was independently recomputed and matched.
- On this same exact calendar and identical 1x cost assumptions, net-return ranking correlations across all 17 proxies are Pearson 0.99648, Spearman 0.99265, and Kendall 0.97059. Every candidate is negative on both venues. RSI14 is least negative: Coinbase -1.3633%, Bitstamp -1.3451%; both have only 11 closed trades on this matched segment, negative Sharpe/Sortino, and PF below 1. This is strong relative venue-series rank consistency, not evidence of profitability.
- The refreshed matched-window PBO diagnostic is 0.057143 across 17 trials and 35 splits (10,792 of 10,799 observations; seven trimmed for equal partitions). It remains a selection-bias diagnostic only. The report's fixed-candidate walk-forward ranking method is V2_SORTINO and passes 0/17.
- The Bitstamp Markdown artifact now contains Sortino columns in all three ranking tables; the JSON includes per-candidate Sortino, and the report still explicitly states research-only/no-promotion. The report cost model is held equal to Coinbase for comparison, not represented as actual Bitstamp fees/spread.
- The previous report-rendering omission is therefore closed, and the exact-calendar reference pin is now current to Coinbase #62. No strategy is promoted.


## F46 — latest Main shared-wallet forward-paper snapshot (read-only, 2026-11-24)

- [Main shared $100 multi-asset paper run #79](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45275907504) completed successfully at 2026-11-23 22:04:27 UTC. Artifact [14866687413](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45275907504/artifacts/14866687413), ZIP SHA-256 `b723a4b797501a8f2a5d622deb07e4f65c9c809bcbfc8d04e8177342c0d9d56e`, was re-downloaded and verified.
- Only `state/multi_asset_paper_report.json` and `dual_portfolio.json` summary fields were inspected. The 19 MB `state/shared_paper_100usd.json` ledger was not opened. Report says `PAPER_ONLY`, `live_trading_enabled=false`, and `orders_submitted=false`.
- Shared wallet: $100 initial cash, $100.21958858 equity, $52.24109999 cash, +$0.21958858 PnL, 132 closed trades, 24 open positions, 634 closed candles processed, 63 markets scanned, and 1.8605% drawdown from peak. Daily-loss and drawdown pauses are false; no markets were seeded in this run.
- BTC summary: $100 initial equity, $99.9511 current equity (-$0.0489 / -0.0489%), 13 closed trades, one open position, 7,200 hourly candles with five imputed bars (0.0694%), last price $59,980.35. This is still a very small forward-paper sample for the 17-candidate study; it is a separate shared-wallet strategy mix, not a forward test of all 17 V1 candidates.
- XAUUSD summary: zero initial allocation/equity, zero closed trades, zero independent ledger, and no entry event. Main reports a Gold-API spot quote plus 21 goldprice.dev daily bars; bid and ask are both absent. The quote timestamp (22:04:12 UTC) was 27.7 seconds ahead of the report timestamp (22:04:27 UTC), so the negative quote age is a clock/provenance anomaly requiring investigation. This is not a usable broker Bid/Ask history or sufficient XAUUSD backtest sample.
- The existing Main run included a GitHub Pages deployment job. This research session did not trigger or modify that workflow/deployment. No paper ledger, balance, schedule, risk setting, or deployment was changed.


## F47 — Main paper workflow and Pages concurrency review (read-only, 2026-11-24)

- Main currently contains two distinct scheduled paper workflows that both use the path `state/shared_paper_100usd.json` but have different cache namespaces and concurrency groups:
  - `.github/workflows/btc-10usd-paper.yml`: every 15 minutes; concurrency group `whj-shared-100usd-paper`; cache prefix `whj-shared100-ledger-`; `contents:write`; commits `dual_portfolio.json` and other summary files to Main; also builds and deploys GitHub Pages.
  - `.github/workflows/whj-100usd-multi-asset-paper.yml`: at minute 17 each hour; concurrency group `pages`; cache prefix `whj-shared-100usd-`; `contents:read`; saves its own simulated-wallet cache and deploys GitHub Pages.
- The different cache prefixes mean these should not be described as one proven common persistent ledger. They are separate cached paper-state namespaces that serialize to the same workspace path. Their different concurrency groups do not serialize their Pages deployments against one another, so the Pages artifact can be overwritten by whichever deployment finishes last. The 15-minute and hourly schedules can also overlap in runtime.
- Latest observed Main run links: [multi-asset engine #79](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45275907504) and [seven-strategy paper #416](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280531114). The latter's report artifact [14870110260](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280531114/artifacts/14870110260) was read without opening its embedded ledger. It reports $100.7465 equity, +$0.7465 PnL, 72 closed trades, 16 open positions, and 586 processed closed candles. Its BTC sleeve still reports $99.9511, -$0.0489, 13 closed trades and one open position; Gold remains at zero allocation/equity and zero closed trades.
- These are different paper engines and their headline PnL/trade counts must not be added or compared as if they were one portfolio. The PR version of `.github/workflows/btc-10usd-paper.yml` is materially different from Main's same-path workflow: PR uses an independent `$10` BTC ledger at `state/btc_10usd_rsi14_mean_reversion.json`, cron `17 * * * *`, and concurrency group `whj-btc-10usd-paper`; Main uses the shared `$100` seven-strategy ledger, cron `*/15 * * * *`, cache prefix `whj-shared100-ledger-`, and concurrency group `whj-shared-100usd-paper`. Merging would replace Main's current workflow implementation, not merely add another file. Main's separate `.github/workflows/whj-100usd-multi-asset-paper.yml` also runs at minute 17, uses a different `$100` cache prefix and concurrency group `pages`, and deploys Pages. The PR also contains `deploy-dashboard-pages.yml` with Pages write permission scoped to the research branch. These are competing paper-account and Pages-deployment definitions; choose one authoritative architecture and serialize all deployment writers before any merge review.
- This review was read-only. Neither ledger file was opened or modified; no schedule, cache, Pages configuration, workflow, or balance was changed, and no deployment was initiated by this research session.

## F48 — 2026-11-27 branch divergence and CVD validation evidence (read-only review)

- A fresh GitHub compare of `main` against `research/global-evidence-strategy-lab-20261112` reports `diverged`, 368 commits ahead and 927 behind, with merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The compare response identifies main's compared base commit as `10f50837badc678859f8e4fa000d8d5b8f65037e`. This is a high-conflict reconciliation state; do not merge or rebase as part of this evidence review.
- The latest CVD checkpoint compatibility follow-up listed in the PR description is `3d3f5c833009c74e29a0bded643418830d999f1a`. The connector's PR-triggered workflow lookup for that commit returned no runs, and its combined commit status returned an empty status list. These responses do not prove that no push/scheduled workflow ran: the available workflow-run wrapper is explicitly limited to PR-triggered runs and first-page results.
- The current branch's `trade_journal_checkpoint.py` source contains strict v2 timestamp/hash/byte-count validation and a v1 migration that first verifies exact legacy journal metadata and optional collector cursor agreement. The matching test path `tests/test_trade_journal_checkpoint.py` could not be fetched (GitHub Contents API returned 404 for that path/ref); therefore no test result or test-source coverage is claimed for this review.
- The slow-momentum workflow definition remains isolated with `contents: read`, public Coinbase candles, dataset-hashed trial manifests, and explicit scope warnings for the three-variant CSCV/PBO diagnostic. The evaluator source still describes the three chronological windows as fixed OOS subperiods, not rolling walk-forward retraining.
- No source defect was confirmed that justified a speculative patch. No code, test, workflow, paper account, ledger, risk setting, schedule, credential, or deployment was changed in this review. Current-head CI and the latest isolated slow-momentum artifact remain pending until an authoritative branch-head SHA and push/scheduled run inventory can be obtained.

## F49 — 2026-11-28 verification correction: CVD checkpoint tests are present

A follow-up branch-path inspection corrected the F48 statement that the checkpoint test file was unavailable:

- There is no `tests/test_trade_journal_checkpoint.py` at this branch path. That 404 alone did not establish missing test coverage.
- The checkpoint and legacy-migration tests are included in `tests/test_kraken_cvd_research.py`, which was successfully fetched from `research/global-evidence-strategy-lab-20261112`. The file imports `build_continuity_checkpoint`, `inspect_trade_journal`, and `upgrade_legacy_continuity_checkpoint` and contains focused tests for journal integrity and migration behavior.
- `tests/test_kraken_cvd_collector.py` also exists on the branch and covers durable checkpoint creation, refusing resume without a matching checkpoint, and persistence wiring.
- This is source-level test-presence verification only. No current-head CVD test execution is claimed: the known commit `a76e91738dd748bdbe9eb757c8ff84c17291fe3b` has an empty combined status and no PR-triggered workflow runs in the available connector response. The wrapper does not enumerate push/scheduled runs.

The fresh compare at this review reports `main` versus the research branch as `diverged`, 369 commits ahead and 991 behind, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; the compared main base commit is `966ad44603b2feacf7e49d9faff23edf60a516b9`. This supersedes the older F48 comparison counts. The connector response did not expose the research head SHA in the compare payload, so no exact current-head SHA is asserted here.

The slow-momentum evaluator source and tests were also fetched successfully. Its three chronological holdout slices are explicitly named `oos_subperiods`; `walk_forward_windows` remains only as a deprecated compatibility alias. The isolated workflow grants `contents: read` and its path filter includes the evaluator, governance module, workflow, and relevant tests. No new workflow run or historical artifact was verified for this review.

No source or workflow change was justified. This correction is documentation-only and does not alter CVD state, paper ledgers, strategy logic, risk limits, or schedules. No candidate is promoted.


## F50 — 2026-11-29 current comparison and evidence boundary

- A fresh GitHub compare of `main` against `research/global-evidence-strategy-lab-20261112` reports `diverged`, 370 commits ahead and 1,057 behind. The merge base remains `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; the compared Main commit is `d7feddc8623c9c03e5501f5eb84de8659b0e3ee3` (2026-11-29 18:24:33 UTC). This supersedes F49's 369/991 comparison. The compare response does not expose the research branch HEAD SHA, so this finding intentionally does not assert one.
- Main's latest retrieved commits are shared paper-portfolio snapshot and Hyperliquid read-only monitoring-report refreshes, plus an office-cycle handoff. They are Main activity, not evidence of new research-branch code or successful strategy experiments. No paper ledger content was opened or modified.
- The current research-branch slow-momentum workflow source was fetched. It triggers on workflow dispatch or selected research-branch path changes, grants `contents: read`, loads public Coinbase BTC-USD candles, emits a dataset-hashed manifest for the three declared 56/84/112-day variants, and labels the 70/30 chronological protocol as fixed OOS subperiods rather than rolling walk-forward. Its PBO scope warning limits the diagnostic to those three declared variants and the 30% OOS segment; it explicitly does not restore an untouched final holdout.
- The current `slow_momentum_lab.py` source was fetched and retains the daily-close-only signal/evaluation contract. The historical Slow Momentum run #32 and its artifact remain historical evidence only; no newer artifact was retrieved in this review.
- `trade_journal_checkpoint.py`, `tests/test_kraken_cvd_research.py`, and `ohlc_execution_lab.py` were fetched from the research branch. The checkpoint source includes v2 journal hash/size/timestamp validation and constrained v1 migration; the CVD research test file imports and exercises the checkpoint builder, inspector, and migration helper. The OHLC lab still explicitly documents fixed-cost assumptions, stop-first collision handling, and an OHLC envelope rather than tick-level reconstruction. Source presence is not a passing test result.
- The available workflow-run connector only lists PR-triggered runs for a supplied commit and returns the first page. The compare response did not provide the current research HEAD SHA; the previously known commits `25e1a125ba4a51473853c8e6c4423aa45293f9a1` and `a76e91738dd748bdbe9eb757c8ff84c17291fe3b` returned no PR-triggered runs and empty combined statuses. These checks cannot establish the absence of push or scheduled runs and cannot validate the unknown current HEAD. Fresh full CI, CVD-focused execution, and a new isolated slow-momentum artifact therefore remain unverified.
- The divergence has increased materially since F49. Do not merge or rebase as part of this evidence review. First obtain an authoritative current branch SHA and complete workflow inventory, then plan a small, reviewed reconciliation that preserves Main paper state and avoids competing schedule/Pages writers.
- No source or test defect was established that justified a runtime patch. This finding is documentation-only. No workflow was dispatched, no paper ledger or balance was read or changed, and no risk limit, schedule, credential, deployment, or order path was modified. No candidate is promoted; PR #122 remains unmerged.


## F51 — 2026-12-01 repository comparison and shared-wallet attribution review

- Fresh GitHub comparison of `main` against `research/global-evidence-strategy-lab-20261112` reports `diverged`, 371 commits ahead and 1,148 behind; merge base remains `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The compared main commit is `a411a39f0e141c20f7c77237486a766531e4a47c` (2026-12-01). The comparison response does not expose the research branch HEAD SHA; no exact research HEAD is asserted.
- The latest retrieved main commits are shared paper-portfolio snapshot refreshes, Hyperliquid public-Info read-only monitoring report refreshes, and an office-cycle handoff. These are operational/reporting updates, not new evidence for the PR #122 slow-momentum candidates. No paper ledger was opened or changed in this review.
- A separate open PR #175, “Reconcile per-strategy PnL to the final shared multi-asset wallet,” documents a reporting-attribution defect: strategy rows were stale relative to the final shared wallet. Its proposed correction recomputes strategy attributions after the final multi-asset mark and adds reconciliation checks. The PR description reports the shared wallet at $98.21819999 from $100 and explicitly says the wallet remains negative; the preliminary `sma_trend` attribution is pooled across the shared wallet, lacks verified per-strategy drawdown, and is not a qualified winner. Treat this as a reporting fix under review, not isolated strategy evidence or a promotion.
- PR #175 reports all five required checks successful on head `fdfbea24cb2bb999e4ed4b88b62ff04b9f1f656d`: Python tests run 46690879276 (583 tests), WHJ Pull Request Tests run 46690878940, Paper Safety Tests run 46690878893, Dashboard Validation run 46690879131, and Termux Repository Audit run 46690879160. The Python job's fetched job summary shows compile and unit-test steps successful. This validates PR #175's stated head only; it does not validate PR #122 or this research branch.
- The current research-branch slow-momentum workflow source remains dispatch/push-triggered on selected paths, read-only, and limited to the isolated public-data evaluator. The latest slow-momentum artifact verified in the branch report remains run #32 from 2026-11-22; no newer run/artifact was retrieved in this review. Its reported 56/84/112-day returns remain negative at 1x/2x/3x, and all candidates remain below the 30-closed-trade screening threshold. No new performance claim is made.
- The current OHLC simulator source still uses next-bar-open execution, opening-gap handling, adverse stop-first same-bar ordering, fixed per-side fee/slippage, and a conservative OHLC envelope. The envelope is not tick-path reconstruction; spread, depth, volume participation, market impact, latency and partial fills remain unmodelled. Existing focused tests are present in `tests/test_ohlc_execution_lab.py`, but no fresh execution result for the current research HEAD was available.
- The GitHub connector exposes PR-triggered workflow runs for a supplied SHA, not a complete scheduled/push run inventory. Since the exact research HEAD was not returned, fresh full CI, current-head CVD tests, and a new isolated slow-momentum artifact remain unverified. Do not infer that no runs occurred.
- No source defect was established that justifies changing simulator behavior tonight. This entry is documentation-only. No workflow was dispatched, no paper balance/ledger was read or modified, and no schedule, risk limit, credential, deployment or order pathway was changed. PR #122 remains unmerged and no strategy is promoted.


## F52 — 2026-12-02 branch comparison and push-CI verification

- Fresh GitHub compare of `main` (base commit `244748afffe1b059c303d07726aa9f822487ba9a`, dated 2026-12-02) against `research/global-evidence-strategy-lab-20261112` reports `diverged`: 372 commits ahead and 1,178 behind, with merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The compare response does not expose the research head SHA, so this entry does not assert an exact current research HEAD.
- The comparison lists operational workflow and portfolio/dashboard additions among the branch-only files, including `btc-10usd-paper.yml`, `deploy-dashboard-pages.yml`, and `dual_portfolio_dashboard.html`. This reinforces the need for a controlled architecture review; do not merge/rebase broadly or reconcile by overwriting paper state, schedules, or deployment ownership.
- The known F51 commit `a9746070f72b47c9e798a881ae6e9f469ab875d8` has a successful push-triggered Termux Repository Audit, run #2323 (run ID `46711977874`). Its actual job log reports Python 3.13.18, successful tracked-file compilation, **599 unit tests passed in 9.146 seconds**, and successful `git diff --check`. This validates that exact F51 commit only; it is not proof of CI on an unknown later branch head.
- The isolated slow-momentum artifact #32 (run `45076926886`) remains available and unexpired as of this review. Its artifact metadata reports 59,052 bytes and digest `sha256:4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8`. The branch report's latest verified historical slow-momentum results remain negative in absolute terms; no newer run or artifact was retrieved. The workflow source is read-only and isolated from paper ledgers and order pathways.
- PR #122 has no submitted reviews or inline review threads in the current connector response. PR #175 and #176 are separate open work and their CI/results must not be attributed to PR #122. The current PR search does not expose PR #122's head SHA or complete merge metadata.
- Simulator blockers remain: variable bid/ask spread, depth/participation, market impact, latency, partial fills, and tick-path execution. Three fixed OOS slices are not rolling walk-forward retraining; the current historical segment is not a newly untouched prospective holdout.
- No source defect was established that justified a runtime patch. This entry is documentation-only. No workflow was dispatched, no paper ledger/balance was read or changed, and no schedule, risk limit, credential, deployment, or order pathway was modified. PR #122 remains unmerged and no strategy is promoted.


## F53 — 2026-12-03 Baghdad review: authoritative PR head and CI attribution

- GitHub PR #122 is open, draft, unmerged, and targets `main`. Its authoritative head is `113f13b236c2cbbd796af4175f5a9f9c1826e3b6` (commit message: `docs(research): record Dec 2 branch and CI verification (F52)`, authored 2026-12-02T18:20:14Z). The PR base SHA is `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. PR metadata reports 373 commits and 82 changed files; mergeable=false.
- A fresh compare of `main` against `research/global-evidence-strategy-lab-20261112` reports `diverged`, 373 commits ahead and 1,184 behind, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The compare result identifies main at `3e0e7b5517f6e7d7e64d4182e655c06d1fa78a67`. The branch divergence is a material integration risk; do not merge, rebase, or broadly reconcile as part of this research run.
- The exact PR head has one verified push-triggered Termux Repository Audit, run #2328 / ID `46938910263`, created 2026-12-02T18:21:06Z. Its conclusion is `success`; its sole job, “Python syntax and unit tests,” completed successfully, including tracked Python compilation, unit-test, and patch-whitespace steps. The connector job summary does not expose the test count, so no count is asserted here. This is evidence for the exact PR head, not for a separate historical artifact or forward paper performance.
- The top-level repository Actions listing includes newer scheduled Main workflows (including read-only monitoring and shared-paper-engine jobs). Those Main runs are not evidence for PR #122's research experiments. The PR-head run listing returned no PR-triggered runs; a push-triggered run is verified above. The available workflow inventory endpoint did not return a usable complete listing, so no claim is made that all scheduled/push workflows were enumerated.
- The current slow-momentum workflow source was fetched from the research branch. It declares only 56/84/112-day variants, Coinbase public BTC-USD hourly-to-complete-UTC-daily aggregation, a 70/30 chronological split, fixed OOS subperiods (not rolling walk-forward), per-candidate dataset-hashed manifests, 1x/2x/3x cost sensitivity, and a PBO scope limited to those three declared variants and the inspected OOS segment. The historical report file still records run #32 as its latest verified refresh; no newer isolated slow-momentum artifact was retrieved in this run. Therefore no fresh performance update is claimed.
- The latest directly inspected strategy-family runner remains descriptive: same candles, next-open execution, matched buy-and-hold, allocation cap 25%, and explicit warning that ranking does not imply uncertainty correction, regime robustness, untouched holdout, or forward evidence. No new 17-candidate result was produced in this run.
- The gold workflow remains explicitly a GC=F COMEX futures reference using fixed fee/slippage proxies. It is not broker XAUUSD spot execution: broker-specific bid/ask, commission, swap, sessions, and financing remain necessary for a valid spot evaluation. No new gold artifact was retrieved.
- No source defect was established that justified a simulator-code change. This entry records verified repository/CI state only. No workflow was dispatched, no paper ledger or balance was read or changed, and no risk limit, schedule, credential, deployment, or order path was modified. No strategy is promoted; PR #122 remains unmerged.


## F54 — 2026-12-03 evening verification: refresh F53 against live GitHub state

- Re-fetched PR #122 metadata. It is open, draft, unmerged, targets `main`, and reports `mergeable=false`. The authoritative PR head is `ed8b8bf3e73f96ec7d947a3eaf6dd49de63a2f90`; base SHA is `6f42cf03bd07034d0aa0fc727412a1ff51dad4c0`. This supersedes the older head/base values recorded in F53.
- Re-ran the GitHub compare for `main...research/global-evidence-strategy-lab-20261112`: status `diverged`, 374 commits ahead and 1,206 behind, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The divergence has increased; do not merge, rebase, or broadly reconcile in this review.
- Exact-head push CI exists: Termux Repository Audit run `46987886822`, triggered by `push`, on PR head `ed8b8bf3e73f96ec7d947a3eaf6dd49de63a2f90`. The run and its sole job, “Python syntax and unit tests,” completed with conclusion `success`. The job steps for tracked Python compilation, unit tests, and patch-whitespace validation all completed successfully. The connector does not expose the test count in this job response, so no count is asserted. The run has no uploaded artifacts.
- Exact-head workflow lookup returned one push run, zero `pull_request` runs, and zero `schedule` runs. This is limited to runs associated with this exact commit and is not a repository-wide inventory; it does not establish that no other scheduled run exists on another SHA.
- The research-branch slow-momentum report was fetched. Its latest embedded directly documented refresh remains run `44151979400` / #22 (2026-11-17), with 1,499 daily observations through 2026-11-16. It reports all 56/84/112-day candidates negative in absolute OOS return, with closed-trade PF below 1; the 56-day candidate's 95% block-bootstrap interval spans negative and positive outcomes and its five largest winners account for all gross winning P&L. These are historical results, not a fresh 2026-12-03 experiment. The current exact-head run has no slow-momentum artifact, and no newer isolated slow-momentum artifact was verified in this review.
- Re-inspected `slow_momentum_lab.py`, its focused tests, the isolated workflow, and `ohlc_execution_lab.py`. The evaluator tests cover causal signals, next-close timing, matched OOS boundaries, stress costs, periodic net returns, and open-position/unrealized P&L. The OHLC simulator explicitly documents its stop-first ambiguity policy, gap handling, and OHLC-envelope limitations. No defect was established that justified changing runtime research code.
- Remaining simulator evidence gaps are unchanged: observed bid/ask spread, order-book depth/participation, volume-sensitive market impact, partial fills, latency, and tick-level intrabar paths. The fixed OOS slices are not rolling walk-forward retraining, and the historical OOS sample is not a newly reserved prospective holdout.
- This entry is documentation-only. No workflow was dispatched, no artifact was invented, no paper ledger or balance was accessed or changed, and no schedule, risk limit, credential, deployment, or order pathway was modified. No strategy is promoted; PR #122 remains unmerged.


## 2026-12-04 evening verification — F55

- Exact PR/research head at review start: `03cc72631c4d499515c07ebba47d9a47fef34ddf` (F54); PR #122 is open, draft, unmerged, and GitHub reports it not mergeable. The PR has 375 commits and 82 changed files.
- Fresh comparison against current `main`: diverged, 375 commits ahead and 1,253 behind; current main comparison SHA `8b9fd5e02899d3be291274c1a94a63f7ebaea75c`; merge base remains `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Do not broad-merge or rebase without staged review.
- Exact-head push CI: [Termux Repository Audit run #2330](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47173486179), commit `03cc7263`, completed successfully on 2026-12-03. Job `Python syntax and unit tests` succeeded: tracked Python compilation passed; unit suite ran **599 tests in 6.528 seconds, OK**; `git diff --check` passed. No artifacts were uploaded. This is the latest exact-head CI evidence; it does not validate any subsequent commit.
- Dedicated slow-momentum workflow remains enabled and has `workflow_dispatch` plus research-branch path-filtered push triggers, but no schedule trigger. The latest run discoverable for this workflow remains successful run **#32**, [run 45076926886](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886), on code commit `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`, created 2026-11-22. No later run for this workflow was found in the inspected run listing.
- Run #32 artifact [whj-isolated-slow-momentum-32](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886/artifacts/14776180050) is still available (59,052 bytes; expires 2026-12-22; GitHub digest `sha256:4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8`). The research report's run-#32 section records 1,499 daily bars through 2026-11-21, 450 OOS bars, and fixed 25% allocation with 0.10% fee and 0.05% slippage per side.
- Run-#32 OOS net returns at 1x costs: 56-day `-2.0545%` (PF `0.7126`, 15 closed trades); 84-day `-7.2307%` (PF `0.0948`, 7 trades); 112-day `-11.0823%` (PF `0.0423`, 13 trades). All are negative in absolute terms and below the documented 30-trade screening minimum. The 56-day candidate's bootstrap interval spans zero; its top five winners supplied 100% of gross winning P&L. All three candidates also remain negative under 2x and 3x fixed-cost stress. No candidate is promoted.
- Corrects the earlier F54 note that described run #22 as the latest report evidence: run #32 supersedes it. This does not change the historical artifact's code SHA or make it a fresh run of F54/current head.
- Re-inspected the evaluator, focused tests, workflow and audit. The workflow is isolated to public Coinbase data and writes report/manifest/snapshot artifacts; its permissions are `contents: read`. The fixed chronological OOS slices remain non-rolling and the 30% segment has already been inspected; a new untouched prospective holdout is still absent. Fixed percentage costs still omit observed spread/depth, participation, market impact, latency, partial fills and tick-level path.
- Documentation-only correction. No workflow was dispatched; no source strategy, test, risk setting, schedule, paper ledger, balance, secret, deployment or order pathway was changed. No live order, Telegram message, merge or strategy promotion occurred.



## 2026-12-05 Baghdad review — F56

- Exact PR #122 / research branch head: `922791d43043509b565e1fa4a3361c5a7d9c49a3`, commit message `docs(research): reconcile Dec 4 CI and slow-momentum evidence (F55)`. PR #122 is open, draft, unmerged, and GitHub reports `mergeable=false`; 376 commits and 82 changed files. [PR #122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122).
- Fresh `main...research/global-evidence-strategy-lab-20261112` comparison: diverged, 376 commits ahead and 1,261 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; main comparison tip `2ce4b06c07b699348c45f548fd7aa3079a5024e2`. Broad merge/rebase remains unsafe and was not attempted.
- Exact-head push CI: [Termux Repository Audit run #2331](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47400085946), head `922791d43043509b565e1fa4a3361c5a7d9c49a3`, completed successfully. Job `Python syntax and unit tests` succeeded: tracked Python compilation passed; **599 tests ran in 8.529 seconds, OK**; `git diff --check` passed. The run uploaded no artifacts. This is the only exact-head run found in the inspected push/PR event lookup; no PR-event run was returned.
- Recent repository commits on the default branch are operational snapshot/report updates, including `2ce4b06c` (shared paper portfolio snapshot), `8b2087e5` (read-only Hyperliquid monitoring report), and `d8c3b6ae` (office-cycle handoff). These are not evidence of research-branch evaluation and were not copied into the research branch.
- Re-inspected `strategy_family_runner.py`, `strategy_family_evaluator.py`, `rolling_walk_forward.py`, and `.github/workflows/multi-strategy-isolated-research.yml`. The runner declares 17 candidates and its single-run ranking explicitly warns that it is descriptive only. The evaluator uses completed-close signals and next-open fills, but its cost model is fixed percentage fee/slippage and does not simulate spread, depth, market impact, latency, partial fills, or tick paths. The rolling module contains a separate expanding-window frozen-candidate protocol and regime attribution, but signal-builder causality is not proven by that routine itself; its unused tail is not a holdout if previously exposed.
- No new multi-strategy workflow run or BTC ranking artifact was verified for head `922791d4`. The previous Coinbase/Bitstamp result sets remain historical, not current-head results; no updated 17-candidate metrics are asserted in this review.
- Slow-momentum workflow is enabled with `workflow_dispatch` and research-branch path-filtered push triggers, but no schedule trigger. The last verified run remains #32 on `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`; artifact #14776180050 remains available, 59,052 bytes, expires 2026-12-22, digest `sha256:4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8`. It contains 1,499 daily bars through 2026-11-21 and 450 fixed OOS bars. Returns remain negative for all 56/84/112-day variants at 1x/2x/3x; closed trades are 15/7/13 and PF values 0.7126/0.0948/0.0423. These fixed OOS slices are not rolling retraining or an untouched holdout.
- Gold workflow remains a GC=F futures-reference study, explicitly not broker XAUUSD Spot. Its fixed fee/slippage assumptions omit actual broker spread, swap/financing, markup, session/holiday differences and market impact. The separate XAUUSD broker-feed contract and parser tests exist, but no verified broker-history artifact with complete bid/ask, contract, session, commission, swap and execution-cost data was found.
- The GitHub connector available in this review supports reading runs/jobs/artifacts but exposes no workflow-dispatch action. No local repository checkout/runtime was available either. Therefore no new research workflow or local tests were launched; existing exact-head CI was inspected directly rather than represented as a new run.
- Documentation-only F56 update. No strategy code, candidate parameters, tests, paper ledgers, balances, risk limits, schedules, credentials, deployment, or order pathways were changed. No live order, Telegram message, merge, or promotion occurred. No candidate is declared profitable or production-ready.



## 2026-12-05 exact-head correction — F57

A fresh GitHub read after F56 found that the research branch had advanced to a new documentation commit. This section supersedes the stale exact-head and divergence figures in F56 above.

- Current research branch / PR #122 head: `3eea07a3cd75e5ccb8b7ed5f77930320f35dc1c4` (commit message: `docs(research): record Dec 5 exact-head evidence (F56)`). The branch ref and PR #122 head both resolve to this SHA.
- Current `main` tip: `e2d0ede71b76365fdb0a82c3c554ff1eb08208d2`.
- Fresh compare `main...research/global-evidence-strategy-lab-20261112`: **diverged; 377 commits ahead and 1,279 behind**, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. This supersedes F56's 376/1,261 figures and main SHA. No merge or rebase was attempted.
- PR #122 remains open and draft, unmerged. GitHub reports `mergeable=false`. The PR has 82 changed files; no PR reviews or inline review comments were returned by the inspected endpoints.
- Exact-head push CI: [Termux Repository Audit run #2332](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47435167963), head `3eea07a3cd75e5ccb8b7ed5f77930320f35dc1c4`, completed with conclusion `success`. Its sole job, `Python syntax and unit tests`, reports successful steps for tracked Python compilation, unit tests, and patch-whitespace checking. The connector's job summary does not expose the unit-test count or duration; no count is asserted. The run uploaded no artifacts. The combined commit-status endpoint returned an empty status list; the workflow-run/job evidence above is the positive CI evidence.
- The only commit after F55 is F56, and its compare diff changes this audit document only (15 insertions, 0 deletions). F57 is this follow-up documentation correction; it does not modify simulator or strategy source.
- The slow-momentum workflow definition was re-read. It has `workflow_dispatch` and path-filtered pushes on the research branch, **not a schedule**. The latest matching workflow in the repository's inspected run history remains successful run [#32](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886), head `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`, created 2026-11-22. Artifact [#14776180050](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886/artifacts/14776180050) remains the last verified report artifact. No newer slow-momentum run or current-head performance artifact was found in the inspected repository run listing. The artifact's historical negative results and limits remain unchanged; no current-head performance claim is made.
- The current slow-momentum evaluator still explicitly labels drawdown as close-to-close net-liquidation and closed-trade PF separately from realized P&L, open-position count, and unrealized net-liquidation P&L. Its 56/84/112-day candidates remain historical research only. The three fixed chronological OOS slices are not rolling retraining; the inspected OOS segment has already been examined and is not an untouched prospective holdout.
- The OHLC simulator source still documents next-open entry, adverse opening-gap stop fills, stop-first resolution for ambiguous same-bar stop/target touches, and an OHLC envelope rather than tick-path reconstruction. Its default touched-stop policy uses the stop price; the optional bar-low policy is a pessimistic sensitivity bound. Neither provides observed spread/depth, market impact, partial fills, latency, or guaranteed real execution. No defect was established in this review that justified changing simulator logic.
- The branch comparison is large and divergent. Preserve the research-only boundary and reconcile only through small, independently reviewed changes. Do not promote any strategy.

No source, tests, workflows, risk limits, schedules, paper ledgers, balances, credentials, deployment settings, or order pathways were changed in this review. No workflow dispatch was available through the connected GitHub actions, and no local checkout/runtime was available; no new workflow or local test execution is claimed. No live orders, Telegram messages, merge, or strategy promotion occurred.


## 2026-12-06 Baghdad artifact re-verification — F58

### Repository and PR state

- Fresh compare `main...research/global-evidence-strategy-lab-20261112`: status `diverged`, **378 commits ahead / 1,281 behind**, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The compared main tip is `770b143caa626fb476e93c6e3a9d2d9aa450d882`. Do not merge or rebase this divergence.
- PR #122 remains **open and draft**, last updated by GitHub at 2026-12-05T18:22:17Z, with 26 comments. No merge was performed.
- The last exact branch/PR head SHA explicitly pinned in F57 remains `3eea07a3cd75e5ccb8b7ed5f77930320f35dc1c4`. The current compare now reports one more branch commit than F57, but the connected GitHub read surface did not expose the current head SHA. Do not label 3eea07a3 as the current head.
- Exact-head CI evidence still available for the pinned F57 SHA: [Termux Repository Audit #2332](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47435167963), push event, success. Tracked Python compilation, unit tests, and `git diff --check` steps succeeded; this run summary did not expose a test count. This does not validate the newer, unresolved branch tip.

### Downloaded and independently checked GitHub artifacts

The three ZIPs below were downloaded from GitHub Actions and their local SHA-256 digests were recomputed; each matched the GitHub artifact digest.

| Evidence | Run / artifact | ZIP SHA-256 | State |
|---|---|---|---|
| Coinbase 17-candidate BTC | [Run 43209781278](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43209781278), artifact 13941375165 | `51c0553191ec54c76c3d6c55c4ed65896325de79612ba934fb8a54dacf68141f` | Downloaded; report JSON and manifests parsed |
| Slow momentum | [Run 45076926886](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886), artifact 14776180050 | `4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8` | Downloaded; report and daily snapshot checked |
| Bitstamp EMA/ADX replication | [Run 43139124171](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43139124171), artifact 13909026945 | `52812d9980ce437b4a75a62a0826e676f290dfbce82ec076ba5ad3d011701965` | Downloaded; JSON parsed |

The Coinbase artifact contains report JSON/Markdown and trial manifests, but no candle snapshot. Its report binds the results to dataset SHA-256 `6f46e4002b6025b7aebc3b550a7bbe5f148e57c1dc78b16c82e003e077db855b`; the artifact itself is an older historical run, not a fresh run of the current workflow. The slow-momentum artifact includes `btc_daily_dataset.json.gz`; decompression and SHA-256 recomputation yielded `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6`, matching the report and manifests.

### BTC — all 17 historical candidate results, Coinbase run #30

- Evaluated code commit: `2a5457eb0d9d8ffaaeb15348081a299a5104b7b4`; 36,000 hourly bars, 2022-10-04T11:00Z to 2026-11-12T10:00Z; 13 short-gap bars flagged as imputed; 10,800 OOS candles; 25% allocation; fixed per-side fee 0.10% and slippage 0.05%.
- All 17 candidate returns were negative in absolute terms at 1x, and worsened at 2x/3x. The ranking below is **descriptive, least-negative to most-negative by 1x net return**, not a profitability ranking. Drawdown is the report's open-to-open equity drawdown; PF is periodic-return PF, not closed-trade PF.

| Rank | Candidate | Net 1x | Max DD | Period PF | Sharpe | Closed trades | Net 2x | Net 3x |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | rsi14_mean_reversion | -1.36% | 1.41% | 0.350 | -1.888 | 11 | -2.17% | -2.98% |
| 2 | bollinger_mean_reversion | -8.51% | 8.51% | 0.278 | -4.644 | 83 | -14.04% | -19.23% |
| 3 | zscore20_mean_reversion | -10.64% | 10.64% | 0.446 | -4.719 | 143 | -19.74% | -27.91% |
| 4 | volume_confirmed_breakout | -12.16% | 12.43% | 0.541 | -3.942 | 236 | -26.41% | -38.36% |
| 5 | donchian_55_20_breakout | -12.39% | 12.74% | 0.421 | -4.989 | 190 | -24.03% | -34.13% |
| 6 | volatility_squeeze_breakout | -12.62% | 12.62% | 0.360 | -6.447 | 197 | -24.63% | -34.99% |
| 7 | sma200_regime | -14.48% | 16.93% | 0.911 | -1.953 | 182 | -25.39% | -34.92% |
| 8 | roc_60_momentum | -15.71% | 16.54% | 0.884 | -2.355 | 228 | -28.97% | -40.14% |
| 9 | roc_120_momentum | -16.47% | 18.85% | 0.884 | -2.407 | 201 | -28.16% | -38.23% |
| 10 | rsi2_mean_reversion | -16.76% | 16.76% | 0.362 | -6.907 | 232 | -30.06% | -41.24% |
| 11 | atr_channel_breakout | -18.47% | 18.65% | 0.470 | -5.473 | 317 | -35.73% | -49.34% |
| 12 | donchian_20_10_breakout | -20.04% | 20.22% | 0.472 | -5.800 | 348 | -38.42% | -52.58% |
| 13 | roc_20_momentum | -20.15% | 20.75% | 0.827 | -3.336 | 341 | -38.18% | -52.14% |
| 14 | sma_20_50_trend | -25.06% | 26.74% | 0.787 | -4.278 | 371 | -43.27% | -57.06% |
| 15 | ema_12_26_trend | -26.56% | 26.62% | 0.825 | -3.953 | 380 | -44.78% | -58.49% |
| 16 | obv_trend_confirmation | -35.62% | 35.62% | 0.748 | -5.822 | 560 | -57.71% | -72.22% |
| 17 | stochastic_reversal | -39.05% | 39.05% | 0.279 | -11.773 | 682 | -63.46% | -78.10% |

- The least-negative RSI14 result still had only 11 closed trades, PF 0.350 and negative Sharpe; it fails the 30-trade screen. The remaining candidates also had negative Sharpe and PF below 1. No candidate passed.
- The artifact's four-fold **adaptive** expanding-window selector (not fixed-candidate ranking) returned -13.40% at 1x versus matched buy-and-hold -2.93%, with -14.98% max open-to-open DD, periodic PF 0.90, Sharpe -1.62 and 148 closed trades. At 2x it returned -22.50% versus -2.96% benchmark; at 3x -30.65% versus -3.00%. It underperformed the benchmark in three of four folds and was negative in all four.
- Important version gap: the downloaded run #43209781278 JSON predates the current multi-strategy workflow's added `fixed_candidate_walk_forward` and `walk_forward_candidate_ranking` fields. The current workflow source now computes three contiguous expanding-window folds, per-candidate fold results, 1x/2x/3x cost scenarios, regime attribution, and the fixed-candidate ranking; the older artifact has only the adaptive selector and therefore cannot validate that newer output. No newer artifact for the current workflow logic was found in this review.
- The current workflow explicitly states its final 15% tail is not a pristine holdout because the earlier 70/30 OOS experiments already exposed it. Its regime diagnostics are conditional bar-return attribution, not trade PnL.

### Slow BTC momentum — run #32

- 36,000 Coinbase hourly source bars aggregated to 1,499 complete UTC daily bars; daily coverage 2022-10-15 through 2026-11-21; 13 hourly observations imputed and disclosed; 450 daily OOS bars after the 70/30 split.
- Daily snapshot hash verified as above. The manifest contains only the three declared lookbacks, not a global experiment census. PBO is 0.40 across those three variants, six partitions, ten splits, and 75 observations per partition; this is a narrow selection-bias diagnostic, not a future-profit probability.
- 56-day: -2.0545% at 1x, -3.1452% at 2x, -4.2220% at 3x; 7.3557% close-to-close net-liquidation DD; closed-trade PF 0.7126; 15 trades.
- 84-day: -7.2307%, -7.7005%, -8.1672%; DD 10.2742%; PF 0.0948; 7 trades.
- 112-day: -11.0823%, -11.9214%, -12.7512%; DD 14.2412%; PF 0.0423; 13 trades.
- All are negative at all cost levels, below the 30-trade gate, and not forward-paper evidence. The 56-day variant is merely the least-negative historical result.

### Separate Bitstamp EMA/ADX family — do not mix with the 17-candidate ranking

The downloaded 72,000-hourly-bar Bitstamp artifact covers 2018-08-26T02:00Z through 2026-11-12T01:00Z and declares thresholds 15/20/25, with ADX 20 as the predeclared primary. It is a separate EMA50/200 + ADX confirmation experiment, not the 17-candidate universe.

- ADX >=15: +9.63% OOS, PF 1.78, max DD 6.51%, 58 closed trades; at 2x +7.26%, PF 1.53, DD 7.16%.
- Predeclared ADX >=20: +7.87%, PF 1.57, DD 7.70%, 54 trades; at 2x +5.70%, PF 1.38, DD 8.40%.
- ADX >=25: +4.26%, PF 1.29, DD 10.35%, 44 trades; at 2x +2.54%, PF 1.16, DD 11.17%.
- Matched 50/50 buy-and-hold: +1.67% and 20.14% DD. Each 4h/6h sleeve uses 50% allocation, a materially different exposure contract from the 25% cap in the 17-candidate lab.
- ADX 20 subperiod returns were +7.28%, -0.63%, +1.13% at 1x and +6.50%, -1.44%, +0.56% at 2x. The threshold-selection walk-forward report records that its selected model did not beat matched buy-and-hold in folds 1 or 2. The JSON marks `walk_forward_retrained=false`; describe it as threshold-selection/temporal validation, not model retraining.
- The PR description separately mentions a later Bitstamp replication with +9.56% for ADX >=15; this review's downloaded JSON is the earlier run with +9.63%. Do not merge those two runs or imply the newer figure was independently artifact-verified here. The ADX 15 threshold was not the predeclared primary and several thresholds were tested; no forward-paper sample exists. This is a research candidate only, not a promoted result.

### Gold and blockers

- The gold workflow is still a GC=F COMEX futures-reference study, not spot XAUUSD. The XAUUSD feed contract and parser exist, but the repository has no broker-exported historical bid/ask sample plus DST-specific session calendar, contract size, commission, slippage, and long/short swap schedule. No XAUUSD Spot backtest/ranking is claimed.
- The connected GitHub tool surface can read workflows, jobs, and artifacts but exposes no workflow-dispatch action; no local checkout/runtime was available. Therefore no new historical workflow or local unit test was launched in this review. Downloaded artifact ZIP digests and the slow daily snapshot hash were independently recomputed.
- This F58 entry is a documentation-only audit update. No strategy source, test, workflow, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order path was changed. No live order, Telegram message, merge, or strategy promotion occurred.


## 2026-12-06 exact-head CI verification — F59

- PR #122 current head at review: `cdf3762a2b746c1d47450317b28c69de8e3f76e9` (F58); base remains `main`. PR remains open and draft, not merged, and GitHub reports it is not mergeable.
- Exact-head push workflow: [Termux Repository Audit #2334](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47575272756), event `push`, head SHA exactly `cdf3762a2b746c1d47450317b28c69de8e3f76e9`, conclusion `success`.
- Job `Python syntax and unit tests`: tracked Python compilation passed; unit tests **599 passed in 8.106 seconds** under Python 3.13.18; `git diff --check` passed. All listed job steps completed successfully. The run uploaded no artifacts.
- No PR-triggered workflow run was returned for this SHA, and combined commit status returned no status entries; the successful push workflow above is the concrete validation evidence. No claim is made that every workflow or scheduled job ran.
- This is a documentation-only verification note. It does not establish fresh slow-momentum performance, CVD live continuity, or execution realism. The latest verified slow-momentum historical report remains run #32 (2026-11-22) as documented above; no newer isolated report artifact was verified in this review.
- No strategy source, test, workflow, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order path was changed. No live order, Telegram message, merge, or strategy promotion occurred.


## 2026-12-07 Baghdad exact-head recheck — F60

### Repository / PR / divergence (fresh GitHub API reads)

- PR #122 is still **open, draft, unmerged**, and targets `main`. Current PR head SHA is `8b633c54307be49b9159d4963fe9489e8b486670`; current base SHA is `8dbcc807399295f741a9702792d6c2abe861c346`.
- Fresh `main...PR-head` comparison: **380 commits ahead / 1,290 behind**, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`, status `diverged`. This supersedes earlier F58/F59 ahead/behind figures. Do not merge, rebase, or force-update this branch as part of this research task.
- The immediately preceding main commits are automated snapshot/report updates; the newest observed main commit is `8dbcc807399295f741a9702792d6c2abe861c346` (shared paper portfolio snapshot). These operational commits do not validate the research branch.

### Exact-head CI evidence

- [Termux Repository Audit #2335](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47683194122) ran on the exact PR head SHA above, push event, and completed successfully.
- Job: `Python syntax and unit tests`; Python 3.13.18.
- Tracked Python compilation: passed.
- Unit tests: **599 passed in 9.082 seconds**.
- `git diff --check`: passed.
- All job steps completed successfully. The run has no uploaded artifacts.
- This verifies repository syntax/tests at this exact head only. It does **not** mean the isolated 17-candidate historical workflow, slow-momentum historical workflow, or gold historical workflow ran at this SHA.

### Research workflow and report status

- The current `.github/workflows/multi-strategy-isolated-research.yml` contains both `workflow_dispatch` and a path-filtered push trigger. Its source now defines a 70/30 historical report, 1x/2x/3x costs, a three-fold expanding-window selector, fixed-candidate fold summaries, regime attribution, bootstrap diagnostics, and trial manifests.
- The workflow itself explicitly warns that the trailing 15% is **not** a pristine untouched holdout because earlier 70/30 experiments exposed that interval. Its regime attribution is descriptive conditional bar-return attribution, not an executable regime portfolio.
- No run for this isolated workflow is present in the recent research-branch run list at the current head. The only run returned for exact head `8b633c5...` is Termux audit #2335. Therefore the current fixed-candidate Walk-Forward ranking code has **not** been verified by a fresh artifact in this review.
- The slow-momentum workflow also has `workflow_dispatch` and path-filtered push triggers. The latest verified historical report remains the older run #32 / artifact 14776180050 documented in F58. No new slow-momentum artifact is claimed.
- The current audit file's F59 entry was stale: it called `cdf3762a...` the current head. This F60 entry corrects that claim using the live PR head and exact-head workflow run. The earlier F59 history is retained as a time-stamped prior observation, not silently rewritten.

### Results and limits carried forward

- The 17-candidate Coinbase historical ranking remains the older run #30, 36,000 hourly observations and 10,800 OOS observations. All 17 reported negative net OOS return at 1x and worsened under 2x/3x; RSI14 was least negative (-1.36%) but had only 11 closed trades, periodic PF 0.350, and Sharpe -1.888. It is a descriptive ranking, not a winner.
- The Bitstamp EMA/ADX study remains a separate experiment, not a member of the 17-candidate universe. Its thresholds were multiple-tested; ADX 15 was not the predeclared primary. No forward-paper sample is established.
- Slow momentum run #32 remains negative for all three lookbacks and below the 30-trade screen.
- GC=F remains futures-reference research only. The XAUUSD parser/contract tests exist, but there is still no broker-exported spot bid/ask history with the corresponding DST session calendar, contract size, commissions, observed slippage, and long/short swap schedule. No XAUUSD spot performance claim is supported.

### Scope and actions

- This F60 entry is documentation-only. No strategy code, tests, workflow, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order path was changed.
- No workflow dispatch was available through the connected GitHub tool surface, and no local checkout/runtime was available; no new backtest or local test execution is claimed.
- No live orders, Telegram messages, merge, deployment, or strategy promotion occurred.


## F61 — PR base-reference clarification

The F60 comparison's `baseSha` is the **current main branch tip** from `main...PR-head` comparison (`8dbcc807399295f741a9702792d6c2abe861c346`). The PR object itself reports `base.sha=d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`, which is the merge-base currently recorded in the PR metadata. These are different fields and must not be conflated. The comparison confirms main tip `8dbcc807...`, merge base `d1890f30...`, status `diverged`, **381 ahead / 1,290 behind** after the F60 documentation commit `5d8c2d4...`.

The F60 documentation commit triggered [Termux Repository Audit #47711905917](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47711905917). At the time of this F61 note the run was in progress; no result is claimed here. The isolated BTC/slow-momentum/gold research workflows are not triggered by this audit-document-only change.


## 2026-12-07 evening exact-head verification — F62

### Repository and PR state

- Fresh PR #122 metadata: open, draft, unmerged, not mergeable; head branch `research/global-evidence-strategy-lab-20261112`, exact head `4d02857f78db693f5f573066fdcc2ee01165b9da`, base `main`.
- Fresh `main...PR-head` comparison: **382 commits ahead / 1,297 behind**, status `diverged`, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. This comparison's ahead/behind counts are not interchangeable with the PR object's `base.sha` field.
- The previous F61 note called run #47711905917 in progress. A subsequent exact-head lookup identifies the successful push-triggered run below; this supersedes that pending status.

### Exact-head CI

- [Termux Repository Audit #2337](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47711931524) ran on exact head `4d02857f78db693f5f573066fdcc2ee01165b9da`, event `push`, conclusion `success`.
- Job `Python syntax and unit tests`: tracked Python compilation passed; **599 tests passed in 8.824 seconds** under Python 3.13.18; `git diff --check` passed. All job steps completed successfully.
- No PR-triggered run or combined commit status entries were returned for this SHA. No workflow artifacts were attached to this audit run.
- This verifies the repository test suite and tracked Python syntax at this exact head only. It does not establish that the isolated slow-momentum, 17-strategy, or gold historical research workflows ran at this SHA.

### Research evidence and unresolved limits

- The current slow-momentum workflow source remains read-only, public-Coinbase-data research with `workflow_dispatch` and a path-filtered push trigger; it has no scheduled trigger. The latest historical report recorded in the branch remains run #32 / artifact 14776180050 (2026-11-22). No newer isolated slow-momentum artifact was verified in this review.
- Run #32 reports all 56/84/112-day candidates negative at 1x/2x/3x, with 15/7/13 closed trades respectively; the 56-day candidate is less negative than matched buy-and-hold but remains negative, with concentrated winners and a bootstrap interval spanning zero. No candidate qualifies.
- The OHLC simulator source and tests were inspected. Its next-open execution, adverse opening-gap fills, stop-first ambiguous collision rule, and conservative OHLC envelope remain explicit. It is not a spread/depth/market-impact, partial-fill, latency, or tick-path simulator. No confirmed source defect was established in this review.
- No new historical performance claim or strategy qualification is made.

### Scope

- F62 is a documentation-only correction to the prior pending CI note. No strategy source, tests, workflow, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order path was changed.
- No live orders, Telegram messages, merge, deployment, or strategy promotion occurred. No Android/Termux device execution is claimed.


## 2026-12-08 artifact and exact-head verification — F63

### Repository and PR state

- Fresh branch ref: `9ad1a204eb496700c6ff385c97253b0e6fddfedb`.
- PR #122: open, draft, unmerged, not mergeable; PR head is the same SHA. PR base SHA reported by the PR object is `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Fresh `main...research` compare: main tip `35d2e19eb1d8d6da7985feb00cf31bbfab4dc547`; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; status diverged, 383 ahead / 1,297 behind.
- No branch merge, rebase, or force update was performed.

### Exact-head repository validation

- [Termux Repository Audit #47892707775](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47892707775) ran on exact branch head `9ad1a204eb496700c6ff385c97253b0e6fddfedb`, event `push`, conclusion `success`.
- Job `Python syntax and unit tests`: tracked Python compilation passed; **599 unit tests passed in 9.103 seconds** under Python 3.13.18; `git diff --check` passed. All listed job steps succeeded.
- This is exact-head CI evidence for repository syntax/tests. It is not evidence that the isolated BTC, slow-momentum, or gold historical research workflows ran on this SHA.

### Direct inspection of the latest retrievable research artifacts

**BTC 17-candidate historical artifact**
- [Scheduled run #47742183573](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47742183573), artifact [whj-multi-strategy-research-26, ID 16025614240](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47742183573/artifacts/16025614240), succeeded on code/head commit `2afc290349744e97cb3418c8061cc6ccd30e8e18`, not the current PR head.
- The ZIP was downloaded and inspected. It contains `btc_strategy_universe_report.json`, `btc_strategy_universe_report.md`, and `btc_strategy_trial_manifest.json`; it does **not** contain the dataset snapshot or walk-forward manifest listed by the current workflow source. This is consistent with the older run commit, and means this artifact cannot validate the later workflow additions.
- JSON confirms 36,000 Coinbase BTC-USD hourly candles, 10,800 chronological OOS candles, 17 manifest entries, dataset hash `b775cd3ec61cbd6783a5d38c1c8f740dc80700afbfb40a1115b0c2c0ea20b80c`, and `NO_CANDIDATE_PROMOTED`.
- At 1x, every candidate's absolute OOS net return is negative. RSI14 is least negative at -1.471%, but only 11 closed trades, periodic PF 0.3117 and Sharpe -2.0400. At 2x/3x its net returns are -2.281%/-3.085%; the other 16 candidates also remain negative and materially deteriorate under stress. This is the descriptive ranking of the older run, not a fresh evaluation of current-head code.
- The artifact's PBO field reports not computed due to partition constraints. Do not substitute the later source-code capability for an artifact result.

**Gold futures reference artifact**
- [Scheduled run #47744835969](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47744835969), artifact [whj-xauusd-gold-26, ID 16027761673](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47744835969/artifacts/16027761673), succeeded on the same older commit `2afc290349744e97cb3418c8061cc6ccd30e8e18).
- The downloaded ZIP contains only JSON and Markdown reports, not the daily dataset snapshot. It describes Yahoo Finance `GC=F`, 2,515 daily bars (2016-12-06 to 2026-12-04), not broker XAUUSD spot.
- In fold 3 the ATR-filtered candidate is +0.1323% at 1x but -0.2428% at 2x and -0.6161% at 3x; it also trails matched 25% buy-and-hold (+3.3175% at 1x). Trade counts across folds are sparse (6/7/9 for the ATR-filtered candidate). No candidate is promoted. Spread, broker markup, swap, and session-specific execution are absent.
- Current gold workflow source now specifies snapshot output, but this older artifact does not prove that updated output path has run.

**Slow momentum**
- Latest retrievable artifact remains [run #45076926886 / artifact 14776180050](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886/artifacts/14776180050), generated 2026-11-22. It was downloaded and its report read. 1,499 daily bars from 36,000 Coinbase hourly bars; 450 OOS daily bars; canonical daily snapshot hash in the report is `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6`.
- 56/84/112-day OOS returns: -2.0545%/-7.2307%/-11.0823%; 2x: -3.1452%/-7.7005%/-11.9214%; 3x: -4.2220%/-8.1672%/-12.7512%; closed trades: 15/7/13. The best-relative 56-day variant remains negative, PF 0.7126, with only 15 trades and a bootstrap interval spanning zero. No candidate is promoted.
- Current slow-momentum workflow source has manual dispatch and path-filtered push triggers, but no `schedule` trigger. No current-head isolated run was returned.

### Current workflow-code versus artifact gap

- Current `multi-strategy-isolated-research.yml` contains a three-fold expanding-window selector and a fixed-candidate ranking across all 17, regime diagnostics, bootstrap/PBO and additional manifests. No run for this workflow was returned for exact current head `9ad1a204...`; the only exact-head run was the Termux audit.
- The successful BTC and GC=F artifacts above ran at `2afc290...`, before the current workflow/report contract. Do not claim their contents validate the later walk-forward or snapshot additions.
- The PR's changed-file set includes `.github/workflows/btc-10usd-paper.yml` (hourly scheduled paper-ledger restore/save) and `.github/workflows/deploy-dashboard-pages.yml` (Pages deployment). These are outside the requested research-only scope. Keep PR #122 unmerged; separate/review these workflow changes before any future merge consideration. Neither was executed or changed in this review.

### Scope and actions

- This F63 entry is documentation-only. No strategy source, tests, workflow, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order path was changed.
- No local research runtime or workflow-dispatch action was available in this session; no new backtest or local test execution is claimed.
- No live orders, Telegram messages, merge, deployment, or strategy promotion occurred.


## 2026-12-08 exact-head CI correction — F64

- The live research branch ref was fetched at `76dcdb397e9b571b502f9867ca3cd44e35acfb7c`; its commit message is `docs(research): verify Dec 8 exact-head CI and inspect research artifacts (F63)`.
- The exact-head push workflow lookup returned [Termux Repository Audit #2339](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47932747964) — canonical repository link: https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/47932747964 — with conclusion `success`.
- The run's job record confirms all listed steps completed successfully: checkout, Python setup/version, tracked Python compilation, unit-test step, and patch-whitespace check.
- The connector's job summary does not expose the unit-test count or test duration; this audit therefore records the test step as passed without inventing a count. No artifact was verified for this Termux audit run.
- The exact-head status endpoint still reports `pending` with zero commit-status entries. This does not override the explicit successful Actions workflow run; it means no separate commit-status contexts were returned.
- No PR-triggered workflow run was returned for this SHA. This is a push-triggered validation only.

### Safety and review blockers

- PR #122's changed-file list includes a newly added `.github/workflows/btc-10usd-paper.yml` whose source schedules hourly execution on `main`, restores/saves a paper ledger, writes a dashboard snapshot, and deploys Pages. This workflow was not run or changed in this review. It is outside the isolated research-only changes and must receive a separate explicit safety review before any merge consideration. Keep PR #122 unmerged.
- The isolated slow-momentum workflow source remains manual-dispatch plus path-filtered push; no scheduled trigger was found. The latest retrievable slow-momentum artifact remains run #32 / artifact 14776180050; no newer run or artifact was verified.
- The F63 section above contains an earlier branch snapshot (9ad1a204). The live branch has since advanced to 76dcdb397e9b571b502f9867ca3cd44e35acfb7c; use this F64 entry for the current-head CI statement.
- No source, test, workflow, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order path was changed. No live order, Telegram message, merge, deployment, or strategy promotion occurred. No Android/Termux device execution is claimed.


## 2026-12-09 exact-head refresh — F66

### Repository and PR state
- Live PR #122 is open, draft, unmerged, and not mergeable. Head branch: `research/global-evidence-strategy-lab-20261112`; exact head SHA: `c766ae61dcbd5cf9560edf1ae13a5881909316aa` (commit message: `docs(research): correct exact-head CI link (F65)`). Base is `main` at `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- GitHub compare reports `diverged`: 386 commits ahead and 1,304 behind; merge base is `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Main comparison base currently resolves to `6ab9358f173af1bac7d04f1b36400a3e2cb4c13c`.
- The PR changes 82 files. Its changed-file set includes `.github/workflows/btc-10usd-paper.yml` (scheduled paper-ledger restore/save path) and `.github/workflows/deploy-dashboard-pages.yml` (Pages deployment). Neither was executed or modified. These remain explicit out-of-scope review blockers; keep the PR unmerged.

### Exact-head validation
- Push-triggered Termux Repository Audit [run #2341](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/48127632372) is associated with the exact head SHA above and concluded `success`.
- Its sole job, `Python syntax and unit tests`, reports successful completion for checkout, Python setup/version, compilation of tracked Python files, unit tests, and patch-whitespace check. The connector's job summary does not expose the unit-test count or duration; no count is inferred.
- No pull-request-event workflow run was returned for this exact SHA. No new historical research artifact is established by this audit run.

### Research workflow and artifact status
- The current `.github/workflows/slow-momentum-isolated-research.yml` has `workflow_dispatch` and path-filtered `push` triggers; it has no scheduled trigger. Its workflow code computes 8/12/16-week daily momentum variants, per-trial dataset-hashed manifests, bootstrap uncertainty, and a CSCV/PBO diagnostic limited to those three declared variants. The latest artifact content directly retrievable in the report remains the historical run #32 snapshot; no exact-head refresh is claimed.
- The current `.github/workflows/multi-strategy-isolated-research.yml` defines the isolated 17-candidate historical workflow. The current `rolling_walk_forward.py` implements expanding training windows, frozen next-block selection, fixed-candidate fold results, 1x/2x/3x cost scenarios, and descriptive regime attribution. Source presence is not evidence that this protocol has run on the current head. No exact-head 17-candidate Walk-Forward artifact was verified in this review.
- `strategy_family_evaluator.py` explicitly measures completed-close signals at next-open fills and subsequent open-to-open returns. Its fixed percentage fee/slippage model still omits spread, depth, impact, latency, partial fills, and intrabar path. The regime groups are attribution diagnostics, not independently executable portfolios.
- Historical 17-candidate Coinbase/Bitstamp rankings remain negative across all candidates in the previously verified reports. The least-negative RSI14 proxy is still not eligible (low trade count and negative risk-adjusted/absolute result). Do not promote based on relative ranking alone.
- Slow Momentum's last report values remain historical OOS evidence only; the three lookbacks have low closed-trade counts and negative absolute net returns. The 8/12/16-week PBO scope, when computed, covers only those three declared variants and is not a global repository trial count or an untouched holdout.
- Gold workflow remains explicitly GC=F continuous COMEX futures reference data. It is not XAUUSD spot. Broker-specific XAUUSD Bid/Ask, sessions/DST, contract size, commission, swap, and slippage data are still required before a spot evaluation can be considered valid.

### Actions and safety
- This F66 entry is documentation-only. No strategy source, evaluator, tests, workflow, paper ledger, balance, configured risk limit, schedule, credential, deployment setting, or order path was changed.
- No local research execution or new backtest is claimed; the connected GitHub interface provided read and audit evidence but no workflow-dispatch operation was used.
- No live order, Telegram message, merge, deployment, or strategy promotion occurred. No Android/Termux device execution is claimed.


## 2026-12-09 evening verification — F67

### Refreshed comparison and PR safety
- The audit file was fetched from the research branch before this update. Its recorded exact research head was `c766ae61dcbd5cf9560edf1ae13a5881909316aa` (F65).
- A fresh GitHub compare of `main...research/global-evidence-strategy-lab-20261112` reports **387 commits ahead and 1,309 behind**, status `diverged`, with merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The current main comparison SHA is `a5999f59ce585f21b279361ae7c87c2df7099433`. These values supersede the older 386/1,304 comparison in F66.
- PR #122 remains open and draft; the PR search returned no submitted reviews and no inline review threads. No merge or rebase was attempted.
- The compare confirms 82 changed files, including `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`. These operational paper-ledger/Pages workflow changes remain outside the isolated research scope and are a hard review blocker. Keep PR #122 unmerged until separately reviewed and safely separated.

### Exact-head CI and artifact check
- Exact research head checked: `c766ae61dcbd5cf9560edf1ae13a5881909316aa`.
- Push-triggered Termux Repository Audit [run #2341](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/48127632372) is associated with that exact SHA and has conclusion `success`.
- Its sole job reports success for checkout, Python setup/version, tracked Python compilation, unit tests, and patch-whitespace validation. The available job summary does not expose a test count or duration; none is inferred. The run has no uploaded artifacts.
- No pull-request-event or scheduled workflow run was returned for this SHA. In particular, no exact-head slow-momentum or 17-candidate historical artifact was verified.
- The slow-momentum workflow source still has manual dispatch and path-filtered push triggers, no `schedule` trigger. The latest retrievable slow-momentum artifact remains run #45076926886 / artifact #14776180050, created 2026-11-22; it remains available and unexpired at the time of this check. Its historical metrics are not a fresh Dec 9 evaluation.
- The current workflow definitions for slow momentum and the multi-strategy expanding-window evaluator are source evidence only; their presence does not prove those protocols ran on the current head.

### Simulator review and actions
- Current `rolling_walk_forward.py` is an expanding-window selector: candidates are ranked only on prior training history, and the chosen signal is frozen for the next contiguous test block. Its regime attribution is explicitly descriptive, not a separately executable regime portfolio. This does not cure fixed-cost execution assumptions.
- Current `ohlc_execution_lab.py` retains next-open signal execution, adverse gap handling, stop-first ambiguous collision treatment, and a conservative OHLC envelope. Its documented default stop fill at stop price cannot resolve intrabar gaps; the optional bar-low fill is only a pessimistic sensitivity. Neither path models real bid/ask, depth, impact, latency, partial fills, or tick paths.
- No confirmed source defect justified a runtime change in this review. This F67 entry is documentation-only; no tests or simulator code were changed. The exact-head CI above validates F65, not this F67 documentation commit.
- No workflow dispatch operation was available/used, and no new backtest or local test execution is claimed. No paper ledger, balance, configured risk limit, schedule, credential, deployment setting, or order path was changed. No live order, Telegram message, merge, deployment, or strategy promotion occurred. No Android/Termux device execution is claimed.



## 2026-12-10 exact-head refresh — F68

### Repository, PR, and CI
- Exact PR #122 head: `75846ae680df59725e72e8a437bce6bac4741802` (`docs(research): refresh Dec 9 evening verification and PR divergence`). PR remains open, draft, unmerged, and GitHub reports it is not mergeable; base branch is `main` at `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The PR reports 388 commits and 82 changed files.
- Fresh compare of `main...research/global-evidence-strategy-lab-20261112`: `diverged`, 388 ahead / 1,310 behind; merge base remains `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Current main comparison SHA is `377b7b04528cda1b341cab4fd6ff4475fd224fde`.
- Push-triggered Termux Repository Audit [run #2343](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/48371360616) is associated with the exact head SHA and concluded `success`. Its job and every listed step succeeded: checkout, Python setup/version, tracked Python compilation, unit tests, and whitespace check. The run summary exposes no test count or duration, so neither is inferred. It uploaded no artifact. No pull-request-event run was returned for this head.
- The preceding exact-head audit #2342 for F66 also concluded success; it is superseded by #2343 for current-head validation.

### Research workflow and artifact verification
- The current isolated multi-strategy workflow source was inspected. It declares all 17 candidate signals, 70/30 chronological OOS evaluation, 1x/2x/3x cost stress, matched buy-and-hold, three expanding-window folds, fixed-candidate fold ranking, regime attribution, manifests, and a dataset snapshot. It explicitly warns that the trailing 15% is not a pristine holdout because prior reports already exposed it.
- No run of `.github/workflows/multi-strategy-isolated-research.yml` was found among the latest 100 repository Actions runs for the research branch. The latest research-branch run in that listing is Termux audit #2343; the multi-strategy workflow was not executed on this head. Therefore no current-head 17-candidate ranking, walk-forward result, or dataset artifact is claimed.
- Historical multi-strategy artifact #16025614240 (run #47742183573) is attached to branch `main`, commit `2afc290349744e97cb3418c8061cc6ccd30e8e18`, not this research PR head. It must not be presented as a fresh result for F68.
- Slow-momentum workflow source was re-read. It is manual-dispatch plus path-filtered push, with no scheduled trigger. Artifact #14776180050 (run #45076926886) remains the latest retrievable report and is historical, dated 2026-11-22; its three-variant PBO scope is not a repository-wide trial census. No fresh slow-momentum report is claimed.
- The 17-candidate evaluator still uses completed-close signals, next-open exposure changes, and open-to-open returns. Its fixed fee/slippage proxy does not model venue spread, depth, impact, latency, partial fills, or tick-level path. The rolling selector's regime output is descriptive attribution, not separately executable regime portfolios; causal signal-builder behavior still requires prefix-invariance tests.

### Gold separation
- The current gold workflow was inspected. It downloads Yahoo Finance `GC=F` daily continuous COMEX futures reference data and applies three chronological OOS folds with 1x/2x/3x fixed cost proxies. It explicitly states this is not broker XAUUSD spot and omits broker Bid/Ask, swap/financing, markup, and session/holiday differences.
- No broker-validated XAUUSD spot artifact was verified in this run. GC=F results remain a separate futures-reference experiment and cannot qualify a spot strategy.

### Safety and actions
- This F68 entry is documentation-only. No evaluator, signal, workflow, test, paper ledger, balance, risk limit, schedule, credential, deployment setting, or order route was changed.
- The available GitHub connector exposes read operations and no workflow-dispatch action in this session; no manual research workflow was started. No local or Termux execution is claimed.
- Keep PR #122 unmerged: its 82-file diff still includes scheduled paper-ledger workflow and Pages deployment workflow changes outside this isolated research task. No merge, rebase, deployment, live order, Telegram message, or strategy promotion occurred.

## 2026-12-10 evening exact-head verification — F69

### Repository and PR state
- PR #122 head at review start: `7094151707a8ff385721562b94947b3b23566891`, commit message `docs(research): record Dec 10 exact-head evidence audit (F68)`. PR #122 is open, draft, unmerged, and GitHub reports `mergeable=false`; it contains 82 changed files.
- Fresh compare of `main...${branch}`: `diverged`, 389 commits ahead and 1,313 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The main tip returned by the compare is `cb1c9ac8b36884c1542c63ff1f39c765b317e05b`.
- The PR diff still includes `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`, alongside the existing main-branch shared paper engine and Pages deployment. This duplicate paper-ledger/schedule/deployment architecture remains a hard merge blocker; no workflow was dispatched and no operational workflow was changed.

### Exact-head CI
- Push-triggered Termux Repository Audit [run #2344](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/48423515390) is associated with exact head `7094151707a8ff385721562b94947b3b23566891` and concluded `success`.
- The sole job, `Python syntax and unit tests`, completed successfully. Its downloaded log confirms Python 3.13.18, tracked Python compilation success, **599 tests passed in 8.608 seconds**, and `git diff --check` success.
- Run #2344 has no uploaded artifacts. No pull-request-event run was returned for this SHA. This validates the exact F68 head, not this F69 documentation update.

### Slow-momentum artifact freshness
- The isolated slow-momentum workflow source was rechecked. It has `workflow_dispatch` and path-filtered `push` triggers, but no `schedule` trigger. The report code records a dataset hash, candidate trial manifests, block-bootstrap intervals, and CSCV/PBO scoped only to the three declared 8/12/16-week variants.
- GitHub still lists run #32 / artifact #14776180050 as available, size 59,052 bytes, created 2026-11-22 22:19:40 UTC, expiring 2026-12-22 22:19:39 UTC, digest `sha256:4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8`. Its head SHA is `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`, not the current PR head.
- No fresh slow-momentum run or artifact on the current head was found. Historical performance values must not be presented as a Dec 10 rerun.

### Simulator and evidence limits
- The inspected `ohlc_execution_lab.py` remains a conservative OHLC research simulator: next-open execution, adverse gap treatment, stop-first ambiguous intrabar collision, and an OHLC liquidation envelope. The default stop-price fill cannot resolve unobserved intrabar gaps; the optional bar-low fill is a pessimistic sensitivity, not a verified fill.
- Real bid/ask, order-book depth, volume-dependent market impact, partial fills, latency, and tick-level intrabar reconstruction remain absent. No source defect was established in this review, so no simulator runtime change was made.
- Historical slow-momentum results and previously retrieved BTC candidate reports remain historical evidence only. The slow-momentum artifact's PBO, if present, covers only its three declared variants; it is not a global experiment census or an untouched holdout.

### Actions and safety
- This F69 entry is documentation-only. It records current-head evidence and does not change signals, evaluators, tests, workflow triggers, paper accounts, ledgers, balances, risk limits, schedules, credentials, deployments, or order paths.
- The connected GitHub actions used in this review provide no workflow-dispatch operation; no isolated backtest was started. No local/Termux execution is claimed.
- No live orders, Telegram messages, merges, deployments, paper-ledger mutations, resets, or strategy promotions occurred.


## 2026-12-12 exact-head refresh — F70 / historical 17-candidate artifact verified

### Repository and current-head CI
- Research branch ref resolves to `ff7cc767cc39db7574171097f0f4fbf85951ff19`; latest commit message: `test: accept cursor mismatch as legacy journal integrity failure` (2026-12-11T18:47:22Z).
- PR #122 remains open, draft, unmerged; base is `main`; GitHub reports `mergeable=false`; 82 changed files.
- Fresh compare: `main...research/global-evidence-strategy-lab-20261112` is `diverged`, 391 commits ahead / 1,319 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Exact-head push audit [run #2346](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/48851153249) succeeded on `ff7cc767cc39db7574171097f0f4fbf85951ff19`. Downloaded job log confirms Python 3.13.18, compilation success, **599 tests passed in 7.510 seconds**, and `git diff --check` success. The run uploaded no artifacts. No new multi-strategy or slow-momentum run is associated with this current head.

### Historical multi-strategy artifact — corrected evidence status
A successful research-branch multi-strategy run does exist; it must not be described as absent. The newest such run exposed by the branch's recent-run listing is:
- Workflow [run #62](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280464657), completed successfully 2026-11-23T22:33:22Z.
- Artifact [whj-multi-strategy-research-62](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45280464657/artifacts/14869271782), 9,392,383 bytes, expires 2026-12-23T22:33:20Z, GitHub digest `sha256:721c71865c2e76f830db5867d4a4d62dc06ff1c7a70868ac0f1a7c9a5246760f`.
- Artifact downloaded and inspected directly. ZIP contains JSON report, candidate and walk-forward manifests, Markdown report, and compressed hourly dataset. Recomputed SHA-256 of the decompressed canonical dataset matched the report: `f3f4f857e54a402c98b03cf971f1a1aa00223c6912e0ea793bd6d31c30c554f9`.
- Artifact code commit: `a60685becdc5b7693fa461ee17b8bafea3e04f06` — this is an earlier research-branch commit, not current head `ff7cc767`.
- Data: Coinbase public BTC-USD hourly spot, 36,000 bars; 2022-10-15T22:00Z to 2026-11-23T21:00Z; 10,800 chronological OOS bars (70/30 split); 13 imputed hourly bars explicitly disclosed. No second-venue replication in this artifact.

### All 17 candidates — fixed-candidate expanding walk-forward ranking
The artifact evaluates three contiguous 3,600-bar test folds after a 19,800-bar initial training window. Each fold selects using only earlier training data, then freezes the selected candidate for the next test block. The selected candidate was `sma200_regime` in all three folds; its fold net returns were -8.3633%, -6.5015%, and -10.8447%, and fold excess returns versus matched buy-and-hold were -10.2724, -4.5936, and -3.9033 percentage points. The aggregate fixed-candidate ranking below evaluates each of the 17 candidates across those same folds; it is a historical diagnostic, not a pristine holdout.

| Rank | Candidate | 1x net % | 2x net % | 3x net % | Max DD % | Closed trades | PF | Sortino | WF status |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | RSI14 mean reversion | -1.3996 | -2.4301 | -3.4502 | 1.7534 | 14 | 0.4293 | -2.0188 | insufficient trades |
| 2 | Bollinger mean reversion | -9.4942 | -15.7850 | -21.6406 | 9.5319 | 96 | 0.3127 | -5.1198 | insufficient regime coverage |
| 3 | Volatility squeeze breakout | -11.5446 | -23.5286 | -33.8926 | 11.6377 | 194 | 0.4440 | -6.3872 | no pass |
| 4 | Z-score20 mean reversion | -12.4586 | -22.5376 | -31.4593 | 12.4826 | 163 | 0.4653 | -5.9001 | insufficient regime coverage |
| 5 | Donchian 55/20 breakout | -13.6953 | -26.0013 | -36.5563 | 13.6953 | 205 | 0.4220 | -7.1534 | insufficient regime coverage |
| 6 | Volume-confirmed breakout | -13.7162 | -27.8288 | -39.6371 | 15.3641 | 238 | 0.4936 | -6.3129 | no pass |
| 7 | RSI2 mean reversion | -19.2098 | -33.3805 | -45.0696 | 19.3199 | 257 | 0.3548 | -8.3127 | insufficient regime coverage |
| 8 | ATR channel breakout | -21.7734 | -39.1618 | -52.6895 | 22.6021 | 335 | 0.4150 | -8.6416 | no pass |
| 9 | SMA200 regime | -23.5841 | -35.0918 | -44.8699 | 25.3867 | 217 | 0.8726 | -3.9836 | insufficient regime coverage |
| 10 | Donchian 20/10 breakout | -23.6034 | -41.9948 | -55.9632 | 24.3218 | 367 | 0.4224 | -9.1031 | no pass |
| 11 | ROC120 momentum | -25.5372 | -37.9729 | -48.3353 | 27.1127 | 243 | 0.8408 | -4.5879 | insufficient regime coverage |
| 12 | ROC60 momentum | -27.9559 | -41.6091 | -52.6786 | 29.3271 | 280 | 0.8158 | -5.3130 | insufficient regime coverage |
| 13 | EMA12/26 trend | -32.5028 | -50.7500 | -64.0685 | 32.6872 | 420 | 0.8030 | -6.2002 | no pass |
| 14 | SMA20/50 trend | -31.5542 | -48.8824 | -61.8279 | 31.5542 | 389 | 0.7464 | -7.0549 | no pass |
| 15 | OBV trend confirmation | -38.8432 | -59.8567 | -73.6542 | 39.2200 | 561 | 0.7480 | -7.8659 | no pass |
| 16 | ROC20 momentum | -31.2885 | -49.0676 | -62.2507 | 31.3739 | 399 | 0.7630 | -6.8575 | insufficient regime coverage |
| 17 | Stochastic reversal | -41.7360 | -66.0825 | -80.2595 | 41.7360 | 721 | 0.2658 | -14.8384 | no pass |

- Fixed-candidate walk-forward ranking: **0/17 passed**. All 17 have negative 1x, 2x and 3x net returns; all Sortino values are negative. RSI14 is only the least-negative descriptive result and has 14 closed trades, below the 30-trade gate.
- CSCV/PBO was 0.085714 across 17 supplied candidate return streams, eight partitions, 35 splits and 10,792 used observations (7 newest observations trimmed). The selection metric is in-sample Sharpe. This is a conditional diagnostic on the already examined historical OOS segment; it is not a future-profit probability, does not account for undisclosed repository-wide trials, and does not create an untouched holdout.
- The artifact flags `live_orders=false`, `paper_ledgers_read_or_written=false`, and `promotion_status=NO_CANDIDATE_PROMOTED`.

### Slow momentum and gold
- Slow-momentum source still has manual dispatch plus path-filtered push and no schedule. Latest retrievable run remains [#32](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886), with historical artifact only; it is not a current-head rerun.
- The isolated XAUUSD parser/contract is present and covered by tests in the 599-test suite. It validates bid/ask, sessions, gaps, contract/cost assumptions, commission, swap and triple swap. No broker-verified XAUUSD bid/ask dataset or current-head spot backtest artifact was verified. GC=F remains a separate futures-reference path, not spot evidence.

### Safety and next step
- Current-head CI is green, but the 17-candidate performance artifact is from 2026-11-23 and code SHA `a60685be`, not the current 2026-12-11 head. No new performance run is claimed.
- The PR still adds `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml` among its 82 files. Together with the 391-ahead / 1,319-behind divergence, these remain explicit review/merge blockers.
- This F70 entry is documentation-only. No source, strategy, test, workflow, paper ledger, balance, risk limit, schedule, credential, deployment, or order path was changed. No workflow dispatch was available through the connected GitHub actions in this run. No live orders, Telegram messages, merge, or deployment occurred.
- Next research step: run the isolated 17-candidate workflow on the exact current branch head, archive its JSON + compressed dataset + manifests, and rerun prefix-invariance / fold-boundary checks against that same code/data snapshot. Keep all candidates unpromoted until a separate venue replication and a genuinely untouched final holdout are available.


## 2026-12-12 evening verification — F71 correction to F70 head record

The F70 section immediately above contains a stale branch-head statement. The live GitHub branch ref and PR #122 were re-fetched for this review; use the following current values instead:

- Research branch and PR #122 head: `7c0ae567c304701e5942af7b8615d56ce052b9be` (F70, documentation-only; parent `ff7cc767cc39db7574171097f0f4fbf85951ff19`). The F70 section's statement that the branch still resolves to `ff7cc767` describes its parent, not the current head.
- PR #122: open, draft, unmerged; GitHub reports `mergeable=false`; 82 changed files.
- Fresh GitHub compare: `main...research/global-evidence-strategy-lab-20261112` is `diverged`, 392 commits ahead / 1,322 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Exact-head push audit [run #2346](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/48892269649) ran on F70 commit `7c0ae567c304701e5942af7b8615d56ce052b9be` and succeeded. Its job log confirms Python 3.13.18, tracked Python compilation success, **599 tests passed in 6.864 seconds**, and `git diff --check` success. The run uploaded no artifacts.
- The earlier multi-strategy artifact remains historical: run #62 / artifact #14869271782 reports source code commit `a60685be`, not F70. Its GitHub artifact metadata was rechecked; no current-head performance rerun is claimed here.
- The isolated slow-momentum workflow source was rechecked: it is active, with manual dispatch and a path-filtered push trigger; it has no schedule. No slow-momentum run appeared in the latest 100 repository workflow runs inspected, so run #32 remains the last verified historical result. No new PBO or candidate performance result is claimed.

This F71 correction is documentation-only. It does not change simulator code, strategies, tests, workflow triggers, paper accounts, ledgers, balances, risk limits, schedules, credentials, deployments, or order paths. No workflow dispatch was performed; no dispatch action was available in the connected GitHub tools. No live orders, Telegram messages, merges, deployments, paper-ledger mutations, resets, or strategy promotions occurred.


## 2026-12-14 evening review — inspect the complete slow-momentum run #32 archive

The GitHub artifact archive was downloaded and its four members were inspected (JSON report, Markdown report, trial manifest, and compressed daily dataset). This is a reinspection of the 2026-11-22 historical run, not a new market-data evaluation or current-head result.

- Workflow run: [#32](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886); artifact [#14776180050](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/45076926886/artifacts/14776180050). GitHub reports 59,052 bytes, SHA-256 `4f0d2da12f0117c0a09fb5ec27dcfedc0d94e4ad473e8a4417ebac0368d2e2a8`, and expiry 2026-12-22. Artifact source commit is `f27c762ce52cb0c2bb714dfdd7d88d2f33890608`.
- Dataset: 1,499 complete UTC daily observations, 2022-10-15 through 2026-11-21; 13 imputed hourly candles disclosed. Dataset SHA-256: `0b8cf686acfb267bbb0cb400ae200608cd669aab8bd5d1aa556496d1bf4d30f6`.
- Normal-cost OOS: 56-day return -2.0545%, PF 0.7126, 15 trades, close-to-close DD 7.3557%, bootstrap 95% interval [-14.8577%, 15.2223%], top-1 winner share 87.2%; 84-day -7.2307%, PF 0.0948, 7 trades, DD 10.2742%, interval [-18.6284%, 5.6528%], top-1 share 77.2%; 112-day -11.0823%, PF 0.0423, 13 trades, DD 14.2412%, interval [-23.1379%, 1.3923%], top-1 share 41.7%.
- Matched 25% buy-and-hold OOS return: -11.1813%. Candidate returns at 2x costs: -3.1452%, -7.7005%, -11.9214%; at 3x: -4.2220%, -8.1672%, -12.7512% (56/84/112 days respectively).
- CSCV/PBO: 0.4 across only the three declared variants, six partitions and ten splits. The artifact itself warns this is a conditional selection-bias diagnostic on the already examined 30% OOS segment, not a future-profit probability and not a pristine holdout. Trial manifest says `selection_status=UNASSESSED`.
- Conclusion unchanged: all three normal-cost candidates have negative absolute OOS returns, fewer than the 30-trade screening minimum, and negative 2x/3x returns. No candidate is qualified or promoted. The 56-day result's relative advantage over a declining benchmark does not make it profitable.

The current workflow source still defines only `workflow_dispatch` and a path-filtered push trigger; no schedule is configured. The latest confirmed CI for the documented research line remains the successful Termux audit [#2348](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49007700146): the retrieved job log states Python 3.13.18, 599 tests passed in 9.166 seconds, and `git diff --check` passed. Its tested commit is `bc23abed2bf2055e67f474ca2db4e8f8aacbfaf1`; this does not validate this documentation commit.

This entry is documentation-only. No simulator, strategy, workflow, paper ledger, balance, risk limit, schedule, credential, deployment, or order path was changed. No live orders, Telegram messages, merges, paper-state mutations, resets, or promotions occurred.


## 2026-12-15 research review — current branch state and newer Main artifacts (F72)

This review separates research-branch validation from newer Main-branch performance artifacts; the latter are not attributed to PR #122.

### Exact GitHub state
- Research branch / PR #122 head: `42326faa03ae97461b98cf44375819c877d4a358` (documentation-only F72 parent is the previously audited `bc23abed2bf2055e67f474ca2db4e8f8aacbfaf1`).
- PR #122 remains open, draft, unmerged; GitHub reports `mergeable=false`, 82 changed files.
- Fresh compare against Main `a061ef7bbb3bc531e79ab76831f46569e4eaf87d`: diverged, 394 commits ahead / 1,333 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- Exact-head Termux Repository Audit [run #2349](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49363282662) completed successfully on F72. GitHub job steps show tracked Python compilation, unit tests, and whitespace check all succeeded. The connected run/job metadata did not expose the test summary count, so no count is asserted here.

### Newer 17-candidate BTC artifact on Main — not PR evidence
- Run [#33](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49259956417), artifact [#16737032701](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49259956417/artifacts/16737032701), branch `main`, code SHA `b34aa2262551ca2944ebf688a45fb8c718ba956f`.
- Artifact ZIP was downloaded and inspected directly. It contains the 17-candidate JSON report, Markdown report, 17-entry trial manifest, and dataset snapshot. GitHub artifact digest: `sha256:07a9d96493f298ca538fcb2ac4bee103ba3b8a77b70b75051f687ca305f8defb`.
- Coinbase BTC-USD: 36,000 hourly candles; 10,800 OOS candles; dataset SHA-256 `43a955c3403aa6a20e6710eb6fccf98d62922119c74437d277c03dc3ea6b6766`. Trial manifest records 17 candidates, the same code SHA, 70/30 chronological split, prior-close signals / next-open fills, 0.10% fee and 0.05% slippage per side, and explicitly says this is not rolling retraining.
- All 17 candidates have negative 1x, 2x and 3x OOS returns. The least-negative is RSI14: -1.36% at 1x (11 closed trades; periodic-return PF 0.3497; max DD 1.41%; exposure 0.1%); -2.17% at 2x; -2.98% at 3x. Its conditional 24-hour block-bootstrap 95% interval is [-3.33%, -0.02%]. Matched 25%-allocation buy-and-hold is -18.05% at 1x. This relative excess is not positive absolute performance and the 11 trades fail the 30-trade screen.
- Next candidates by the artifact's descriptive 1x ranking: Bollinger -7.95% (70 trades), Z-Score20 -9.95% (133), Volume Breakout -11.99% (226), Donchian55/20 -12.06% (176); all remain negative and fail absolute-return / PF promotion gates. The full 17-row table is in the linked artifact report.
- CSCV/PBO is explicitly not computed due partition constraints. The artifact sets promotion status to research-only / no candidate promoted.
- Important semantics: the report evaluates Boolean long/flat signal-state proxies, not complete textbook entry/exit systems for several named candidates. The audit's F14 warning remains in force. Fixed percentage fees/slippage do not model quoted spread, depth, market impact, latency, or partial fills.

### Gold artifact on Main — futures reference only
- Run [#33](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49262526285), artifact [#16739610704](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49262526285/artifacts/16739610704), code SHA `b34aa2262551ca2944ebf688a45fb8c718ba956f`. The ZIP was downloaded and the JSON report inspected directly; GitHub digest: `sha256:1f472cecf23145e20e118c79d0585db94d037b3d56c2c5d9587d548fcfb8cf2d`.
- Asset is explicitly **COMEX gold futures reference**, not broker XAUUSD spot. 2,514 daily candles, 2016-12-14 through 2026-12-11; dataset SHA-256 `4169333e9ce5c93cc927eef3ea9751998fdf0d8ab8af169bda199d07fbebdc46`.
- Three OOS folds are present. ATR-filtered EMA50/200 returns at 1x: +2.8648% (4 trades), +3.5264% (7 trades), -1.3863% (9 trades). At 2x: +2.6945%, +3.1603%, -1.7413%; at 3x: +2.5247%, +2.7959%, -2.0948%. It loses to matched buy-and-hold in fold 2 (+3.53% versus +17.55%) and fold 3 (-1.39% versus +1.89%); all folds have fewer than 30 trades. The plain EMA50/200 variant also turns negative in fold 3.
- The OHLC report discloses next-bar-open execution, stop-first collision handling, fixed fee/slippage, and the limitation that OHLC does not reconstruct tick paths. These small samples do not qualify a gold strategy and cannot establish XAUUSD spot performance.

### Slow momentum
- The complete run #32 archive was inspected and recorded in the preceding 2026-12-14 entry: 1,499 UTC daily rows, 13 imputed hourly bars, all three 56/84/112-day OOS candidates negative, with 15/7/13 closed trades. No current-head slow-momentum rerun is established by this review. Workflow remains manual dispatch plus path-filtered push; no schedule.

### Decision and next step
- BTC status remains **0/17 qualified**. The newer Main artifact improves the matched relative result because its OOS benchmark declined, but no candidate has positive absolute net return or sufficient trade count.
- Gold status remains **no qualified candidate**; the latest artifact is COMEX futures reference data and sparse OOS folds, not XAUUSD spot.
- PR #122 remains unsafe to merge as composed: its diff includes scheduled paper-ledger workflow `.github/workflows/btc-10usd-paper.yml` and dashboard deployment workflow `.github/workflows/deploy-dashboard-pages.yml`. The branch is also substantially behind Main. Do not merge or deploy.
- Next research step: rerun the 17-candidate protocol on the exact current research head with frozen signal definitions, explicit entry/exit state machines, prefix-invariance tests, a new untouched chronological holdout, and a matched Bitstamp replication on the same timestamps. Keep Main-only artifacts clearly segregated from PR results.

This F72 entry is documentation-only. No source strategy, evaluator, simulator, workflow, schedule, paper balance/ledger, risk limit, credential, deployment, or order path was changed. No live orders, Telegram messages, paper-state mutations, resets, merges, or promotions occurred.


## 2026-12-16 follow-up — verify Dec 15 Main artifacts against current research PR

This entry records a fresh artifact review performed on 2026-12-16 Baghdad time. It deliberately separates Main workflow evidence from PR #122 evidence.

### Repository and PR state

- PR [#122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122) is open, draft, unmerged, and reported non-mergeable.
- PR head at review: `a89e9c93b16ed873e474f9726550f00bb20d9784`; parent `ebdd44bc3eea0944f2c0debd0fd5dd9bad8294cf`.
- PR updated 2026-12-15 18:18:19 UTC; 83 changed files; 396 commits in PR metadata.
- Termux Repository Audit run [#49613198282](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49613198282) completed successfully on that PR head. Its job log confirms 599 tests passed in 8.034 seconds, Python compilation passed, and `git diff --check` passed. This is repository CI evidence, not a rerun of the historical strategy evaluator.

### Latest retrieved Bitcoin artifact — Main only

- Workflow [Daily BTC Multi-Strategy Research run #49583289038](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49583289038), artifact [#16900442609](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49583289038/artifacts/16900442609), created 2026-12-15 16:01 UTC on Main commit `f9f5988908c8d55b909b470c9f674170a2411118`.
- Artifact ZIP was downloaded and inspected directly. It contains `btc_strategy_universe_report.json`, `btc_strategy_universe_report.md`, and `btc_strategy_trial_manifest.json`.
- 36,000 Coinbase BTC-USD hourly candles; 10,800 OOS candles; 17 candidates; dataset SHA-256 `c724ace17e8cd405dd9535db7f5a250a7676623f75cc03d14580e2186dda71fe`; 25% allocation cap; 70/30 chronological split; next-open execution; stated fee 0.10% and slippage 0.05% per side.
- All 17 candidates have negative OOS net returns at 1x. The descriptive 1x ranking is: RSI14 -1.36% (11 trades), Bollinger -7.95% (70), Z-Score20 -9.95% (133), Volume Breakout -11.99% (226), Donchian 55/20 -12.06% (176), Volatility Squeeze -12.73% (196), RSI2 -16.27% (215), SMA200 -17.08% (181), ROC60 -17.52% (215), ROC120 -18.20% (198), ATR Channel -18.74% (305), Donchian 20/10 -19.70% (336), ROC20 -20.23% (319), SMA20/50 -25.65% (362), EMA12/26 -26.33% (369), OBV -34.54% (547), Stochastic -40.88% (698).
- RSI14 remains the least-negative candidate at 2x (-2.17%) and 3x (-2.98%); all 17 remain negative at each cost level. RSI14 periodic-return PF is 0.3497 and maximum close-to-close DD is 1.41%. Its 95% circular moving-block bootstrap interval is [-3.20%, -0.03%] (1,000 samples, 24-hour blocks). The interval is conditional on this OOS series and does not establish future profitability.
- CSCV/PBO is not computed because of partition constraints. The report expressly says this is one 70/30 chronological experiment, not rolling walk-forward retraining. The report's trial manifest records only the 17 variants in that workflow and marks selection status UNASSESSED.
- Important semantic limitation remains: these are Boolean long/flat signal-state proxies, not complete textbook implementations of all named strategies. The cost model is fixed percentage fee/slippage, not quoted spread, depth, impact, latency, or partial fills. The Main artifact is not a PR-head evaluation.

### Latest retrieved gold artifact — Main only, COMEX reference

- Workflow [Daily Gold Research run #49586338959](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49586338959), artifact [#16902164394](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49586338959/artifacts/16902164394), created 2026-12-15 16:13 UTC on Main commit `f9f5988908c8d55b909b470c9f674170a2411118`.
- ZIP and Markdown/JSON report inspected directly. Source is Yahoo Finance GC=F COMEX gold futures reference, 2,514 daily bars from 2016-12-15 to 2026-12-14; dataset SHA-256 `92274fdb2b471f4c9e4759bb098781481ce4a4f63dee48e21a702929b25a5be2`.
- ATR-filtered EMA50/200 returns by three OOS folds: +2.8648% (4 trades), +3.3208% (7), -1.3863% (9) at 1x; +2.6945%, +3.0204%, -1.7413% at 2x; +2.5247%, +2.7211%, -2.0948% at 3x.
- It underperforms matched 25% buy-and-hold in folds 1 and 2: fold 2 is +3.3208% versus +17.1630%; fold 3 is -1.3863% versus +2.0418%. Every fold has fewer than 30 trades. These futures-reference results do not validate broker XAUUSD spot execution.
- The report describes next-bar-open fills, stop-first same-bar collision, fixed fee/slippage and an OHLC high/low envelope; it does not reconstruct tick paths or actual broker spreads/commission/financing.

### Slow-momentum status

The research-branch workflow `.github/workflows/slow-momentum-isolated-research.yml` was inspected at this PR head. It remains manual-dispatch plus path-filtered push (no schedule), and its report generation includes a daily snapshot, three candidate trial manifests, OOS block-bootstrap diagnostics, and optional CSCV/PBO only when partition constraints permit. No newer isolated slow-momentum workflow artifact was verified in this review; prior run #32 remains the latest verified performance report. Do not infer a fresh result from the workflow definition or unrelated Main runs.

### Decision

- Bitcoin: **0/17 qualified**. RSI14 is only the least-negative descriptive candidate, with 11 trades and negative absolute return at 1x/2x/3x. No strategy is selected.
- Gold: no qualified candidate; GC=F futures reference is not broker XAUUSD spot and sample sizes are sparse.
- PR #122 remains unmerged. Its PR diff must be reviewed for unrelated scheduled paper-ledger and deployment workflows before any future merge consideration.
- Next: run the full 17-candidate and Bitstamp protocols on the exact current research head, compare only shared timestamps with venue-specific costs, and preserve a new untouched final holdout. Separately acquire a non-secret historical XAUUSD Bid/Ask export plus documented broker contract/session/commission/swap assumptions before a spot backtest.

This entry is documentation-only. No strategy source, evaluator, simulator, workflow, schedule, paper ledger/balance, risk limit, credential, deployment, or order path was changed. No live orders, Telegram messages, account resets, merges, or promotions occurred.


## 2026-12-16 evening verification — current research head

### Repository and PR
- Research branch head at review: `c5e92d957aa8ba59417a9c553670cd38e571e348` (commit message: `docs(research): record Dec 15 verified BTC and gold artifacts`, 2026-12-15 22:26:39 UTC).
- PR [#122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122) remains open, draft, unmerged, and GitHub reports `mergeable=false`. Its current head matches the research branch head. The PR contains 83 changed files.
- Latest Main commit inspected: `25b0abc0fa1d75aa68e23f66ee6547e6532a5bfd` — chore: update shared 00 paper portfolio snapshot (2026-12-16T17:36:57Z). Branch comparison: 397 commits ahead and 1342 behind; merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- The PR diff includes `.github/workflows/btc-10usd-paper.yml`, which schedules an hourly workflow, restores/saves a persistent paper ledger, writes dashboard snapshots, and deploys Pages. This is operational stateful behavior inside the research PR and remains a merge blocker. It was inspected, not executed or modified.

### Exact-head CI
- Termux Repository Audit [run #49663120562](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49663120562) tested the exact branch head `c5e92d957aa8ba59417a9c553670cd38e571e348` and completed with conclusion `success`.
- The sole job, `Python syntax and unit tests`, completed successfully. Its decoded log confirms **599 tests passed** in **8.602 seconds**, followed by successful `git diff --check`. The workflow runner used Python 3.13.18. No artifacts were uploaded.
- This is repository CI, not a new historical strategy evaluation.

### Slow-momentum workflow and artifact
- The current workflow file remains active, triggered by manual dispatch and path-filtered pushes to this research branch; it has no scheduled trigger. It uses public Coinbase BTC-USD hourly candles aggregated to complete UTC daily bars, dataset hashing, three candidate manifests, bootstrap uncertainty and conditional CSCV/PBO diagnostics. The YAML explicitly labels the three OOS blocks as chronological subperiods, not rolling walk-forward retraining; the PBO scope is only the three declared variants on the 30% OOS segment and does not restore an untouched final holdout.
- No newer isolated slow-momentum run/artifact was verified for the current head. Historical run #32 and artifact #14776180050 remain the last directly verified slow-momentum result in this audit; its prior results must not be presented as a December 16 rerun.

### Simulator review
- Current `ohlc_execution_lab.py` and `tests/test_ohlc_execution_lab.py` were fetched. The implementation documents next-bar-open execution, adverse opening-gap fills, stop-first ambiguous collisions, separate close-to-close and OHLC-envelope drawdown, and the bar-low option as a pessimistic sensitivity bound rather than a predicted fill.
- Existing deterministic tests cover next-open timing, gap fills with costs, same-bar stop/target ordering, wick drawdown, realized stop-loss drawdown, allocation cap and validation failures.
- The model still has no measured bid/ask, depth, market impact, partial-fill, latency, or tick-path reconstruction. No confirmed source defect justified changing execution logic in this review.

### Decision and pending work
- No source/runtime change was justified. This review is documentation-only; no strategy, simulator, workflow, paper state, risk limit, schedule, credentials, deployment, or order path was changed.
- Next: build a separate offline execution-cost research module using timestamped bid/ask and depth observations, with deterministic tests for spread crossing, participation caps, partial fills, and latency assumptions. Keep it disconnected from paper accounts and execution pathways. Then run the frozen 17-candidate protocol on the exact current research head with a genuinely untouched final holdout and venue-matched data.
- PR #122 stays unmerged; no strategy is promoted.

Safety: no live orders, exchange secrets, Telegram messages, paper-ledger or balance changes, resets, risk-limit/schedule changes, workflow dispatches, deployments, or merges occurred. No Android/Termux execution is claimed.

## 2026-12-18 Baghdad verification — F73

### Repository / PR / CI separation
- PR [#122](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/pull/122) is still **open, draft, unmerged, mergeable=false**. Exact PR head: 5bd348e0cd397c49a8d8743a9fed79071b4b6147; base main at d1890f30b383bcae1ae07dbb5b09a1f46067c9fb; 398 commits, 83 changed files (+13,088/-8). Current comparison against Main tip fdd768ca9401cd96c6919a16f0a6ccb2e4b13f8c: **398 ahead / 1,357 behind**, status diverged. Do not merge/rebase wholesale.
- Exact-head Termux Repository Audit [run 49867180953](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49867180953) on the PR head completed successfully: 599 tests, tracked Python compilation, and git diff --check passed. This validates the repository test suite at that commit, not a fresh BTC/Gold evaluation.
- Recent Main operational commits include fdd768ca (office-cycle handoff), 3338e25b (shared paper snapshot), and 11c35273 (read-only Hyperliquid report). They are not research-branch commits and were not copied into the PR.

### Newest BTC 17-candidate artifact — Main only
- Workflow [WHJ Daily BTC Multi-Strategy Research #36](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49958310269), source code commit 78b189093c5589f0f0768864a17df5d6698c232a, artifact [whj-multi-strategy-research-36 / 17073121814](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49958310269/artifacts/17073121814). Job succeeded and uploaded a 7,702,525-byte ZIP; GitHub artifact digest sha256:3af6e32d8762078f5f35f38ca23e26e5328083384c712f429b36294581e73c6c.
- The ZIP was downloaded and its JSON/Markdown/manifest inspected. Coinbase BTC-USD hourly spot: 36,000 bars, 10,800 OOS bars, chronological 70/30 split; dataset SHA-256 01f27362c1b7152e24ae2bb321580c82fdf386e59bbfc3314de7136e078713e7; fee 0.10% and slippage 0.05% per side, 25% allocation cap. Manifest has 17 candidate trials, tied to run 49958310269 and the same dataset hash.
- The report is a single chronological 70/30 experiment, **not rolling walk-forward**. CSCV/PBO is null (partition constraints); no untouched holdout is claimed. It uses the V1 Boolean long/flat signal-state proxies, not fully canonical entry/exit systems. Costs omit observed spread, depth, market impact, latency and partial fills.
- All 17 candidates are negative at 1x, 2x and 3x. 1x ranking (net return / max open-to-open DD / periodic PF / hourly annualized Sharpe / closed trades):
  1. RSI14: -1.363% / 1.411% / 0.350 / -1.888 / 11
  2. Bollinger: -7.945% / 7.965% / 0.281 / -4.352 / 70
  3. Z-Score20: -9.948% / 9.948% / 0.446 / -4.450 / 133
  4. Volume Breakout: -11.989% / 11.989% / 0.542 / -3.848 / 226
  5. Donchian 55/20: -12.058% / 12.058% / 0.418 / -4.785 / 176
  6. Volatility Squeeze: -12.729% / 12.798% / 0.367 / -6.267 / 196
  7. RSI2: -16.267% / 16.303% / 0.363 / -6.291 / 215
  8. SMA200: -17.084% / 19.320% / 0.890 / -2.341 / 181
  9. ROC60: -17.521% / 19.745% / 0.866 / -2.645 / 215
  10. ROC120: -18.195% / 20.023% / 0.867 / -2.685 / 198
  11. ATR Channel: -18.742% / 18.742% / 0.459 / -5.513 / 305
  12. Donchian 20/10: -19.705% / 19.705% / 0.476 / -5.635 / 336
  13. ROC20: -20.231% / 21.456% / 0.821 / -3.327 / 319
  14. SMA20/50: -25.647% / 27.456% / 0.787 / -4.139 / 362
  15. EMA12/26: -26.328% / 28.517% / 0.831 / -3.721 / 369
  16. OBV: -34.545% / 36.106% / 0.761 / -5.400 / 547
  17. Stochastic: -40.701% / 40.788% / 0.295 / -11.252 / 698
- Matched 25%-allocation buy-and-hold is -18.730% at 1x (and -18.761% / -18.791% at 2x / 3x). Relative excess does not turn negative absolute strategy returns into profit. Top-five 1x block-bootstrap 95% intervals are all below zero; RSI14 [-3.27%, -0.05%], Bollinger [-11.48%, -4.73%], Z-Score20 [-14.15%, -5.91%], Volume Breakout [-16.93%, -6.37%], Donchian55/20 [-15.99%, -7.78%] (1,000 circular 24-hour-block samples, conditional on this OOS stream, not multiple-testing adjusted).
- Decision: **0/17 qualified**. RSI14 is least-negative only; its 11 trades are below the 30-trade screening gate and PF/Sharpe are below 1/0.

### Newest gold artifact — Main workflow, COMEX futures proxy only
- Workflow [WHJ Daily Gold Research #36](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49962306089), artifact [whj-xauusd-gold-36 / 17074737865](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/49962306089/artifacts/17074737865); job and all five gold test groups/evaluation/upload steps succeeded. Artifact ZIP digest sha256:962601f6ae6c4d3fe70b255158cefb20c5a2f85924d0ba5a1a10b5cf20d3fc39.
- Downloaded JSON confirms 2,515 Yahoo Finance GC=F daily candles, 2016-12-16 through 2026-12-16; dataset SHA-256 9d5b952346d18b2430b57d6fd066e702af03736e3a46e0e1b05527c31cb80650. Three OOS folds contain 377, 377 and 378 daily bars respectively. This is COMEX continuous-futures reference data, **not XAUUSD spot / broker Bid-Ask**.
- ATR-filtered EMA50/200 at 1x: fold returns +2.8648% (4 trades), +3.3208% (7), -1.3863% (9); matched 25% buy-and-hold +2.7194%, +16.8051%, +1.8041%. At 2x: +2.6945%, +3.0204%, -1.7413%; at 3x: +2.5247%, +2.7211%, -2.0948%. Every fold has fewer than 30 trades; fold 2 materially lags buy-and-hold and fold 3 is negative. No gold candidate qualifies. Actual broker spread, financing/swap, commission, markup, sessions and market impact remain unmodelled.

### Slow momentum and research-office execution
- Re-fetched the slow-momentum workflow: manual dispatch plus path-filtered push; **no schedule**. It writes a dataset snapshot and trial manifest, but its three chronological OOS subperiods are not rolling retraining. Latest directly evidenced isolated artifact remains run #32 / artifact #14776180050 (older historical sample); no new slow-momentum artifact was verified for the current PR head.
- AI Research Office Nightly Plan [#323](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50146777645), artifact [17160475118](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50146777645/artifacts/17160475118), was downloaded and inspected. It records 24 tasks, 10 inventories collected, 14 blocked, executed_research_tasks=0, plan_only_tasks=24, provider NOT_CONFIGURED, zero provider calls. A successful office-plan workflow is not quantitative research execution.
- The open Issue [#173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) explicitly requires a deterministic offline research worker and, before any future candidate success claim, at least 100 closed isolated forward trades, positive cumulative net PnL after costs, PF >1.2, DD <10%, and no unresolved data/risk failures. Shared paper-wallet entries blocked by RISK_PAUSED must not be used to manufacture this sample.

### Decision / next concrete step
- Keep PR #122 open and unmerged; its diff still includes the scheduled persistent paper-ledger workflow and Pages deployment workflow. No operational workflow was dispatched.
- Next: make the deterministic offline quant worker a concrete, separately tested research task from Issue #173; first consume an immutable public OHLC snapshot, validate timestamp continuity/completed-bar cutoff, execute all 17 frozen signal proxies with 1x/2x/3x costs and fixed walk-forward folds, emit machine-readable trade/equity records, and prove prefix-invariance. Then upgrade proxy definitions to explicit frozen entry/exit state machines before describing them as canonical strategies. For gold, require a non-secret historical broker XAUUSD Bid/Ask export plus contract/session/commission/swap metadata; do not substitute GC=F.
- This F73 update is documentation-only. No local project checkout was available, so no local tests are claimed. No source/runtime code, paper ledger/balance, risk limit, schedule, credential, deployment, or order path was changed. No live orders, Telegram messages, resets, merges or strategy promotions occurred.


### 2026-12-19 daily verification — Coinbase BTC run #37 and gold workflow failure

This entry records the latest main-branch scheduled research evidence available at this audit. It does not represent a new evaluation on this PR head.

#### BTC 17-candidate run #37

- Workflow: [WHJ Daily BTC Multi-Strategy Research, run 50201379153](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50201379153).
- Artifact: [whj-multi-strategy-research-37, ID 17183864088](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50201379153/artifacts/17183864088). The ZIP was downloaded and its Markdown report, JSON report, and trial manifest were inspected directly.
- Run/code commit: `cffdf31e5d84a6aa94ad0fe43c025b323a9e60a5`; branch head at this audit remains `8f131f0a8dfb36bc53375151d231aef25e6aa491`.
- Coinbase public BTC-USD spot; 36,000 hourly candles, 10,800 OOS candles / 10,799 open-to-open periodic returns; 17 declared candidates; 70/30 chronological split.
- Canonical dataset SHA-256: `b8c0da7c58845e90d04658291229918ae946f1f83f87b5d9a1ec578cf2db6337`.
- The manifest records 17 candidate trials with parameters, source, data hash, code SHA, run ID and protocol. The protocol is explicitly a single 70/30 chronological test, not rolling retraining. CSCV/PBO was not computed because of partition constraints. No untouched final holdout is evidenced.
- Costs: 0.10% fee plus 0.05% slippage per side at 1x, both multiplied for 2x/3x; 25% allocation cap. This is a fixed-cost sensitivity model, not spread/depth/market-impact/latency/partial-fill execution.
- Artifact flags: `promotion_status=NO_CANDIDATE_PROMOTED`, `live_orders=false`, `paper_ledgers_read_or_written=false`.

OOS descriptive ranking at 1x (net return; matched benchmark was -18.51% for all candidates):

| Rank | Candidate | Net return | Close-to-close DD | Period PF | Closed trades |
|---:|---|---:|---:|---:|---:|
| 1 | RSI14 mean reversion | -1.36% | -1.41% | 0.350 | 11 |
| 2 | Bollinger mean reversion | -7.95% | -7.97% | 0.281 | 70 |
| 3 | Z-Score20 mean reversion | -9.95% | -9.95% | 0.446 | 133 |
| 4 | Donchian 55/20 proxy | -12.06% | -12.06% | 0.418 | 176 |
| 5 | Volume-confirmed breakout proxy | -12.28% | -12.28% | 0.535 | 227 |
| 6 | Volatility squeeze proxy | -12.73% | -12.80% | 0.367 | 196 |
| 7 | RSI2 mean reversion | -16.27% | -16.30% | 0.363 | 215 |
| 8 | SMA200 regime | -17.08% | -19.32% | 0.890 | 181 |
| 9 | ROC60 momentum | -17.52% | -19.75% | 0.866 | 215 |
| 10 | ROC120 momentum | -18.20% | -20.02% | 0.867 | 198 |
| 11 | ATR channel proxy | -19.14% | -19.14% | 0.453 | 307 |
| 12 | Donchian 20/10 proxy | -19.95% | -19.95% | 0.475 | 338 |
| 13 | ROC20 momentum | -20.23% | -21.46% | 0.821 | 319 |
| 14 | SMA20/50 trend | -25.97% | -27.77% | 0.786 | 362 |
| 15 | EMA12/26 trend | -26.46% | -28.52% | 0.831 | 369 |
| 16 | OBV trend proxy | -34.64% | -36.11% | 0.762 | 547 |
| 17 | Stochastic reversal pulse | -40.65% | -40.78% | 0.295 | 696 |

The top-five 24-hour circular moving-block bootstrap intervals (1,000 samples) were all below zero: RSI14 [-3.15%, -0.11%], Bollinger [-11.62%, -4.79%], Z-Score20 [-14.28%, -6.32%], Donchian55 proxy [-15.87%, -8.02%], volume-confirmed proxy [-16.57%, -7.23%]. These are conditional intervals on the selected OOS segment and are not multiple-testing adjusted.

RSI14 remained the least-negative candidate, not a profitable candidate: 11 closed trades, periodic PF 0.3497, period Sharpe -1.888 and Sortino -2.069. Its net return was -1.36%, -2.17% and -2.98% at 1x/2x/3x. The report marks PBO uncomputed. The full report's descriptive ranking is not a promotion decision; all 17 candidates lost at all three cost levels.

The JSON report also confirms that these are the exact implemented boolean long/flat signal-state proxies. The F14 semantic warning remains: several names (notably Donchian 20/10, Donchian 55/20, stochastic, squeeze and volume confirmation) do not yet encode canonical independent entry and exit state machines. Therefore the table ranks the tested proxies, not definitive textbook systems.

#### Gold run #50203692515 — failed evaluation, no new artifact

- Workflow: [WHJ Daily Gold Research, run 50203692515](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50203692515), on main commit `85425dcc509b49989632b24135effa26a3b782c9`.
- Checkout, Python setup, and all four test groups completed successfully.
- The step **“Evaluate GC=F daily historical folds” failed**; report upload was skipped and the run produced no artifact.
- The available Actions job metadata does not expose the step's stderr/log, so the exact runtime exception is unknown. Do not infer whether the cause was Yahoo availability, data validation, or fold sizing. Re-run only after obtaining the step log or diagnosing the source in a safe isolated environment.
- This workflow uses Yahoo GC=F futures-reference data, not broker XAUUSD spot. No XAUUSD Bid/Ask broker export or complete broker session/commission/swap specification is present. No spot result is claimed.

#### Research-branch CI and PR state

- Research branch head verified by GitHub: `8f131f0a8dfb36bc53375151d231aef25e6aa491` (F73).
- [Termux Repository Audit run 50176782123](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50176782123) completed successfully on that exact head; compile, unit-test and whitespace steps succeeded. The connector exposed step conclusions but not the unit-test count in this run, so no exact count is asserted here.
- PR #122 remains open, Draft, unmerged and not mergeable; 399 commits, 83 changed files; base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`.
- The PR still contains the scheduled persistent paper-ledger and Pages deployment workflows described above. Keep it unmerged and do not dispatch operational/deployment workflows.

#### Next actions

1. Resolve the exact failure log for gold run #50203692515; do not change data assumptions merely to force a green run.
2. Reconcile the current BTC run #37 against Bitstamp on an identical UTC interval and identical immutable candle protocol; the older Bitstamp replication is not a same-date comparison.
3. Freeze explicit entry and exit state machines for all 17 candidates, with transition tests, before calling them canonical strategies.
4. Add a predeclared rolling train/select/test protocol and a truly untouched final holdout; retain fixed 1x/2x/3x stress and benchmark matching.
5. Continue to label all existing BTC and GC=F results historical research, not forward paper performance. Require broker-exported XAUUSD Bid/Ask data and DST/session/cost metadata before a spot evaluator is run.

This entry is documentation-only. No strategy, paper account, balance, risk limit, schedule, credential, deployment or order path was changed. No live orders, ledger writes, Telegram messages, resets, merges or promotions occurred.


### 2026-12-19 research-head CI reconciliation

- GitHub PR #122 currently points to research branch head `1b4af6990254a713ee973c324725cb8481cc70f8` (commit message: `docs(research): record Dec 19 BTC artifact and gold run failure`). This supersedes the older F73 head reference in the preceding daily entry; the older main-branch BTC artifact evidence remains separate from this PR-head validation.
- Exact-head [Termux Repository Audit run 50405799891](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50405799891) completed successfully on this commit. Its actual job log reports **599 tests passed** in 8.810 seconds; tracked Python compilation and `git diff --check` also passed. No artifacts were uploaded by this audit.
- The latest PR metadata remains open, draft, unmerged and not mergeable; base is `main`, base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`, and 83 files are changed. No review submissions or inline review threads were returned.
- The simulator source `ohlc_execution_lab.py` remains explicitly disconnected from exchange, paper-ledger, wallet, schedule and order pathways. It still uses fixed per-side fee/slippage, next-bar-open entries, adverse opening-gap handling and stop-first ambiguous intrabar ordering. Its OHLC high/low drawdown is an envelope, not tick-path reconstruction; spread, depth, impact, partial fills and latency remain unmodelled.
- The slow-momentum workflow remains manually dispatchable and path-filtered, with no scheduled trigger. No new slow-momentum artifact for this PR head was identified in the exact-head push-run query. Historical report figures must not be relabelled as a current-head evaluation.
- No runtime source or test change was justified by this review. This entry is documentation-only; no paper ledger, balance, risk limit, schedule, credential, deployment or order path was changed. No live orders, Telegram messages, resets, merges or strategy promotions occurred.


### 2026-12-20 evening verification — current PR head and BTC run #39

- GitHub PR #122 head verified as `db44cb7756f8f271be4c563ac50ba4d4620af303` (commit: `test(research): cover malformed forming GC=F daily bar`). PR remains open, draft, unmerged and not mergeable; base `main`, base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`, 83 changed files. No submitted reviews or inline review threads were returned.
- Exact-head push workflows: [Termux Repository Audit #50549552449](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552449) and [GC=F Gold Daily Research #50549552450](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450) both completed successfully. The audit job log reports **600 tests passed** in 9.169 seconds; tracked Python compilation and `git diff --check` passed. The gold job's test and GC=F evaluation steps passed and artifact `whj-gc-f-gold-21` (ID 17334083065) was uploaded. This is GC=F futures-reference research, not broker XAUUSD spot evidence.
- Latest main-branch BTC universe run inspected: [run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439), source commit `be973c53eb46d3cd906ce1b40d4d5b0e1b837ed2`; artifact [`whj-multi-strategy-research-39`, ID 17339118199](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439/artifacts/17339118199) was downloaded and its Markdown report, JSON report and trial manifest inspected. It records 36,000 Coinbase BTC-USD hourly candles, 10,800 OOS candles, dataset SHA-256 `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`, 17 declared proxy candidates, 1x/2x/3x fixed fee/slippage stress, `promotion_status=NO_CANDIDATE_PROMOTED`, and PBO not computed (partition constraints). All 17 candidate net OOS returns are negative at each of 1x, 2x and 3x costs. At 1x, RSI14 is least negative at -1.36% versus matched buy-and-hold -16.85%; it has 11 closed trades and periodic PF 0.350. This is descriptive relative outperformance, not positive absolute performance or qualification. The bootstrap interval for RSI14 is [-3.08%, 0.01%], conditional on this OOS segment.
- The run #39 protocol is a 70/30 chronological split with next-open fills and matched buy-and-hold; it is not rolling retraining and no untouched final holdout is evidenced. Several strategy names remain boolean long/flat proxies rather than canonical independent entry/exit state machines. The report is main-branch evidence, not an evaluation of this PR head.
- The slow-momentum workflow definition was rechecked at the PR head. It remains manual-dispatch and path-filtered, with no scheduled trigger. No new slow-momentum run/artifact was found in the latest 100 Actions runs inspected; the last fully inspected slow-momentum artifact remains historical. No new 8/12/16-week performance claim is made.
- The OHLC simulator and tests were rechecked. Next-open execution, adverse gap treatment, stop-first collisions and OHLC high/low drawdown envelope are implemented and tested; fixed fees/slippage still omit measured spread, depth, market impact, partial fills, latency and tick-level paths. The envelope is not tick reconstruction.
- Issue [#173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) remains open. The office worker's tests and source still explicitly describe repository inventory/planning, with `executed_research_tasks=0`; successful office planning runs must not be represented as quantitative research execution.
- No source/runtime change was justified in this review. This audit update is documentation-only. No paper ledger/balance, risk limit, schedule, credential, deployment or order path was changed; no workflow was dispatched, no live orders or Telegram messages were sent, and no merge or strategy promotion occurred.

#### Next safe steps

1. Build the separate deterministic offline quant worker from Issue #173: immutable public snapshot, timestamp/completed-bar validation, frozen entry/exit state machines, matched benchmark and 1x/2x/3x costs, machine-readable trades/equity, and prefix-invariance tests.
2. Add a realistic execution-cost research layer only when timestamped bid/ask and depth data are available; keep missing liquidity data explicitly unknown rather than inventing fills.
3. Obtain a fresh isolated slow-momentum artifact on a pinned code/data revision before making any new momentum claim.
4. Keep PR #122 unmerged until its scheduled persistent paper-ledger and dashboard deployment workflows are separated and reviewed; do not reconcile its large divergence by a blind merge/rebase.


### 2026-12-21 scheduled evidence reconciliation

- Current PR #122 head re-verified from GitHub as `f8ea39c4139fe976a36e665be4e7aace8d6f0c1d` (documentation-only commit `docs(research): record Dec 20 evidence and CI review`). PR #122 remains open, draft, unmerged and not mergeable; head branch `research/global-evidence-strategy-lab-20261112`, base `main`, base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`, 404 commits ahead and 1,402 behind in the current compare response, 83 changed files. Merge base remains `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Do not merge or rebase blindly.
- Exact-head [Termux Repository Audit #50664498343](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50664498343) completed successfully on `f8ea39c4139fe976a36e665be4e7aace8d6f0c1d`. The job log confirms **600 tests passed in 9.570 seconds**, all tracked Python files compiled, and `git diff --check` passed. No artifact was uploaded by this audit. This validates repository tests, not strategy performance.
- The latest fully inspected BTC universe artifact remains [main-branch run #39](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50561832439), source commit `be973c53eb46d3cd906ce1b40d4d5b0e1b837ed2`, artifact `whj-multi-strategy-research-39` (ID 17339118199). Direct ZIP inspection confirms 36,000 Coinbase BTC-USD hourly candles, 10,800 OOS candles, dataset SHA-256 `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`, 17 proxy candidates, and `NO_CANDIDATE_PROMOTED`. All 17 net OOS returns are negative at 1x, 2x and 3x. RSI14 is least negative at -1.36% at 1x (matched buy-and-hold -16.85%), with 11 closed trades and periodic PF 0.3497; its block-bootstrap interval is [-3.08%, 0.01%]. PBO is not computed. This is a single 70/30 chronological historical test, not rolling walk-forward or an untouched final holdout; the candidate set includes Boolean long/flat proxies rather than fully specified independent entry/exit systems. No candidate qualifies.
- The latest branch-linked gold artifact verified is [GC=F run #50549552450](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50549552450), artifact `whj-gc-f-gold-21` (ID 17334083065), produced on commit `db44cb7756f8f271be4c563ac50ba4d4620af303`. Direct ZIP inspection confirms 2,515 Yahoo GC=F daily bars (2016-12-19 through 2026-12-17), SHA-256 `c711ff74fc697a63f1cd89f64c3ce78deb170574c1151c2c2ecb88f0046f27c0`, three chronological folds and 1x/2x/3x fixed-cost sensitivity. In fold 2 the ATR-filtered candidate returned +3.3208% versus matched 25% buy-and-hold +16.6600%; fold 3 returned -1.3863% versus +2.3998%. Sample sizes are 4, 7 and 9 closed trades for the ATR candidate. This remains COMEX futures-reference research, not broker XAUUSD spot, and is not sufficient for promotion.
- The GC=F artifact is separate from the broker XAUUSD contract. The latter has parser/validation coverage for Bid/Ask, UTC ordering, session gaps, spread, slippage, commission and swap, but no broker-exported historical dataset is present in this evidence set. Do not infer spot execution results from GC=F.
- The isolated slow-momentum workflow was re-read. It has `workflow_dispatch` and path-filtered push triggers only (no schedule). The latest 100 repository artifacts returned no slow-momentum report/manifest artifact. Therefore no new 8/12/16-week result or PBO value is asserted.
- The two downloaded artifacts were directly inspected from their ZIP contents. Their archive digests reported by GitHub are: BTC `sha256:05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`; GC=F `sha256:07e7f74bbe00165d598b398614ca3c91a6b75ac329a8ba8c57882861d30fa3de`.
- No code, test, strategy, paper account, balance, risk limit, schedule, credential, deployment or order path was changed in this review. No workflow was dispatched, no live orders or Telegram messages were sent, and no merge or promotion occurred.

#### Next research actions

1. Produce an isolated, deterministic historical run of the 17 candidates on the research branch head using frozen entry/exit state machines, and compare Coinbase/Bitstamp over identical UTC timestamps with source hashes and matched benchmarks.
2. Preserve a truly untouched final holdout after all candidate/threshold selection; report rolling train/select/test folds separately from fixed OOS subperiods and calculate PBO only over a declared complete trial universe.
3. Retrieve a fresh slow-momentum artifact from a pinned code/data revision before making any new claim.
4. Obtain broker-exported XAUUSD Bid/Ask bars plus symbol contract size, session/DST calendar, commission, spread and long/short swap schedule before running spot evaluation.
5. Keep PR #122 unmerged; review scheduled persistent-ledger and Pages deployment workflow changes separately.

### 2026-12-21 final PR-head reconciliation (corrected)

- GitHub PR #122 currently points to `6536d64574d3e9f26c8645d2b411848c216f1066`, commit message `docs(research): reconcile Dec 21 verified artifacts and exact-head CI`. This supersedes the `f8ea39c4...` head recorded in the earlier Dec 21 entry above. PR #122 is open, draft, unmerged and not mergeable; base is `main`, base SHA `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`, with 83 changed files.
- Exact-head [Termux Repository Audit #50689782197](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50689782197) completed successfully on `6536d64574d3e9f26c8645d2b411848c216f1066`. The job metadata confirms tracked Python compilation, unit-test step, and `git diff --check` all succeeded. The connector did not expose the unit-test stdout/count for this run, so no exact test count is asserted here. This is repository validation, not strategy-performance evidence.
- The latest repository Actions listing includes no run named `WHJ Isolated Slow Momentum Historical Research` in the inspected recent runs, and no fresh slow-momentum report/manifest artifact was identified. The workflow definition is active, but no new 8/12/16-week performance or PBO result is claimed. The earlier historical slow-momentum report remains historical only.
- The latest scheduled [Extended Historical Strategy Research #267](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50842204444) on `main` completed successfully. Its job steps include restoration and saving of multi-timeframe paper account state as well as historical research. It is operational main-branch activity, not isolated research-branch validation; this review did not dispatch or modify it.
- PR #122's changed-file list still includes `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`, in addition to isolated research workflows and simulator code. Keep the PR unmerged; separate operational ledger/deployment review remains required.
- No strategy, simulator runtime, test, paper ledger, balance, risk limit, schedule, credential, deployment or order path was changed in this verification. No live orders, Telegram messages, resets, merges or promotions occurred.

#### Next safe steps

1. Obtain a fresh slow-momentum run and artifact on an explicitly pinned code/data revision; inspect its report and manifest before quoting any candidate metric.
2. Build the isolated offline quant worker tracked by [Issue #173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173), with immutable data, frozen entry/exit state machines, completed-bar validation, matched benchmark, 1x/2x/3x costs, machine-readable trades/equity, and prefix-invariance tests.
3. Keep operational paper-ledger and Pages workflows out of any research-only integration until separately reviewed.


### 2026-12-22 exact-head verification

- GitHub PR #122 was re-read. It remains **open, draft, unmerged, and not mergeable**, targeting `main`; it still changes 83 files. The branch head is `efd722be1694ccb075bd0eec13e6546f37a4dda1` (commit message: `docs(research): correct Dec 21 PR head and CI reconciliation`). This corrects earlier stale head references in this long-running audit; no merge, rebase, deployment, or operational workflow dispatch was performed.
- Exact-head [Termux Repository Audit #50873867219](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/50873867219) completed successfully on `efd722be1694ccb075bd0eec13e6546f37a4dda1`. The job log confirms Python 3.13.18, tracked Python compilation success, **600 tests passed in 9.054 seconds**, and `git diff --check` success. No artifact was uploaded. This is code/test validation only, not strategy-performance evidence.
- No pull-request-event workflow run was returned for this exact head by the commit-run lookup. The exact-head push audit is the only newly confirmed CI result in this reconciliation.
- The latest verified BTC performance evidence remains the historical Coinbase 17-proxy artifact from run #39 documented above; it is not a fresh run on this PR head. All 17 net OOS results remain negative under 1x/2x/3x in that artifact; RSI14 is merely least negative with 11 closed trades. No walk-forward retraining or untouched final holdout is established by that experiment, and PBO is not computed.
- The latest verified gold performance evidence remains the Yahoo GC=F daily artifact from run #21 documented above. It is COMEX futures-reference research, not broker XAUUSD spot; the broker-specific parser contract has tests but no broker-exported historical Bid/Ask dataset is evidenced here.
- The slow-momentum workflow was inspected at the current branch. It has manual dispatch and path-filtered push triggers, **no schedule**. No fresh run/artifact was identified in this review, so no new 8/12/16-week result or PBO number is claimed.
- No code, strategy, paper ledger, balance, configured risk limit, schedule, credential, deployment, or order path was changed in this verification. No live orders, Telegram messages, resets, or promotions occurred.

#### Next safe steps

1. Build and run the isolated offline quant worker tracked by [Issue #173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173), on immutable pinned BTC data and code, with complete candidate entry/exit state machines and machine-readable trades/equity.
2. Compare Coinbase and Bitstamp over identical UTC intervals with identical matched benchmarks and explicit 1x/2x/3x cost assumptions; reserve an untouched final holdout.
3. Obtain broker-exported XAUUSD Bid/Ask bars and verified symbol/session/contract/commission/swap metadata before any spot-gold performance claim.
4. Keep PR #122 unmerged until the operational paper-ledger and Pages deployment workflow changes are isolated and separately reviewed.


### 2026-12-23 exact-head and artifact availability reconciliation

- The current PR #122 metadata identifies head commit `1b806ffd6b5fccd02c5d4b2ff6e9fa3eb7edcdfb` (F78, documentation-only evening review dated 2026-12-22), base `main`, open, draft, unmerged, and not mergeable. It has 408 commits ahead and 1,434 behind the current `main` comparison; the comparison reports a diverged history. Review submissions and inline review threads are empty.
- Exact-head push audit [run 51139616824](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/51139616824) completed successfully on F78. The job log reports Python 3.13.18, tracked Python compilation success, **600 tests passed in 7.357 seconds**, and `git diff --check` success. The run uploaded no artifacts. The exact-head pull_request event lookup returned no runs; the push audit is the verified validation evidence.
- The current research-branch slow-momentum workflow source was re-read. It remains manual-dispatch plus path-filtered push only, with no schedule. It computes 56/84/112-day candidates, dataset-hashed trial manifests, block-bootstrap intervals, winner concentration, and CSCV/PBO only across its three declared aligned OOS streams; the report itself warns that this is not a global trial universe or an untouched final holdout.
- The historical slow-momentum run referenced in the PR description, [run 43205660391](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/43205660391), was queried for artifacts. GitHub returned an empty artifact list in this review. Therefore its prior reported results are not revalidated from a currently retrievable archive here, and no new 8/12/16-week performance or PBO value is claimed. A fresh run remains pending; the available GitHub connector does not expose a workflow-dispatch action in this session.
- Simulator source review confirms the current OHLC lab is long/cash, next-open, adverse-gap, stop-first, and uses an OHLC high-to-low liquidation envelope with fixed fractional fees/slippage and a 25% allocation cap. The test file covers those stated mechanics and invalid inputs. Real bid/ask, depth, market impact, participation/queue, partial fills, latency, and tick-level path reconstruction remain absent. No source defect was confirmed, so no simulator runtime change was justified.
- The current `main` activity inspected on 2026-12-23 consists of generated shared-paper snapshot updates, a read-only Hyperliquid monitoring report refresh, and an office handoff record. These are operational/reporting changes, not isolated BTC strategy research evidence. They were not modified.
- The branch comparison against `main` reports 408 ahead / 1,434 behind and 83 PR-changed files. The diff still includes `.github/workflows/btc-10usd-paper.yml` and `.github/workflows/deploy-dashboard-pages.yml`; these persistent-ledger/deployment changes remain a separate integration risk. Keep PR #122 unmerged and do not rebase wholesale.
- [Issue #173](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/issues/173) remains open. The independent offline quant worker has not been evidenced as executing a real frozen-candidate evaluation. The acceptance requirements remain immutable dataset identity, causal completed-bar boundaries, cost stress, OOS trades/equity, no-lookahead/prefix invariance, idempotent resume, stale-data fail-closed behavior, and isolation from existing ledgers.

#### Next safe steps

1. Run the isolated slow-momentum workflow manually only after a supported dispatch path is available; pin the exact source commit and preserve the generated dataset hash, report, and manifest as artifacts.
2. Implement the offline research worker from Issue #173 in a separate research-only module, with deterministic tests before any forward-paper observation.
3. Treat liquidity-aware execution as blocked until timestamped quote/depth data are available; do not synthesize market microstructure observations from OHLC.
4. Keep PR #122 open, draft, and unmerged pending branch-divergence reconciliation and separate review of its operational workflows.


### 2026-12-28 exact-head reconciliation

- Fresh PR metadata was fetched directly. PR #122 is **open, draft, unmerged, and not mergeable**, base `main` at `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; exact head is `18442ae3a49c0fb9b7160d35bd999b326169a735`. The PR contains 415 commits and 89 changed files.
- Fresh compare against `main` reports **diverged, 415 ahead / 1,486 behind**, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. Do not merge or wholesale rebase. The changed-file list still includes `.github/workflows/btc-10usd-paper.yml`, `.github/workflows/deploy-dashboard-pages.yml`, `btc_paper_runner.py`, and `dual_portfolio.json`; these operational ledger/deployment paths require independent isolation/review.
- Exact-head push audit [run #52149885044](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52149885044) completed successfully on the exact head. Decoded job log confirms Python 3.13.18, tracked Python compilation success, **600 tests passed in 9.319 seconds**, and `git diff --check` success. No artifact was uploaded. This is code validation, not strategy performance evidence.
- The exact-head commit `18442ae3` changes only `research/WHJ_DAILY_RESEARCH_2026-12-27.md`; the new exact-head audit run above is the current verified CI evidence. The previous #520179 run on `f7eec9ca` is superseded for head/CI status.
- The current slow-momentum workflow was read from the branch. It is manual-dispatch plus path-filtered push only, with no schedule; it pins the workflow code SHA and emits daily snapshot, three-candidate manifest, report, block-bootstrap and narrow CSCV/PBO diagnostics. The historical report's latest fully documented run remains #32. The artifact lookup for #32 returned no artifacts, so its values are report-documented only; no fresh 56/84/112-day run is claimed.
- The BTC multi-strategy artifact #17339118199 remains available (not expired), name `whj-multi-strategy-research-39`, GitHub digest `sha256:05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`. The gold artifact #17334083065 remains available (not expired), name `whj-gc-f-gold-21`, digest `sha256:07e7f74bbe00165d598b398614ca3c91a6b75ac329a8ba8c57882861d30fa3de`. Slow-momentum run #45076926886 returned an empty artifact list in this lookup.
- BTC's historical 17-signal ranking remains the 36,000-hour Coinbase / 10,800-hour chronological OOS run #39. All 17 absolute net returns are negative at 1x/2x/3x; RSI14 is least negative (-1.36%, 11 closed trades), not profitable or sufficiently sampled. These are long/flat signal proxies, not 17 fully specified execution state machines; the inspected OOS period is not an untouched final holdout.
- Gold run #21 is Yahoo continuous COMEX GC=F, not broker XAUUSD spot. Its EMA50/EMA200 + ATR90 result completed 20 trades across its three reported sections and underperformed matched buy-and-hold in the previously inspected report. No broker-exported XAUUSD Bid/Ask history plus verified contract/session/commission/swap metadata is evidenced; no spot-gold backtest is claimed.
- Issue #173 remains open and updated 2026-12-27. Its acceptance gate requires a real isolated deterministic task execution, immutable source/data hashes, causal boundaries, OOS trades/equity, normal and 2x costs, no-lookahead/idempotent-resume/stale-data tests, and no shared-ledger mutation. The issue's forward qualification bar remains at least 100 closed forward trades, positive net P&L, PF >1.2 and DD <10%; current historical proxies do not meet it.
- No research source or test code was changed because no fresh dataset or local runtime was available for a defensible new performance run. No strategy, paper ledger, balance, configured risk limit, schedule, credential, deployment or order path was changed. No live orders, Telegram messages, resets, merges or promotions occurred.

#### Next safe steps

1. Obtain a supported manual-dispatch path or run the isolated slow-momentum job from a controlled checkout pinned to the PR head; retain its report, trial manifest and canonical dataset hash.
2. Execute the offline 17-candidate worker from Issue #173 using frozen complete entry/exit state machines, then compare Coinbase and Bitstamp on identical UTC intervals and preserve a genuinely untouched final holdout.
3. Keep spread/depth-aware execution blocked until timestamped quote/depth data are available.
4. Separate the operational paper-ledger and Pages deployment workflows from PR #122 before any integration review.


### 2026-12-30 exact-head, CI, and artifact recheck

- Fresh GitHub App PR fetch confirms PR #122 is open, draft, unmerged, and not mergeable. Exact head: `e295f839bee99787761d79c0d2291a12d3395c7b`; base SHA: `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`; PR metadata reports 419 commits and 91 changed files.
- Fresh compare `main...research/global-evidence-strategy-lab-20261112`: diverged, **419 ahead / 1,505 behind**, merge base `d1890f30b383bcae1ae07dbb5b09a1f46067c9fb`. The current main-side compare ref resolves to `ae63e6a9e0e6b3a5401851cb00015698f280cd4c`, committed 2026-12-29T21:19:53Z (`chore: record office cycle handoff`). Do not merge or wholesale rebase.
- Exact-head Termux audit [run 52397694242](https://github.com/sdndj98-art/WHJ-Bitcoin-Bot-2026/actions/runs/52397694242) completed `success` on the exact PR head. Its job reports successful checkout, Python setup, tracked Python compilation, unit-test step, and patch-whitespace step. The connector exposed step conclusions but not test stdout/count; therefore this record claims successful test-step completion, **not a newly verified numeric test count**. No artifact was uploaded.
- The previous run on `ea0836d6...` (#52397683718) was cancelled; it is superseded by the successful exact-head run above.
- Fresh workflow-source inspection confirms the isolated 17-candidate workflow and the separate GC=F/XAUUSD contract are present. The multi-strategy workflow remains `workflow_dispatch` plus path-filtered push, not scheduled. The slow-momentum workflow likewise has no daily schedule.
- Downloaded and directly inspected BTC artifact #17339118199 from run #50561832439. ZIP size 7,713,203 bytes; recomputed ZIP SHA-256 `05a8b61c66f8f2b979a63557ec79a8d97b515366b9c5fb8fb58acbc6d6dc3deb`, matching GitHub's digest. Its JSON reports 17 candidates, 36,000 Coinbase hourly candles, 10,800 OOS candles, data hash `3b6156fb14e549c9148a90562d5e944fa336ebe79152b9020dd7d76752f12a76`, `live_orders=false`, and `paper_ledgers_read_or_written=false`. The run's head branch is **main** at `be973c53...`, so this artifact is historical evidence, not a fresh run on the current PR head.
- The BTC artifact's 1x descriptive order remains: RSI14 -1.36% (11 trades), Bollinger -7.95% (70), Z-Score20 -9.95% (133), Donchian55/20 -12.10% (176), Volume Breakout -12.32% (227), Volatility Squeeze -12.55% (197), RSI2 -16.30% (216), SMA200 -16.70% (181), ROC60 -17.14% (215), ROC120 -18.18% (198), ATR Channel -19.18% (307), Donchian20/10 -19.85% (339), ROC20 -19.86% (319), SMA20/50 -25.83% (364), EMA12/26 -25.86% (369), OBV -33.92% (547), Stochastic -40.41% (695). All 17 absolute returns are negative under 1x/2x/3x stress. RSI14 is least negative, not profitable or adequately sampled. Its bootstrap interval in the report is [-3.08%, +0.01%]. The OOS slice is already inspected, and these remain long/flat signal proxies rather than 17 fully specified execution state machines.
- Downloaded and directly inspected Gold artifact #17334083065 from run #50549552450. ZIP size 61,487 bytes; recomputed SHA-256 `07e7f74bbe00165d598b398614ca3c91a6b75ac329a8ba8c57882861d30fa3de`, matching GitHub. It contains 2,515 daily Yahoo Finance GC=F bars, data hash `c711ff74fc697a63f1cd89f64c3ce78deb170574c1151c2c2ecb88f0046f27c0`, three chronological folds, and both safety flags false. This is a COMEX futures reference, **not broker XAUUSD spot**. EMA50/EMA200+ATR90 completed 20 trades (4/7/9 across folds); at 1x it returned +2.8648%, +3.3208%, and -1.3863% while matched 25% buy-and-hold returned +2.6804%, +16.6600%, and +2.3998%. It beat the benchmark in only one of three folds and did not meet the trade-count gate. At 2x and 3x the third fold remained negative. No gold candidate is promoted.
- Slow-momentum run #32 is documented in the branch report with artifact ID 14776180050, but a fresh artifact-list lookup returned an empty list and a direct download attempt returned HTTP 404. Its report metrics are historical documentation only; the artifact cannot currently be independently re-opened. No new slow-momentum run or PBO value is claimed.
- Current source review: `strategy_family_lab.py` defines completed-bar signals; `strategy_family_evaluator.py` applies close[t] signals at open[t+1] and measures the following open-to-open interval; `strategy_family_runner.py` caps allocation at 25% and marks results descriptive/no-promotion. These are research-only and do not model spread, depth, impact, latency, or partial fills. `xauusd_broker_data.py` requires synchronized broker Bid/Ask OHLC, explicit UTC session schedule, contract size, commission, slippage, and rollover inputs; no broker-exported historical XAUUSD dataset was found or evaluated in this run.
- No source/test/strategy/ledger/operational workflow was changed. No new backtest ran because no workflow-dispatch action is exposed by the connected GitHub operations and no local checkout/runtime for this repository is available in this session. No strategy is promoted; PR #122 remains unmerged.

#### Next safe steps

1. Obtain broker-exported XAUUSD Bid/Ask history plus versioned contract/session/commission/swap metadata; keep GC=F as a separate futures proxy.
2. Re-run the isolated 17-candidate workflow on a frozen PR head and preserve its artifact, then implement complete entry/exit state machines and a genuinely untouched final holdout before any final ranking.
3. Retrieve a new slow-momentum artifact via a supported dispatch path; do not rely on the unavailable #32 archive.
4. Resolve PR divergence and separately isolate paper-ledger/Pages deployment changes before any merge review.
