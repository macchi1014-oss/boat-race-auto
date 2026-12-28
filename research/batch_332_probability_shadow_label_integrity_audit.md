# Batch 332 — probability-shadow outcome-label integrity audit

## Scope
Read-only integrity check of the current main-branch probability-shadow prediction and settled-result files. This checks whether the top1 calibration diagnostics are joined to the correct prediction row and whether the stored binary target agrees with the winning combination. No model fitting or production edits.

## Source snapshot
- `data/predictions_probability_shadow.csv`
  - SHA: `0e3b87caae168f1705db5c3f018d43f104829c85`
  - Rows: 4,044
- `data/results_probability_shadow.csv`
  - SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
  - Rows: 3,801
- Join key: exact `date + stadium_number + race_number`

## Integrity results
- Settled result rows matched to a prediction row: 3,801 / 3,801.
- Duplicate prediction keys: 0.
- Duplicate result keys: 0.
- Prediction `top1_lane` equals settled-result `top1_lane`: 3,801 / 3,801.
- Recomputed target `prediction.top1_lane == first lane of winning_combination` equals stored `top1_won`: 3,801 / 3,801.
- Matched rows with valid top1 probability (strictly between 0 and 1): 3,590.
- Matched rows with probability mass within 1e-8 of 1: 3,590.

Course-known counts among matched settled rows:
| course_known_count | Rows |
|---:|---:|
| 0 | 593 |
| 1 | 104 |
| 2 | 86 |
| 3 | 78 |
| 4 | 103 |
| 5 | 79 |
| 6 | 2,758 |

The 211 matched rows without a valid top1 probability correspond to non-probability fallback rows where the probability fields are intentionally blank; they are not included in top1 calibration scoring.

## Current forward-window status
- Dec29 predictions: 216.
- Dec29 settled results: 0.
- Latest settled date remains Dec28.
- The Dec29 prediction cohort is therefore still not scoreable.

## Interpretation
The exact-key join and the stored top1 outcome label are internally consistent across all 3,801 matched settled rows. This supports the integrity of the earlier top1 calibration joins and lane-stratified descriptive counts. It does not establish that the model probabilities are calibrated, that the model is profitable, or that the historical pattern will persist.

## Decision
**PASS — label/join integrity only. HOLD — model adoption.** Keep raw top1 probabilities as the control and the frozen recalibration shadow-only. Continue to require multiple independent forward dates before any adoption decision. No production code, scores, ticket selection, staking, weights, or schedules changed.
