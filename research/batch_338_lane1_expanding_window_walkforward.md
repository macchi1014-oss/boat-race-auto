# Batch 338 — expanding-window walk-forward validation of 6/6 lane-1 calibration

## Objective
Extend Batch337 beyond a single fixed split. Test whether a lane-1 conditional top1 calibration map improves probability scoring across sequential, untouched date blocks when coefficients are refit only on dates strictly preceding each block.

Offline diagnostic only. No live inference or ticket-selection changes.

## Frozen source snapshot
- Predictions SHA: `0e3b87caae168f1705db5c3f018d43f104829c85`
- Results SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Prediction rows: 4,044; result rows: 3,801.
- Latest prediction date: Dec29; latest settled result date: Dec28.
- Cohort: course_known_count=6, valid top1_probability, predicted top1_lane=1, exact date/venue/race result join.
- Dec5–28 cohort: 2,282 settled races.

## Walk-forward protocol
Fit `p_cal = sigmoid(A + B * logit(p_raw))` on prior dates only. Freeze coefficients for the next four-date test block. Then advance the training end date and repeat, allowing completed earlier test blocks to enter the training set only after their dates have passed.

| Fold | Training dates through | Train n | Test block | Test n | A | B |
|---|---|---:|---|---:|---:|---:|
| 1 | Dec12 | 694 | Dec13–16 | 397 | 0.6015 | 0.9009 |
| 2 | Dec16 | 1,091 | Dec17–20 | 429 | 0.6237 | 0.9872 |
| 3 | Dec20 | 1,520 | Dec21–24 | 387 | 0.5839 | 0.9079 |
| 4 | Dec24 | 1,907 | Dec25–28 | 375 | 0.6059 | 0.8692 |

The four test blocks are disjoint and total 1,588 out-of-sample races across 16 dates. Each fold's calibration fit uses only earlier dates.

## Pooled out-of-sample results

| Method | Brier | Log loss |
|---|---:|---:|
| Raw probability | 0.23760 | 0.66764 |
| Walk-forward calibrated | **0.22151** | **0.63407** |
| Improvement (calibrated − raw) | **−0.01609** | **−0.03357** |

The calibrated map improves both metrics in each of the four pooled test blocks, including the final Dec25–28 block. The fitted slope remains below 1 in all folds (0.869–0.987), while the intercept remains in a relatively narrow range (0.584–0.624).

Daily robustness:
- Both Brier and log loss improve on 12 of 16 individual test dates.
- Both worsen on Dec15, Dec18, Dec26, and Dec28.
- Day-cluster bootstrap over 16 test dates (10,000 resamples; deterministic seed) gives 95% intervals for calibrated-minus-raw:
  - Brier: −0.02341 to −0.00851.
  - Log loss: −0.04924 to −0.01732.

## Interpretation
This is stronger evidence than Batch337's single holdout: the improvement persists across four sequential test blocks and 1,588 out-of-sample races. The coefficient direction is also reasonably stable across the four fits.

However:
1. The dates are a short, contiguous period from one data pipeline; this is not a long-term seasonal or venue-regime validation.
2. The day-cluster interval is based on 16 dates, not 1,588 independent race-day clusters.
3. The cohort is conditional on the model selecting lane 1 as its top1 candidate, within the 6/6 known-course subgroup.
4. The calibration changes only the reported marginal top1 probability. It does not change the ranking, Plackett–Luce trifecta distribution, six-ticket selection, hit rate, or ROI. No betting-performance improvement is claimed.
5. This lane-1 calibration must not be transferred to the 0/6 or 1–5/6 cohorts.

## Decision
**REPLICATED WALK-FORWARD PROBABILITY-SCORING IMPROVEMENT; STILL SHADOW-ONLY.**

Keep raw probability as the live control. Next test a fresh forward period after Dec28 and, separately, evaluate full six-lane / trifecta calibration if the objective is to change ticket decisions. No production files, coefficients, ticket selection, staking, or schedules changed.
