# R5-R8 axis-diversification forward check (2026-12-19)

## Purpose
Follow-up to the R5-R8 high-payout axis-miss diagnostic. Research only; no production prediction logic, ticket allocation, or `main.py` was changed.

## Method
- Source: `data/second_gen_axis_condition_grid.csv`, `variant=base_only`.
- R5-R8 only; 645 settled races across 24 calendar dates.
- Compared existing baseline backup tickets with predeclared fixed-two-axis and fixed-three-axis backup constructions. Each policy retains three main + three backup tickets (six unique tickets, hypothetical ¥100 each).
- Chronological split by whole calendar dates: train 2026-11-25 to 2026-12-10 (16 dates, 525 races); test 2026-12-11 to 2026-12-18 (8 dates, 120 races).
- Chose policy using training ROI only; fixed-two-axes ranked first (84.62% training ROI vs baseline 70.09%). Policy frozen before test.
- Payout is used only as a retrospective outcome label and for ROI calculation, never as a predictor.

## Frozen forward test
| Policy | Test hits | Hit rate | ROI | ¥10,000+ hits |
|---|---:|---:|---:|---:|
| Baseline | 24/120 | 20.00% | 66.46% | 0 |
| Fixed two axes (train-selected) | 25/120 | 20.83% | 69.25% | 0 |

Difference: +1 hit (+0.83 percentage points) and +2.79 ROI points. Both remain below break-even. The test period contained no high-payout races among the hits, so this holdout does not validate preservation or improvement of the longshot lane.

## Test by race number (same frozen test dates)
| Race | Test races | Baseline hits | Fixed-two-axis hits |
|---|---:|---:|---:|
| R5 | 26 | 8 | 8 |
| R6 | 27 | 4 | 5 |
| R7 | 26 | 6 | 5 |
| R8 | 41 | 6 | 7 |

The combined R6-R7 result is 10/53 for both baseline and fixed-two-axis. The suspected R6/R7 weakness was not corrected by this policy in the holdout.

## Retrospective full-sample result (not forward evidence)
Across all 645 R5-R8 races:
- Baseline: 139 hits (21.55%), ¥268,640 return, 69.42% ROI, 2 high-payout hits.
- Fixed two axes: 150 hits (23.26%), ¥316,410 return, 81.76% ROI, 3 high-payout hits.
- Fixed three axes: 133 hits (20.62%), ¥262,960 return, 67.95% ROI, 2 high-payout hits.

The full-sample uplift is larger than the forward uplift and must be treated as retrospective, partly in-sample evidence. It is not grounds for production adoption.

## Interpretation and next step
1. Two-axis backup diversification is a plausible shadow candidate for R5-R8 hit-rate improvement, but the forward gain is only one race in 120.
2. It does not explain or solve the R6/R7 high-payout misses; this holdout had zero high-payout hits to test that.
3. Keep the current production logic unchanged. Accumulate another untouched chronological window, explicitly monitoring high-payout capture and ordinary-race hit rate separately.
4. Continue the R6/R7 diagnosis using only pre-race features: venue, predicted first-axis lane, score gap, class mix, entry-vs-start-exhibition course mismatch, and data completeness. Do not use actual winning course or winning technique as predictors.
5. The separate course-direction forward test currently showed no ranking gain (winner rank-1 26.99% baseline vs 26.81% with direction feature); do not promote course-direction profiles to live weights.

## Caveats
- One short holdout of 120 races is noisy.
- All ticket returns are hypothetical, not actual user betting outcomes.
- Race-number slices are smaller still.
- The result does not establish profitability or future performance.
