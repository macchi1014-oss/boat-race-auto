# Batch 328 — Dec28 prospective top-1 calibration check

## Purpose
Run the forward check frozen in Batch327 when a genuinely new dated prediction and settled-result cohort becomes available. Fit separate logistic maps using only settled data through 2026-12-27, then score 2026-12-28 without refitting. Research only; no production change.

## Immutable inputs on main
- `data/predictions_probability_shadow.csv`: SHA `71a93105f2a901567533d072370117084ae7b1a0`
- `data/results_probability_shadow.csv`: SHA `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Prediction rows: 4,044, through 2026-12-29.
- Settled result rows: 3,801, through 2026-12-28.
- Dec28 prediction rows: 180.
- Dec28 settled result rows: 180.
- Exact join key: date + stadium_number + race_number.
- Dec28 joined 0/6 and 6/6 bucket test rows: 147 (0/6=32, 6/6=115). The remaining 33 rows are 1–5/6 and excluded because the live selector uses the rank-points fallback for that bucket.
- Historical training rows through Dec27: 3,204 (0/6=561, 6/6=2,643), matching the Batch326/327 historical cohort.

## Frozen method
For each course-count bucket independently, fit `sigmoid(A + B × logit(raw top1_probability))` by maximum-likelihood logistic regression using only settled rows dated on or before 2026-12-27. Keep raw probability as control. Apply the resulting fixed coefficients to Dec28 only. No Dec28 outcomes enter fitting. No ticket rank, ticket selection, or stake changes.

### Frozen coefficients
| Bucket | Training rows | A | B |
|---|---:|---:|---:|
| 0/6 | 561 | 0.64720634 | 1.23137033 |
| 6/6 | 2,643 | 0.49507038 | 1.09367773 |

## Dec28 forward results — top-1 winner probability
| Bucket | Test rows | Raw mean | Calibrated mean | Observed win rate | Raw Brier | Calibrated Brier | Raw logloss | Calibrated logloss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0/6 | 32 | 37.35% | 49.32% | 40.63% | 0.19662 | 0.19445 | 0.57898 | 0.57821 |
| 6/6 | 115 | 48.20% | 59.25% | 51.30% | 0.22478 | 0.22979 | 0.63944 | 0.65010 |

- 0/6: small improvement in Brier (-0.00217) and logloss (-0.00077), but only 32 races.
- 6/6: both metrics worsen (Brier +0.00501; logloss +0.01066) on 115 races.
- Both calibrated means overshoot the observed Dec28 win rate, especially 6/6 (59.25% predicted vs 51.30% observed). This indicates possible one-day calibration drift or sample noise; it is not evidence that the map is robustly calibrated forward.
- Dec28 is one calendar-day cluster only. No day-cluster confidence interval or meaningful between-day stability estimate can be calculated from a single test date.

## Interpretation and decision
**HOLD — do not promote top-1 calibration.** The 0/6 result is directionally positive but very small and low-sample. The 6/6 bucket, which has the larger test sample, regresses on both proper scoring metrics and materially overpredicts the winner rate. This is a direct prospective counterexample to assuming the historical Batch326 gains will persist.

Keep raw top-1 probability as the live/control value. Retain the calibration map only as a shadow research candidate pending several additional independent forward dates. Report bucket-specific results and daily direction; require a larger multi-day forward window before reconsidering.

Calibration is monotone within each bucket and does not change top-1 ordering. This batch does not evaluate alternative tickets or trifecta ROI. No production files, model weights, ticket selection, staking, or schedules changed.
