# Batch 328 — frozen top-1 calibration first forward-day check

## Purpose
Evaluate the Batch326 top-1 logistic calibration on a genuinely later date, using coefficients fitted only on settled data through 2026-12-27. Raw probability remains the control. This is research-only and does not alter rankings or tickets.

## Immutable inputs from main
- `data/predictions_probability_shadow.csv`: SHA `71a93105f2a901567533d072370117084ae7b1a0`
- `data/results_probability_shadow.csv`: SHA `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Exact race join: date + stadium_number + race_number.
- Training cutoff: 2026-12-27 inclusive.
- Forward evaluation date: 2026-12-28 only.
- Target: whether the predicted top-1 lane wins the race.
- Buckets kept separate: course_known_count 0 and 6. The 1–5 fallback cohort is excluded.

## Frozen calibration maps
Fit logistic recalibration separately by bucket on settled rows through Dec27:
`calibrated = sigmoid(intercept + slope * logit(raw_top1_probability))`

| Bucket | Training rows | Intercept | Slope |
|---|---:|---:|---:|
| 0/6 | 561 | 0.6472063270 | 1.2313703001 |
| 6/6 | 2,643 | 0.4950703778 | 1.0936777252 |

Coefficients were not refit on Dec28. These are the frozen candidate maps for this first forward-day evaluation, not production parameters.

## Dec28 forward results

### By bucket
| Bucket | Races | Raw mean | Calibrated mean | Observed win rate | Raw Brier | Calibrated Brier | Raw logloss | Calibrated logloss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0/6 | 32 | 37.35% | 49.32% | 40.63% | 0.19662 | 0.19445 | 0.57898 | 0.57821 |
| 6/6 | 115 | 48.20% | 59.25% | 51.30% | 0.22478 | 0.22979 | 0.63944 | 0.65010 |
| Combined | 147 | 45.84% | 57.09% | 48.98% | 0.21865 | 0.22210 | 0.62628 | 0.63445 |

- 0/6: small improvement in both Brier and logloss, but only 32 races.
- 6/6: both Brier and logloss worsen across 115 races.
- Combined: calibration worsens both metrics; mean predicted probability 57.09% overshoots observed 48.98%, while raw mean is 45.84%.

## Interpretation and limitations
1. This is the first forward-date evaluation with coefficients fitted strictly before the test date; no Dec28 outcomes were used to fit the maps.
2. Only one calendar day and 147 races are available. This is an initial signal, not enough for a stable calibration conclusion or uncertainty estimate.
3. The 0/6 result is small-sample and should not override the combined negative result.
4. Calibration does not change within-bucket top-1 ranking because each map is monotone. No ticket selection, trifecta hit rate, or ROI improvement is implied.
5. The Dec28 probability-shadow data were not used in training; future dates must also be scored without same-date refitting.

## Decision
**HOLD — do not promote top-1 calibration.** Keep raw top-1 probability as the operational/shadow control. Continue the frozen coefficient test on later dates without refitting; report cumulative and per-day Brier/logloss separately for 0/6 and 6/6. Reconsider only after a larger forward window shows consistent improvement, especially in the 6/6 bucket.

No production files, model weights, ranking, ticket selection, staking, or schedule changed.
