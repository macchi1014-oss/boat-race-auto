# Batch 329 — Dec28 calibration complexity diagnostic and next-window status

## Purpose
Diagnose whether the Dec28 forward regression in the 6/6 bucket is specific to the full logistic map or also appears under a simpler intercept-only calibration. This is a diagnostic comparison only; Dec28 is not used to select a replacement. Also check whether another settled date is available.

## Immutable inputs on main
- `data/predictions_probability_shadow.csv`: SHA `71a93105f2a901567533d072370117084ae7b1a0`
- `data/results_probability_shadow.csv`: SHA `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Predictions: 4,044 rows, through 2026-12-29.
- Settled results: 3,801 rows, through 2026-12-28.
- Dec29 has prediction rows but no settled result rows in this source.
- Dec28 forward cohort remains 0/6=32 and 6/6=115 joined races.

## Diagnostic setup
For each bucket, train on settled data through 2026-12-27 only. Compare:
1. Raw probability control.
2. Intercept-only logistic calibration `sigmoid(A)`.
3. Full logistic calibration `sigmoid(A + B × logit(raw))` used in Batch328.

No Dec28 outcome is used for fitting. Dec28 is shown only as the already-open forward diagnostic window; this comparison is not used to declare a new winner or tune coefficients.

## Dec28 top-1 results
### 0/6 bucket
| Method | Mean probability | Observed win rate | Brier | Logloss |
|---|---:|---:|---:|---:|
| Raw | 37.35% | 40.63% | 0.19662 | 0.57898 |
| Intercept-only | 50.09% | 40.63% | 0.25017 | 0.69348 |
| Full logistic | 49.32% | 40.63% | 0.19445 | 0.57821 |

- Full logistic has a very small edge over raw on this 32-race sample.
- Intercept-only loses substantially, showing that a simple average-rate shift is not a safe substitute for the raw probability ranking.

### 6/6 bucket
| Method | Mean probability | Observed win rate | Brier | Logloss |
|---|---:|---:|---:|---:|
| Raw | 48.20% | 51.30% | 0.22478 | 0.63944 |
| Intercept-only | 59.18% | 51.30% | 0.25602 | 0.70543 |
| Full logistic | 59.25% | 51.30% | 0.22979 | 0.65010 |

- Both calibrated variants overpredict the observed win rate and score worse than raw.
- The failure is not fixed by dropping the slope term; the main issue is that the historical correction level overshoots this forward day's actual rate.
- The full map is less damaging than intercept-only, but still inferior to raw on both proper scoring metrics.

## Decision
**HOLD — raw probability remains the control; no calibration promotion.** The Dec28 6/6 regression is not resolved by a simpler calibration. The 0/6 full-map improvement is too small and based on only 32 races. A single calendar date cannot establish stability or justify re-fitting.

## Next gate
Wait for Dec29 settled results, then score that date against the same frozen coefficients and raw control without refitting. Keep 0/6 and 6/6 separate. Accumulate multiple independent date clusters before any reconsideration. No production files, weights, ticket selection, staking, or schedule changed.
