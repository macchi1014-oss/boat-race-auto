# Batch 331 — 0/6 top1 lane heterogeneity diagnostic

## Scope
Exploratory, read-only diagnostic of raw top1 probability by predicted top1 lane. The goal is to check whether a single global calibration map may conceal lane-specific probability errors. This is not a fitted candidate and does not alter any production behavior.

## Sources
- `data/predictions_probability_shadow.csv` SHA: `71a93105f2a901567533d072370117084ae7b1a0`
- `data/results_probability_shadow.csv` SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Exact join key: date + stadium_number + race_number
- Cohort: course_known_count=0 only
- Train/descriptive window: 2026-12-05 through 2026-12-27 (n=561)
- Forward check: 2026-12-28 (n=32)
- Dec29 currently has 216 predictions and no settled results; it is not included in scoring.

## Historical raw top1 by predicted lane (Dec5–27)
| Predicted top1 lane | n | Mean raw probability | Observed win rate | Brier | Logloss |
|---:|---:|---:|---:|---:|---:|
| 1 | 332 | 40.84% | 64.46% | 0.28335 | 0.76530 |
| 2 | 78 | 34.47% | 34.62% | 0.21472 | 0.62054 |
| 3 | 71 | 35.40% | 28.17% | 0.20803 | 0.60509 |
| 4 | 35 | 31.94% | 25.71% | 0.19003 | 0.56731 |
| 5 | 25 | 30.03% | 32.00% | 0.21215 | 0.61324 |
| 6 | 20 | 28.20% | 15.00% | 0.14988 | 0.48250 |

Pooled historical raw top1 mean was 37.78% against 50.09% observed. The pooled gap is not uniform: predicted lane 1 shows the largest underprediction, while lanes 3–4 are slightly overpredicted in this descriptive sample. Lanes 5–6 have small samples and should not be interpreted as stable lane effects.

## Dec28 forward check by predicted lane
| Predicted top1 lane | n | Mean raw probability | Observed win rate | Brier | Logloss |
|---:|---:|---:|---:|---:|---:|
| 1 | 21 | 38.57% | 42.86% | 0.19987 | 0.58655 |
| 2 | 5 | 31.28% | 0.00% | 0.10322 | 0.38101 |
| 3 | 5 | 37.70% | 60.00% | 0.24434 | 0.67901 |
| 4 | 0 | — | — | — | — |
| 5 | 0 | — | — | — | — |
| 6 | 1 | 40.27% | 100.00% | 0.35677 | 0.90958 |

Dec28 is too small for lane-level inference. In particular, n=1 for lane 6 and n=5 for lanes 2–3 are not reliable estimates. The lane-1 forward result also does not reproduce the large historical underprediction gap, so a lane-specific adjustment is not justified from this single date.

## Interpretation
1. A single global calibration map may hide meaningful lane heterogeneity in the historical 0/6 cohort, especially the large lane-1 gap.
2. This may reflect model structure, race-state selection, or temporal/regime effects; this diagnostic cannot identify the cause.
3. The Dec28 forward sample is too small and its lane composition too uneven to validate lane-specific calibration.
4. Do not fit six separate lane maps, add lane multipliers, or alter ranking/ticket selection from these observations.

## Decision
**HOLD.** Keep raw top1 as the control and the frozen global recalibration as shadow-only. Add predicted-lane stratification to the next forward reports, but require multiple independent dates and adequate per-lane sample sizes before considering any lane-conditioned map. Dec29 results remain unavailable in the current source snapshot. No production code, scores, ticket selection, staking, weights, or schedules changed.
