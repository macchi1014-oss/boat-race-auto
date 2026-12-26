# Batch 234: Probability-retention data join audit and BOM fix

## Audit result
The research probability-shadow CSV contains 2,976 total rows, of which 192 have the full 120-combination probability payload. All 192 payloads parse as 120 entries and sum to 1 within tolerance. These 192 rows are dated 2026-12-27.

The current settled-results CSV contains records only through 2026-12-21. Therefore:
- settled matches for the 192 probability rows: 0
- rows eligible for probability-retention evaluation: 0
- no hit-rate or ROI result is available yet.

All 192 probability rows also have a corresponding legacy prediction row, so the missing join leg is settled outcomes, not candidate-ranking coverage.

## Defect found and corrected
The source CSVs use a UTF-8 BOM on their first header. Python's `utf-8-sig` reader removes it when files are read directly, but callers passing already-parsed dictionaries could still provide a BOM-prefixed first key. The evaluator's race-key lookup now normalizes BOM-prefixed field names before joining.

Added a unit test proving that BOM-prefixed date headers still produce a valid settled match and candidate evaluation.

## Validation status
The prior Batch233 evaluator test workflow completed successfully. The new BOM-normalization commit triggered:
- Research Candidate Ranking Tests run 52017038087
- Snapshot Storage Migration Checks run 52017038075

Both runs were queued at the time of this report. Their completion is not claimed here.

## Decision
- 120-way probability capture integrity: PASS for the 192 captured rows.
- Legacy ranking coverage: PASS for all 192 rows.
- Settled-outcome availability: WAIT; 0 of 192 matched.
- Probability-retention performance: NOT YET EVALUABLE.
- Production adoption: HOLD; research branch only.

## Next step
When settled results for 2026-12-27 become available, rerun the evaluator against the exact probability-shadow and legacy-ranking rows. Keep the threshold grid fixed and report aggregate, capped, daily, and venue outcomes before any adoption decision.
