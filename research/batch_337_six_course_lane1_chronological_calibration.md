# Batch 337 — chronological 6/6 lane-1 top1 calibration experiment

## Question
Can a calibration map learned only on earlier 6/6 races improve the top1 win-probability estimates when the model predicts lane 1 as top1 on later, untouched dates?

This experiment changes only the reported marginal top1 probability in an offline analysis. It does not alter Plackett–Luce trifecta probabilities, rankings, six-ticket selection, or live predictions.

## Frozen data and split
- Prediction file SHA: `0e3b87caae168f1705db5c3f018d43f104829c85` (4,044 rows; latest prediction date Dec29).
- Result file SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b` (3,801 rows; latest settled result Dec28).
- Exact join key: date + stadium_number + race_number.
- Filter: course_known_count=6, valid top1_probability, predicted top1_lane=1, settled result available.
- Train: Dec5–20, 2026; 1,520 races across 16 dates.
- Untouched test: Dec21–28, 2026; 762 races across 8 dates.
- Dec29 has predictions but no settled result in this source snapshot; it is not included.

## Method
Fit a two-parameter logistic calibration map on the training rows only:
`p_cal = sigmoid(A + B * logit(p_raw))`.
Frozen fitted coefficients: A=0.58394784197, B=0.90791737590.

For comparison, also evaluate raw probabilities and an intercept-only map fitted on the same training data. Metrics are Brier score and binary log loss on the held-out test set. A day-cluster bootstrap resamples the eight test dates (10,000 replicates; deterministic seed) to estimate uncertainty in paired metric differences.

## Results on untouched test dates

| Method | n | Mean predicted | Observed | Brier | Log loss |
|---|---:|---:|---:|---:|---:|
| Raw | 762 | 50.59% | 62.60% | 0.23907 | 0.67097 |
| Intercept-only | 762 | 64.14% | 62.60% | 0.23437 | 0.66158 |
| Full logistic map | 762 | 63.96% | 62.60% | **0.22407** | **0.63933** |

Against raw probabilities, the full map improves Brier by 0.014996 and log loss by 0.031637. Against intercept-only, it also improves both metrics on this test cohort.

Day-cluster bootstrap 95% intervals for (calibrated minus raw):
- Brier difference: −0.02411 to −0.00507.
- Log-loss difference: −0.05102 to −0.01026.

Daily direction: full map improves both Brier and log loss on 6 of 8 test dates; it is worse on Dec26 and Dec28. Thus, the pooled improvement is not uniform day by day.

## Interpretation
This is a positive chronological holdout result for conditional top1 calibration in the 6/6 / predicted-lane-1 subgroup. The fitted slope is below 1, so the correction is not merely a constant upward shift; it compresses the raw log-odds while raising probabilities in this subgroup.

Important limits:
1. The training window is only 16 dates and the holdout only 8 dates. The day-cluster interval has just eight independent date clusters and should be treated as preliminary.
2. This evaluates only the binary event “the model's predicted top1 lane wins,” conditional on the model choosing lane 1. It does not validate all six lane probabilities, trifecta probability calibration, or the 3+3 ticket portfolio.
3. A monotonic transform applied only to the marginal top1 probability leaves lane ranking unchanged. It therefore cannot change selected trifecta tickets or their hit rate/ROI. No ticket-performance gain is claimed.
4. This is a separate 6/6 experiment. Do not transfer the coefficients to the 0/6 cohort.
5. Dec29 outcomes are not yet present and were not used.

## Decision
**PROMISING OFFLINE CALIBRATION CANDIDATE; NOT READY FOR PRODUCTION.**

Keep raw probabilities as the control. The next validation should use a longer expanding-window schedule and a fresh forward cohort, ideally with multiple sequential freeze dates. If the goal is ticket hit rate/ROI, a separate full-ranking / trifecta-level evaluation is required; this top1-only map alone cannot improve ticket selection. No production files, model parameters, ticket selection, staking, or schedules changed.
