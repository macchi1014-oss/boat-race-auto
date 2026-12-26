# Batch 250 — Prospective prediction-time legacy backup score capture

Date: 2026-12-27 (JST)

## Purpose
Batch 249 found no robust historical advantage for retaining the lowest-scoring legacy backup. The next step is not another threshold search on the same holdout; it is to freeze the score information at prediction time and compare policies prospectively.

## Implementation (research branch only)
Added `research/legacy_backup_score_audit.py` with a versioned audit payload:
- `schema_version = legacy_backup_score_audit_v1`
- source is the existing full legacy 24-combination ranking (`legacy_rank_points_full24_v1`)
- stores each of the three `baseline_backup_candidates` in original order, with its exact legacy score and rank.

The helper refuses to serialize if there are not exactly three unique legacy backups, if the ranking is not parseable/complete, or if any backup is absent from the 24-candidate ranking. The validator cross-checks each stored score and rank against the original full ranking and checks the backup order.

Updated research-branch `main.py` to:
- add `legacy_backup_score_audit_json` to the research predictions CSV schema;
- write the payload from `baseline_backup_candidates` and the same-cycle full24 legacy ranking;
- include the payload in race prediction snapshots so the prediction-time audit record is preserved there too.

Updated `research/forward_capture_quality.py` so a capture cannot qualify for the strict prospective replay unless the three backup scores/ranks are present and reconcile exactly with the full24 ranking. This prevents incomplete or later-reconstructed rows from entering the forward comparison.

Added tests for correct serialization, missing candidate rejection, tampered score rejection, and the forward-capture gate. The research candidate CI workflow now compiles the helper and runs its tests.

## Safety boundary
- All code and workflow test changes are on `research/multi-team-pilot`.
- No production `main` branch scorer, coefficients, ticket selection, stake, or schedule changed.
- The existing same-cycle bridge on default branch continues to invoke the research branch in an isolated checkout; the new field is generated only by that research engine.
- No current result or payout is used to calculate the score audit.
- No model policy has been adopted.

## Validation status
Source files were re-fetched from the research branch after the edits and checked for the new import, CSV field, snapshot persistence, prediction-row persistence, and quality-gate enforcement.

CI was triggered by commit `58f0aba6f2d567f19256fae733a61b38cf05f4f5`:
- Research Candidate Ranking Tests run: `52025397793` (queued at report creation).
- Snapshot Storage Migration Checks run: `52025397758` (queued at report creation).

The test outcome is pending; do not treat implementation as CI-verified until the run completes successfully.

## Evaluation plan
Wait for newly captured races that satisfy the existing fixed 12–20 minute pre-deadline gate, all six course/exhibition inputs, timestamp alignment, 24 legacy candidates, 120 PL probabilities, and settled outcomes. Then compare frozen policies on the same eligible races:
1. retain original legacy backup rank 1;
2. retain the lowest-score legacy backup (Batch 249 rule);
3. optionally retain the highest-score diagnostic only if separately pre-registered.

Use hit rate, uncapped and capped ROI, paired hit transitions, date-cluster uncertainty, and chronological stability. Do not tune score cutoffs on the forward holdout. Production adoption remains HOLD until a sufficiently sized forward sample demonstrates stable improvement.
