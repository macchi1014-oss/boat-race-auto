# R5-R8 high-payout axis-lane decomposition (2026-12-19)

## Scope
Research-only analysis of 112 races with payout >= ¥10,000 in R5-R8. Source: `data/second_gen_axis_miss_profile.csv`. No production code or predictions changed.

## Outcomes by predicted first-axis lane
| Predicted axis | n | Axis correct | Actual winner in top four | Six-ticket hits |
|---|---:|---:|---:|---:|
| 1 | 16 | 6.3% | 93.8% | 0 |
| 2 | 17 | 5.9% | 76.5% | 0 |
| 3 | 16 | 37.5% | 81.3% | 0 |
| 4 | 19 | 10.5% | 52.6% | 0 |
| 5 | 23 | 8.7% | 56.5% | 1 (4.3%) |
| 6 | 21 | 19.0% | 61.9% | 1 (4.8%) |

## Interpretation
1. There are at least two different failure patterns:
   - Axis lanes 4-6: actual winner is outside the model's top four in a large share of cases (especially axis 4: 9/19, axis 5: 10/23, axis 6: 8/21). This is a candidate-ranking / scenario-recognition problem.
   - Axis lanes 1-3: winner is usually in the top four, but tickets still almost never hit. This points more toward first-place ordering and/or second-third combination coverage than simple candidate omission.
2. Axis lane 3 has the best axis-correct rate (6/16) and 13/16 winner-in-top-four, yet zero six-ticket hits. It is a useful cohort for testing second/third-position coverage and whether the current ticket permutations under-cover high-variance outcomes.
3. Axis lane 1 has 15/16 winner-in-top-four but only 1/16 axis-correct. That is a classic "winner candidate included but not assigned first" failure.
4. R5-R8 by individual race number among axis-miss/unhit cases:
   - R5: 19 cases; winner in top four 63.2%.
   - R6: 32 cases; 62.5%.
   - R7: 16 cases; 50.0%.
   - R8: 28 cases; 71.4%.
   The prior zero-hit observations for R6/R7 are real in this sample, but the candidate-list miss rate also varies and the cell sizes remain modest.

## Important caution
These are retrospective slices of a single 1,934-race data set, not independent forward validation. Payout is used only to label the outcome group. Do not deploy lane-specific weights from these figures. Stadium-level cells are mostly too small for venue-specific rules.

## Next experiment
Run a shadow-only ticket construction test on R5-R8:
- Cohort A: winner included in top four but not in first position; test alternate first-axis coverage without changing the candidate set.
- Cohort B: winner outside top four; test candidate-generation features separately, prioritizing entry-course intent / actual course, venue-course priors, and conditions.
- Within cohort A, inspect axis-lane 3 cases for second/third permutation coverage.
- Select any parameters only on earlier dates, then evaluate on later dates with strict chronological holdout. Report six-ticket hit rate, ordinary-race hit rate, and ROI side by side.
