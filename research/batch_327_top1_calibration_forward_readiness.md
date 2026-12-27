# Batch 327 — top-1 calibration forward-window readiness audit

## Purpose
Check whether a genuinely new forward outcome window exists after Batch326, and whether the frozen shadow-only top-1 calibration test can begin without reusing historical test outcomes.

## Inputs re-fetched from main
- `data/predictions_probability_shadow.csv`: SHA `ad7a2309b7b2b27a5fd9021850fb683a9ae7831b`
- `data/results_probability_shadow.csv`: SHA `0e4f14ab7c64a29727eacd750642c6ff88119af7`
- Both hashes are identical to Batch326 inputs; no source-file refresh was present at this audit.

## Current coverage
- Exact join key: date + stadium_number + race_number.
- Joined rows in the 0/6 and 6/6 course-count buckets: 3,204.
- Prediction/result date coverage: 2026-12-05 through 2026-12-27 (23 dates).
- No 2026-12-28 rows are present in the probability-shadow prediction source.
- Therefore there is no post-Batch326 forward outcome cohort available in these two files yet.

## Interpretation
- Batch326 remains a historical expanding-window calibration experiment, not a prospective confirmation.
- Reusing Dec10–27 to estimate final coefficients and then reporting those same dates as forward validation would leak the evaluation window into model fitting.
- The current data do not support a claim that top-1 calibration has passed a new prospective test.
- Six-ticket event recalibration remains unsupported as an operational change; Batch326 showed only marginal score movement for that target.

## Frozen next-test protocol
1. Keep raw top-1 probability as the control.
2. Fit separate logistic maps for course-known-count 0/6 and 6/6 using only settled rows dated through 2026-12-27.
3. Freeze the resulting coefficients and source SHAs before scoring any later date.
4. For each new date, score raw and calibrated top-1 probabilities without refitting on that date.
5. Report Brier score, logloss, mean predicted probability, observed win rate, daily results, and day-cluster uncertainty.
6. Keep 0/6 and 6/6 separate; exclude 1–5/6 from the probability-map cohort because the live selector uses the rank-points fallback there.
7. Do not change racer ranking, ticket selection, staking, production code, or schedules based on calibration alone.

## Decision
**HOLD — no new forward validation is currently possible from the stored probability-shadow files.** Retain the raw probability control and the Batch326 calibration method as a research candidate only. Re-run this readiness gate when a new dated prediction cohort and settled outcomes have been stored.

No production files, model weights, ticket selection, staking, or schedule changed.
