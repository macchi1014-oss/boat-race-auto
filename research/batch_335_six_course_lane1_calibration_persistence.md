# Batch 335 — 6/6 top1 lane-1 calibration persistence

## Scope
Descriptive calibration diagnostic for the 6/6 course-known cohort, stratified by the model's predicted top1 lane. The goal is to test whether the lane-1 underprediction previously observed in the 0/6 cohort also appears when all six courses are known, and whether it persists across dates.

No recalibration is fitted in this batch.

## Sources
- Predictions SHA: `0e3b87caae168f1705db5c3f018d43f104829c85`
- Results SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Exact join key: date + stadium_number + race_number
- Settled 6/6 rows with valid top1_probability: 2,758, Dec5–28.

## Top1 lane calibration by predicted lane

| Predicted top1 lane | n | Mean raw probability | Observed win rate | Brier | Logloss |
|---:|---:|---:|---:|---:|---:|
| 1 | 2,282 | 50.71% | 63.63% | 0.23765 | 0.66759 |
| 2 | 192 | 37.04% | 42.71% | 0.24175 | 0.67659 |
| 3 | 151 | 35.49% | 33.77% | 0.21359 | 0.61732 |
| 4 | 76 | 34.54% | 27.63% | 0.19141 | 0.57094 |
| 5 | 38 | 33.03% | 36.84% | 0.21441 | 0.61728 |
| 6 | 19 | 31.29% | 15.79% | 0.14238 | 0.46537 |

Lane 1 accounts for 82.74% of this cohort's predicted top1 rows. Its observed win rate exceeds its mean probability by 12.92 percentage points. The other five lanes pooled (n=476) have mean probability 35.60% and observed win rate 35.92%, a gap of only +0.32 percentage points. The smaller individual lane samples, especially lanes 5 and 6, are too small for confident lane-specific conclusions.

## Date stability for predicted lane 1
- 24 dates with lane-1 predicted top1 rows.
- Observed win rate exceeded mean predicted probability on all 24/24 dates.
- Dec5–20: n=1,520, mean probability 50.77%, observed 64.14%, gap +13.37 pp.
- Dec21–28: n=762, mean probability 50.59%, observed 62.60%, gap +12.01 pp.
- Day-cluster bootstrap (10,000 resamples of 24 dates; deterministic seed): 95% interval for the lane-1 calibration gap = +10.82 to +15.07 pp.

The lane-1 gap persists in the later eight-day window and is not driven by one isolated date in this sample.

## Interpretation and cautions
1. The 6/6 cohort shows a strong, persistent lane-1 underprediction pattern. It is consistent with the earlier 0/6 lane-1 diagnostic, though the populations are distinct.
2. This is conditional calibration among rows where the model itself selected lane 1 as top1. It is not the unconditional win rate of all lane-1 entrants, and it does not establish a causal lane-1 effect.
3. The model already includes lane identity and course-position features. The remaining gap could reflect model specification, training-period differences, input distribution shift, or other omitted factors; this diagnostic does not identify which.
4. The 0/6 and 6/6 cohorts must remain separate. Do not transfer a coefficient from one to the other.
5. A lane-1-specific calibration candidate is worth a controlled experiment, but fitting and evaluating it on these same dates would be optimistic. Fit only on a defined earlier training window, freeze coefficients, and test on subsequent untouched dates. Assess both proper scoring rules and the six-ticket/race-level outcomes before considering any adoption.

## Decision
**PROMISING CALIBRATION RESEARCH TARGET; HOLD ALL MODEL CHANGES.** Preserve raw probabilities as the control. Prepare a lane-conditional calibration experiment with chronological separation and a new forward cohort. No production files, model parameters, scoring, ticket selection, staking, or schedules changed.
