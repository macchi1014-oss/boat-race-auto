# Batch361: Chronological holdout for 0/6 lane-1 top1 venue shrinkage

## Question
Can a venue-specific empirical correction for lane-1 top1 predictions improve probability accuracy on later dates, without using future outcomes?

## Method
- Prediction source: `data/predictions_probability_shadow.csv` on `research/multi-team-pilot`
- Outcome source: `data/race_results.csv` on `main`
- Exact key: date + stadium_number + race_number
- Filter: course_known_count=0 and top1_lane=1
- Period: 2026-12-05 through 2026-12-28
- Training: Dec 5–20 (n=230)
- Holdout: Dec 21–28 (n=114)
- Target: whether the actual winning combination's first lane was 1.
- Three holdout predictions:
  1. Raw model top1_probability.
  2. Global empirical training rate, fixed at 153/230 = 66.52%.
  3. Venue shrinkage: (venue wins + 20 × global training rate) / (venue n + 20). The prior strength 20 was fixed before evaluating the holdout; venue counts/rates use training dates only.

## Holdout results
| Method | Brier (lower better) | Log loss (lower better) |
|---|---:|---:|
| Raw model probability | 0.26631 | 0.72773 |
| Global training rate | 0.21643 | 0.62447 |
| Venue shrinkage (prior n=20) | **0.21528** | **0.62128** |

Holdout observed lane-1 win rate: 68.42% (78/114).

## Interpretation
- On this single chronological holdout, the raw model probability was materially worse than a simple global empirical rate for this narrowly filtered subset.
- Venue shrinkage improved on the global constant only slightly: Brier improvement 0.00115; log-loss improvement 0.00320.
- This is not evidence that venue-specific corrections are robust. The improvement is small, there is one 8-day holdout, and per-venue training counts are low (3–21).
- The global rate is already close to the holdout observed rate; the key signal is that raw top1_probability appears overconfident/poorly calibrated for this conditional slice, not that venue-specific offsets have been proven.
- This evaluation is conditional on the model already selecting lane 1 as top1, and applies only to 0/6 course-known races. It does not evaluate ticket hit rate or ROI.

## Decision
**HOLD.** Do not apply venue-specific weights or alter ticket selection. Treat venue shrinkage as a candidate for another rolling-origin test across multiple cut dates and a later unseen cohort. Keep the Dec29 frozen k=2 predictions untouched; no outcomes for that cohort were present at audit time. No production changes.
