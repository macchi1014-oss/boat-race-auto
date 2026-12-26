# Batch 237: Settled-results sync and probability-retention readiness audit

## Objective
Unblock the Batch 233 probability-retention evaluator by bringing settled outcomes onto the research branch, then measure whether the newly captured full 120-way probability rows can now be evaluated.

## Research-only data sync
The production `main:data/race_results.csv` contained 5,046 settled race rows through 2026-12-26. The research branch copy contained 4,255 rows through 2026-12-21.

Copied the exact main-branch CSV content into `research/multi-team-pilot:data/race_results.csv`. This changed only the research branch data file; no production code, predictions, or workflows were changed.

- Source main blob SHA: `40aec79876d589c180e15110240a5266eb0c04c9`
- Research sync commit: `bf6322481143f54c7364da758f2a66e49b6d894f`
- New file content SHA: `40aec79876d589c180e15110240a5266eb0c04c9`

## Probability-retention readiness
Audited the research-branch files after the sync:
- Probability shadow rows: 2,976.
- Rows with a valid 120-combination probability distribution: 192.
- All 192 full distributions are dated 2026-12-27, contain exactly 120 combinations, and sum to 1 within tolerance.
- All 192 have a matching legacy full-ranking row.
- Settled results are available only through 2026-12-26.
- Full-probability rows matched to settled outcomes: 0.
- Therefore the evaluator has 0 eligible races. No threshold, hit-rate, or ROI comparison can yet be reported.

The remaining 2,784 older shadow rows do not contain the full 120-way probability payload required by the evaluator. They cannot be retroactively used for the probability-retention experiment.

## Decision
- Result data sync: PASS (research branch only).
- Probability distribution capture: PASS (192 valid 120-way rows).
- Probability-retention backtest: WAIT; no settled full-probability sample yet.
- Production adoption: HOLD.

## Next step
Continue collecting full 120-way probabilities on future prediction dates and sync settled outcomes as they arrive. Once those same race keys appear in results, run the frozen threshold comparison (0.25 / 0.50 / 0.75 / 1.00) without tuning against payouts. Keep the 40-minute snapshot-window idea as a separate prospective capture test; do not combine it with this evaluator or alter production settings.
