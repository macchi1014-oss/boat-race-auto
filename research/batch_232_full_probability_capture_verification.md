# Batch 232: First full-probability capture verification

## Execution
The Batch 231 research forward-capture workflow completed successfully. The Prediction Logic Tests workflow also completed successfully. The capture remained confined to `research/multi-team-pilot`; production prediction logic was not modified.

## Full probability payload
For 2026-12-27:
- 192 probability-shadow race rows were captured.
- All 192 rows contain `pl_candidate_probabilities_json`.
- All 192 payloads parse as JSON, contain exactly 120 trifecta combinations, and sum to 1 within numerical tolerance.
- No malformed probability payload was found.
- Mean top-one probability: 0.3854.
- Mean six-ticket probability: 0.2594.

This confirms the new field is being written end-to-end, not merely calculated in a unit test.

## Important data-quality limitation
These 192 rows are early card-time captures, not near-deadline, exhibition-informed predictions:
- Course-known count was 0 for all 192 races.
- Official beforeinfo snapshots were present for 0 races.
- Exhibition data was missing for all 192 rows.
- No matching settled result was available yet in `race_results.csv`.

Therefore, these rows validate storage and probability integrity only. They are not suitable for hit-rate, ROI, calibration, or backup-selection conclusions.

## Decision
- Full 120-combination probability capture: PASS.
- Candidate probability-retention experiment: WAIT for settled rows with usable, time-aligned inputs.
- Production adoption: HOLD.

## Next validation
Join each captured race to its settled result only after the race has closed. Separate early card-time rows from near-deadline rows, and require the same input-quality cohort for both the candidate and replaced ticket. Freeze any probability-retention threshold using an earlier training period, then report chronological holdout hit rate, uncapped ROI, capped ROI, and day/venue stability. Do not infer a useful threshold from the 192 early, course-missing rows.
