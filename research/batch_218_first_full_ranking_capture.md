# Batch 218 — First full-ranking capture and safe-push retry

Date: 2026-12-27 JST
Branch: `research/multi-team-pilot`

## First capture execution

Workflow run `52006904991`:
https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52006904991

Prediction generation and full-ranking validation both succeeded. The log reported:
- Tokyo date: 2026-12-27
- New predictions: 192
- Valid full rankings: 192
- Every validated row had 24 unique combinations and rank values 1..24.
- Probability shadow store: 2,976 rows; settled result store: 4,255 rows.

This confirms the research branch's producer can generate and validate the full 24-candidate ranking payload on real current-day race inputs.

## Initial persistence failure and cause

The first run failed only at the final Git push. A research report commit landed on the branch after the workflow checked out its starting SHA. The runner's normal fast-forward push was rejected (fetch-first). The generated files remained in that runner and were not persisted by that run. No force push was attempted.

## Corrective change

Updated `.github/workflows/research-forward-collector.yml` to fetch and rebase onto the latest research branch before pushing, retrying up to three times. This is a safe fast-forward approach; it does not force-push or touch `main`.

The updated workflow was refetched and verified (blob SHA `ee9386eae1fd4c5ff4948a046f4a40780fe27033`).

## Retry status and persistence confirmation

Retry run `52007049052` completed successfully:
https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52007049052

The log confirms the safe rebase and push succeeded. Capture commit: `07eb072` (rebased on report commit `f7dd0ba`).

Post-run GitHub file checks confirmed the research branch now contains:
- `data/predictions.csv` with the three ranking columns and 192 valid 24-candidate rankings for 2026-12-27 (blob SHA `87ebac1c5496ee3391a62cd907cd851b38c60fc5`).
- `data/predictions_probability_shadow.csv` with 192 rows dated 2026-12-27 (blob SHA `65dc274446c66951ff12e7219257a8434069a765`).
- `data/race_results.csv` (blob SHA `a19335250b7cb498f181dcbd3404bebd62a60e87`).

## Decision

- Full-ranking producer: PASS on 192 real current-day prediction rows.
- Full-ranking validation: PASS 192/192.
- Persistence: PASS; research-only data commit pushed successfully after safe rebase.
- New settled forward pairs: 0, because latest settled result date remains 2026-12-21 while the new predictions are dated 2026-12-27.
- Hit rate / ROI impact: not yet measurable; do not treat prediction capture as a model improvement.
- Production branch and production logic unchanged; adoption HOLD.
