# Multivariate high-payout diagnostic — 2026-12-22

## Purpose and safety boundary
Research-only diagnostic of whether a compact pre-race feature set can rank races that later return a trifecta payout of at least ¥10,000. This is not a ticket-selection or profitability model. No production code, predictions, combinations, or stake sizes were changed.

## Data and construction
- Branch: `research/multi-team-pilot`
- Inputs: `data/racer_history.csv` (25,842 racer rows) and `data/second_gen_hierarchical_st_combo.csv` (14,497 prediction rows).
- Parsed as quoted CSV; joined by date, stadium number, race number.
- One `base_only` prediction row per race; require at least 3 participant rows and non-null payout.
- 2,071 paired races across 27 dates.
- Target: payout >= ¥10,000.
- 17 pre-race race-level features: mean, range, and top1-axis values for national win rate, local win rate, motor top-2 percentage, average start timing; field mean and top1-axis start timing; field mean and top1-axis exhibition time; course-change count.
- Missing values imputed with training-period feature medians; standardization parameters calculated on training only.

## Chronological design
- Train: 2026-11-25 through 2026-12-10, 1,551 races.
- Validation: 2026-12-11 through 2026-12-15, 246 races.
- Later diagnostic test: 2026-12-16 through 2026-12-21, 274 races.
- Ridge logistic regression; lambda selected by validation log loss from {0.001, 0.01, 0.1, 1, 10}; selected lambda = 0.1.
- Refit on train + validation using frozen preprocessing and lambda, then score later diagnostic test.

## Results
| Metric | Validation | Later diagnostic test |
|---|---:|---:|
| Races | 246 | 274 |
| Actual high-payout rate | 15.85% | 19.34% |
| AUC | 0.577 | 0.585 |
| Log loss | 0.4326 | 0.4891 |
| Top-quartile selected rate | 17.74% | 24.64% |
| Top-quartile lift | 1.119 | 1.274 |
| Mean predicted probability | 15.90% | 15.83% |

Later-test constant baseline, using train+validation base rate (15.92%): log loss 0.4953. The multivariate model's 0.4891 is a small improvement, not a strong one. The model underestimates the later period's 19.34% event rate.

The validation lambda comparison was noisy: lambda 0.1 had best log loss (0.43258), while stronger regularization produced slightly higher AUC but worse log loss. This is a warning against treating a single metric or tiny validation block as decisive.

## Interpretation
This is a more encouraging ranking diagnostic than the failed single-feature frozen rule, but evidence remains weak:
- The later test has only 274 races and 53 high-payout outcomes.
- These dates overlap the Dec 13–21 period already inspected in the earlier univariate audit; this is not a pristine untouched holdout.
- High payout is not expected value. A model that identifies ¥10,000+ outcomes may still lose money after ticket coverage and stake costs.
- Calibration is imperfect; mean predicted probability materially undershoots the later-period event rate.
- No confidence interval or venue/season transport claim is made.

## Decision
Do not promote this model to live predictions, confidence labels, or stake sizing. Preserve as a research candidate only. The next valid test is a prospective frozen shadow run on future dates not used in feature exploration, with per-date and per-venue reporting, calibration, and actual ticket ROI tracked separately. A minimum decision gate should require stable lift across multiple dates and venues, plus a separate ticket-level ROI test; no adoption based on this 274-race diagnostic alone.
