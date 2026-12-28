# Batch340 — 0/6 top1 lane-1 chronological calibration diagnostic

## Question
Does a separately fitted calibration map for the 0/6-course-known subgroup improve top-1 lane-1 probability on later dates? This is a distinct subgroup analysis; coefficients from the 6/6 experiment are not transferred.

## Frozen source snapshot
- `data/predictions_probability_shadow.csv` SHA: `2a3c61203c227306f3c56071a39063934e4f6e71`
- `data/results_probability_shadow.csv` SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Exact join key: date + stadium_number + race_number.
- Filter: settled rows, course_known_count=0, predicted top1_lane=1, finite top1_probability strictly between 0 and 1.
- Eligible total: 353 rows, 2026-12-05 through 2026-12-28.
- Dec29 has predictions but no settled results as of this snapshot; excluded.
- Calibration form: sigmoid(A + B * logit(p_raw)); fit on each training window only.

## Expanding chronological folds
| Train | Test | Test n | Raw Brier | Cal Brier | Raw log loss | Cal log loss |
|---|---|---:|---:|---:|---:|---:|
| Dec 5–14 | Dec 15–18 | 45 | 0.29960 | 0.23675 | 0.80300 | 0.66490 |
| Dec 5–18 | Dec 19–22 | 40 | 0.27596 | 0.23422 | 0.75030 | 0.66068 |
| Dec 5–22 | Dec 23–28 | 102 | 0.25630 | 0.25107 | 0.70790 | 0.69623 |

Coefficients by fold:
- Fold 1: A=1.1043163, B=0.8453852
- Fold 2: A=0.9884615, B=0.6379836
- Fold 3: A=0.9405354, B=0.6182131

## Interpretation
- Both Brier and log loss improved in all three chronological test windows.
- However, the calibrated mean probabilities were 66.77%, 67.88%, and 66.38%, while observed top1 win rates were 64.44%, 62.50%, and 54.90%. The latest window shows meaningful overprediction despite better aggregate proper scores.
- Sample sizes are small (45, 40, 102 test rows) and the three folds are not independent because training windows expand and periods are adjacent. No cluster-robust confidence interval is claimed.
- This is a conditional binary top-1 calibration diagnostic only. It does not change lane ranking, trifecta ticket selection, hit rate, or ROI.
- No inference about all 0/6 races or other predicted lanes; this is only the predicted-lane-1 slice.

## Decision
**HOLD — promising but insufficiently stable.** Keep coefficients out of production. Extend forward monitoring and evaluate additional untouched dates; examine calibration by date and probability bands before considering any use. Do not merge these parameters with the 6/6 calibration map.

No production code, scoring, ticket selection, stake, or workflow changed.
