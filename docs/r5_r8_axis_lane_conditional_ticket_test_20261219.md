# R5-R8 axis-lane conditional ticket policy test (2026-12-19)

## Purpose
Test whether backup-ticket diversification should depend on the predicted first-axis lane. Research-only; no production logic changed.

## Method
- Source: `data/second_gen_axis_condition_grid.csv` (base_only) joined to `data/second_gen_axis_miss_profile.csv` for the pre-race predicted axis lane.
- R5-R8 only; 645 settled races.
- Chronological split by full dates: train 2026-11-25 through 2026-12-10 (525 races); frozen test 2026-12-11 through 2026-12-18 (120 races).
- Candidate policies: existing baseline, fixed two distinct backup first-place axes, fixed three distinct backup first-place axes.
- For the conditional policy, choose one of these three policies separately for each predicted axis lane using training ROI only; freeze all six choices before the test period.
- Six tickets per race, hypothetical ¥100 each. Payout used only for outcome/ROI evaluation.

## Training-selected lane policy
| Predicted axis | Training n | Selected policy |
|---|---:|---|
| 1 | 130 | Fixed two axes |
| 2 | 100 | Baseline |
| 3 | 84 | Fixed two axes |
| 4 | 84 | Fixed two axes |
| 5 | 65 | Fixed two axes |
| 6 | 62 | Baseline |

## Frozen test result
| Policy | Hits / 120 | Hit rate | ROI | High-payout hits (>=¥10,000) |
|---|---:|---:|---:|---:|
| Baseline | 24 | 20.00% | 66.46% | 0 / 26 |
| Fixed two axes | 25 | 20.83% | 69.25% | 0 / 26 |
| Fixed three axes | 25 | 20.83% | 82.76% | 0 / 26 |
| Axis-lane conditional | 24 | 20.00% | 57.94% | 0 / 26 |

The lane-conditional policy did not improve hit rate and had the lowest ROI. It appears the lane-specific training ROI choices did not generalize. Do not use axis-lane-specific backup rules.

## Frozen test by race number
| Race | n | Baseline hits | Fixed-two-axis hits | Conditional hits |
|---|---:|---:|---:|---:|
| R5 | 26 | 8 | 8 | 8 |
| R6 | 27 | 4 | 5 | 5 |
| R7 | 26 | 6 | 5 | 5 |
| R8 | 41 | 6 | 7 | 6 |

R6 gains one hit under fixed-two-axis diversification, but R7 loses one. Combined R6-R7 remains 9/53 for the fixed-two-axis policy versus 10/53 baseline? Reconciliation from this split: baseline R6+R7 = 10/53; fixed-two-axis = 10/53; conditional = 10/53. Therefore this policy does not solve the suspected R6/R7 problem.

## Decision
1. Reject the axis-lane conditional policy as a candidate for promotion.
2. Fixed two- and three-axis diversification each add one hit in this small test, but neither captured any of the 26 high-payout races.
3. Fixed-three-axis ROI is higher in this holdout because of returned payout value, not more hits; this is payout-sensitive and not enough to establish a repeatable advantage.
4. Keep current production tickets unchanged. Continue the high-payout pathway as a separate research lane and collect a longer untouched holdout.
5. For future comparisons, report ordinary hit rate, high-payout capture, and ROI separately; never select policy solely on retrospective full-sample ROI.

## Caveats
- Test contains only 120 races and 26 high-payout outcomes; zero high-payout hits means no policy is validated for longshots.
- Six lane-specific choices increase overfit risk even though each is selected on prior dates only.
- This is a shadow ticket-construction experiment, not actual betting performance.
