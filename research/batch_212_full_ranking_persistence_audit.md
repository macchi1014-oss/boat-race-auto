# Batch 212 — End-to-end full-ranking persistence audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: read-only inspection of prediction persistence plus research-only round-trip test.
No production branch, live ticket selection, stakes, or model parameters were changed.

## Findings

The Batch 209 fields are wired through both persistence paths in `main.py`:

1. `PREDICTION_FIELDS` includes `candidate_ranking_schema_version`, `candidate_lane_scores_json`, and `candidate_ranking_json`.
2. The prediction loop unpacks all three values returned by `predict_race` and attaches them to each prediction row.
3. The normal prediction writer writes those rows to `data/predictions.csv`.
4. `record_prediction_snapshots` copies the same three fields into the nested `prediction` object before appending race snapshot JSONL records.
5. The six live selected tickets continue to be selected by the existing main/backup logic; the full ranking is audit metadata only.

This confirms the intended code wiring by inspection. It does not establish that a scheduled research-branch run has generated real-world rows; the scheduled production workflow still checks out `main`.

## Test added

Extended `tests/test_candidate_ranking_capture.py` with an end-to-end persistence fixture. It:
- obtains the full 24-row ranking from `predict_race`;
- writes a prediction row through the actual `write_csv` helper and reads it back through `read_csv`;
- writes a pre-deadline snapshot through `record_prediction_snapshots` and the actual snapshot-storage helper;
- verifies schema version, all 24 ordered combinations, and all six lane scores survive both round trips.

The updated test file was fetched again after commit. Blob SHA:
`209579b1bda43e2882dd8c448a38169a43fde5fd`.

## CI status at report time

Push commit:
`ac4a5307bdec7ec20eafaa8e7f55b48b434bcbda`

Three workflows were created for the push:
- Research Candidate Ranking Tests — run `51861926594`
- Prediction Logic Tests — run `51861926539`
- Snapshot Storage Migration Checks — run `51861926489`

All three were observed as `in_progress` with checkout still running at the last status check. Therefore the new round-trip test is **committed but not yet CI-verified**. Do not call it passing until a completed run and logs confirm it.

## Decision

**Persistence wiring: confirmed by code inspection. Round-trip test: added, CI pending. Model performance: unchanged / not measured. Deployment: HOLD.**

Next useful step is to verify the three CI outcomes. After that, the next bottleneck remains actual prospective capture: no scheduled collection is active on this research branch, so no new forward cohort can be claimed yet.
