# Batch 219 — Persisted forward cohort readiness audit

Date: 2026-12-27 JST
Branch: `research/multi-team-pilot`
Capture run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52007049052

## Verified persisted data

After the safe-rebase retry, the capture workflow completed successfully and pushed data commit `07eb072`.

Current research-branch CSV counts:
- `data/predictions.csv`: 4,662 rows; 192 rows contain `legacy_rank_points_full24_v1` with a 24-candidate ranking. All 192 are dated 2026-12-27. The remaining 4,470 historical rows predate full-ranking capture.
- `data/predictions_probability_shadow.csv`: 2,976 rows, including 192 dated 2026-12-27.
- `data/race_results.csv`: 4,255 rows.

Blob SHAs checked after the capture:
- predictions: `87ebac1c5496ee3391a62cd907cd851b38c60fc5`
- probability shadow: `65dc274446c66951ff12e7219257a8434069a765`
- results: `a19335250b7cb498f181dcbd3404bebd62a60e87`

## Capture timing / input-quality caveat

The successful run log also reported 0 official beforeinfo snapshots and 0 race-analysis records; it created 192 new predictions and updated 0 existing predictions. This is a one-time early-day card capture, not a refreshed pre-race snapshot with exhibition/start-line updates. It must not be treated as equivalent to the user's desired final pre-race input set. The current push-triggered workflow does not provide repeated collection as race time approaches.

## Forward-evaluation readiness

The latest settled result date in the stored result file is 2026-12-21. The newly captured full-ranking predictions are dated 2026-12-27. Therefore:
- 192/192 current-day predictions have full 24-candidate rankings.
- 0 current-day rows have settled outcomes yet.
- The 4,470 historical prediction rows do not carry full-ranking metadata.
- The existing paired PL prediction/result history still has 2,638 joins (2026-12-05 through 2026-12-21), but it cannot be used to test the new full-ranking hybrid policy because the legacy ranking payload was not captured historically.

No hit rate, ROI, profit, or probability calibration result can yet be calculated for the new hybrid policy. The capture milestone is data-pipeline progress only, not evidence of predictive improvement.

## Operational constraint

The collector is triggered by pushes to watched paths on `research/multi-team-pilot`; it is not a recurring schedule. GitHub scheduled workflows on a non-default branch do not provide a reliable recurring collector. Enabling a scheduled research wrapper from `main` would require an explicit, narrowly scoped change on the production branch, so it remains untouched.

## Decision

- Persistence: PASS.
- Full-ranking coverage for 2026-12-27: PASS, 192/192.
- Settled forward evaluation: WAIT; 0 eligible settled rows.
- Predictive performance: NOT MEASURED.
- Hybrid policy adoption: HOLD.
- Production code/data/workflow: unchanged.
