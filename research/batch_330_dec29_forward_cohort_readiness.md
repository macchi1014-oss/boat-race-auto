# Batch 330 — Dec29 forward-window cohort readiness

## Scope
Read-only audit of the current main-branch probability-shadow files. No model fitting, no ticket changes, and no production edits.

## Source snapshot
- `data/predictions_probability_shadow.csv`
  - SHA: `71a93105f2a901567533d072370117084ae7b1a0`
  - Rows: 4,044
  - Latest prediction date: 2026-12-29
- `data/results_probability_shadow.csv`
  - SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
  - Rows: 3,801
  - Latest settled date: 2026-12-28

## Date cohort coverage
| Date | Prediction rows | Settled result rows | course_known_count distribution |
|---|---:|---:|---|
| 2026-12-28 | 180 | 180 | 0:32, 1:9, 2:5, 3:7, 4:9, 5:3, 6:115 |
| 2026-12-29 | 216 | 0 | 0:216 |

Dec29 predictions span closed_at 08:35–20:45. All 216 rows currently have course_known_count=0 and use model_version `pairwise_plackett_luce_2025_v1`. This is materially different from Dec28's mixed 0/6, 1–5/6 and 6/6 cohort. Do not interpret this as evidence of a model regression or compare it directly with Dec28's 6/6 cohort; it is a coverage/state distinction requiring outcome settlement and source refresh.

## Frozen forward-scoring protocol
When Dec29 results become available:
1. Join on exact `date + stadium_number + race_number`.
2. Keep course_known_count=0 as the primary comparable cohort for the frozen 0/6 map.
3. Score raw top1 probability against the already-frozen Batch328 map:
   - A = 0.6472063411426198
   - B = 1.2313703256153172
   - calibrated p = sigmoid(A + B × logit(raw p))
4. Do not refit on Dec28 or Dec29.
5. Report raw vs calibrated Brier and logloss, mean predicted vs observed, and the date-level result.
6. Keep 1–5/6 and 6/6 separate; do not blend cohorts.
7. Require several independent settled dates before reconsidering the calibration candidate.

## Decision
**HOLD.** There is no Dec29 settled outcome cohort yet, so no new forward performance claim is possible. The 216 Dec29 predictions create a useful future 0/6 cohort, but their all-zero course-known state must be retained as a separate cohort descriptor. Raw top1 probability remains the control; frozen recalibration remains shadow-only. No production code, scoring, ticket selection, staking, weights, or schedules changed.
