# Batch 233: Probability-retention policy evaluator

## Objective
Prepare a leakage-safe, reproducible test for replacing one PL backup ticket with a legacy-ranked candidate only when the candidate's PL probability retains a predeclared fraction of the probability of the weakest PL backup being replaced.

## Research-only implementation
Added:
- `research/probability_retention_evaluator.py`
- `tests/test_probability_retention_evaluator.py`

The evaluator:
1. Joins probability-shadow rows, legacy full-24 rankings, and settled results by date/venue/race.
2. Rejects duplicate race keys, invalid/missing 120-combination probability distributions, malformed six-ticket baselines, and unsettled races.
3. Keeps PL main3 and the two stronger-probability PL backups.
4. Replaces only the weakest-probability PL backup, and only when the first eligible legacy candidate introduces a new ordered first-two pair and meets the chosen probability-retention ratio.
5. Reports hit rate, uncapped ROI, ROI capped at ¥5,000 per winning race, paired hit transitions, swaps, and daily/venue breakdowns.

Default diagnostic thresholds are 0.25, 0.50, 0.75, and 1.00. They are comparison points, not tuned or selected thresholds. No payout information is used in candidate selection.

## Current data readiness
The latest available capture has 192 rows for 2026-12-27, each with a valid full 120-combination probability payload. However, the settled-results file still ends on 2026-12-21. Thus there are currently no settled matches for the new 12/27 probability rows, and the evaluator has zero eligible races. No hit-rate or ROI claim can be made yet.

## Automated validation
The research candidate-ranking CI workflow was extended to compile the evaluator and run its three unit tests, including:
- probability-retention gate accepts/rejects the expected candidate,
- unsettled rows are excluded,
- malformed probability payloads are rejected.

The workflow was triggered by the research-branch push and was still in progress at report creation. No passing result is claimed until GitHub Actions reports success.

## Decision
- Evaluator implementation: added to research branch.
- Historical threshold comparison: WAIT; no valid settled probability rows yet.
- Production adoption: HOLD. No production files or workflows were changed.

## Next gate
After new probability-shadow rows are settled and joined with the corresponding legacy ranking, run the fixed threshold grid on a chronological sample. Require adequate race count and report day/venue stability, not just aggregate uncapped ROI. Do not select the best threshold on the same holdout used for final reporting.
