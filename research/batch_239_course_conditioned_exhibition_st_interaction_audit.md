# Batch 239: Course-conditioned exhibition / ST interaction audit

## Objective
Determine whether exhibition-time rank and exhibition ST rank should be treated as one global additive signal or as course-conditioned evidence. This is a descriptive analysis of the existing as-of aligned, settled complete subset. It does not change model weights.

## Frozen source
- Source: `data/official_beforeinfo_asof_audit.json` on `main`
- Source blob SHA: `bf2b87816f249f2a299906450a84e34e0235b9d7`
- Complete settled subset: 713 races / 4278 boat observations
- The source excludes post-prediction snapshots from prediction-time inputs.
- The existing six-ticket baseline on this subset: 24.54% hit rate, 67.57% ROI. This is a historical simulation, not a new model test.

## Pooled descriptive signal
| Group | Boat observations | Win rate | Top-3 rate | Mean finish |
|---|---:|---:|---:|---:|
| Both exhibition-time and ST ranks top 2 | 628 | 27.23% | 67.04% | 2.914 |
| Time rank top 2 only | 944 | 23.84% | 56.57% | 3.183 |
| ST rank top 2 only | 907 | 15.44% | 50.72% | 3.481 |
| Neither rank top 2 | 1799 | 9.84% | 40.24% | 3.881 |

The pooled both-top group wins about 2.77 times as often as neither-top. This is an association, not a causal effect or proof that adding the feature improves six-ticket predictions.

## Course-specific win rates
| Course | Both top 2 (n / win%) | Time only (n / win%) | ST only (n / win%) | Neither (n / win%) |
|---|---:|---:|---:|---:|
| 1 | 186 | 61.3% | 198 | 67.7% | 143 | 55.9% | 186 | 46.2% |
| 2 | 98 | 25.5% | 155 | 14.2% | 152 | 12.5% | 308 | 9.1% |
| 3 | 87 | 12.6% | 153 | 22.9% | 166 | 12.0% | 307 | 9.1% |
| 4 | 94 | 16.0% | 148 | 12.2% | 146 | 8.2% | 325 | 7.1% |
| 5 | 86 | 5.8% | 136 | 7.4% | 153 | 3.9% | 338 | 2.7% |
| 6 | 77 | 1.3% | 154 | 3.9% | 147 | 2.0% | 335 | 0.9% |

## Findings
1. A single global rule such as “both exhibition ranks top 2 = strongest” is too crude. Course 1 time-only is 67.7% win (n=198), above both-top 61.3% (n=186); the extra ST-top condition does not improve this descriptive slice.
2. Course 3 time-only is 22.9% (n=153), above both-top 12.6% (n=87). The combined rank signal is not monotonic across courses.
3. Courses 2 and 4 show stronger both-top slices than their time-only and ST-only groups, but sample sizes remain moderate and confidence intervals overlap in several comparisons.
4. Courses 5 and 6 have low absolute win rates across all groups; a good exhibition rank does not erase lane/course difficulty.
5. The evidence supports course-conditioned interactions and uncertainty-aware shrinkage as research candidates, not hard filters.

## Decision
- Global additive exhibition/ST bonus: HOLD.
- Course-conditioned interaction feature: ADVANCE TO RESEARCH-ONLY CHRONOLOGICAL TEST.
- Hard exclusion based on rank group: REJECT.
- No production code, coefficients, workflows, or predictions changed.

## Next test specification
Use a chronological split by race date. Learn course × time-rank × ST-rank effects only on earlier dates, shrink sparse cells toward course-level priors, freeze the feature transform, then evaluate later dates. Compare against the existing model on exactly the same eligible races using hit rate, ROI with a payout cap, log loss/Brier if calibrated probabilities are available, and per-course stability. Do not select thresholds using holdout payouts.
