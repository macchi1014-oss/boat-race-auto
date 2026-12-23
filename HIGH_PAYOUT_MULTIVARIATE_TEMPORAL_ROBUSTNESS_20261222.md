# High-payout multivariate model: temporal robustness check (2026-12-22)

## Purpose
Check whether the 17-feature ridge-logistic high-payout ranking remains useful across successive dates, rather than relying on a pooled holdout average.

## Data and protocol
- Source files on `research/multi-team-pilot`: `data/racer_history.csv` and `data/second_gen_hierarchical_st_combo.csv`.
- Joined one race per date / stadium / race number; outcome is `payout_yen >= 10000` from `variant=base_only`.
- 2,071 matched races in the source window (2026-11-25 through 2026-12-21).
- Training window: 2026-11-25 through 2026-12-15 (1,797 races).
- Diagnostic window: 2026-12-16 through 2026-12-21 (274 races; 53 high-payout outcomes).
- 17 pre-race field features: national win rate (field mean/range/course-1 value), local win rate (mean/range/course-1), motor top-2% (mean/range/course-1), average start timing (mean/range/course-1), preview start timing (field mean/course-1), preview exhibition time (field mean/course-1), and course-change count.
- Missing feature values are imputed using training medians; features are standardized using training means/SDs. Ridge logistic penalty lambda=0.1. No diagnostic-window outcome was used to fit the model.
- Each date's top quartile is ranked by model score. Lift = top-quartile high-payout rate / that date block's overall high-payout rate.

## Results

Overall diagnostic window:
- 274 races; 53 high-payout outcomes (19.34%).
- Top quartile: 16/69 (23.19%); lift 1.199.
- Mean predicted probability 15.59%, below the observed 19.34% event rate (under-calibration).

Sequential date blocks:
| Window | Races | High payouts | Base rate | Top-quartile hits | Top-quartile rate | Lift |
|---|---:|---:|---:|---:|---:|---:|
| Dec 16-17 | 86 | 22 | 25.58% | 8/22 | 36.36% | 1.421 |
| Dec 18-21 | 188 | 31 | 16.49% | 8/47 | 17.02% | 1.032 |

Daily detail:
| Date | Races | High payouts | Base rate | Top-quartile hits | Top-quartile rate | Lift |
|---|---:|---:|---:|---:|---:|---:|
| 2026-12-16 | 42 | 12 | 28.57% | 4/11 | 36.36% | 1.273 |
| 2026-12-17 | 44 | 10 | 22.73% | 4/11 | 36.36% | 1.600 |
| 2026-12-18 | 51 | 12 | 23.53% | 3/13 | 23.08% | 0.981 |
| 2026-12-19 | 49 | 6 | 12.24% | 1/13 | 7.69% | 0.628 |
| 2026-12-20 | 42 | 7 | 16.67% | 1/11 | 9.09% | 0.545 |
| 2026-12-21 | 46 | 6 | 13.04% | 2/12 | 16.67% | 1.278 |

## Interpretation
The pooled top-quartile lift is modest and conceals a clear time instability: the ranking is stronger on Dec 16-17, then approximately neutral across Dec 18-21. Three of the four later days are below baseline. The model's mean probability also remains below the realized event rate. This is not evidence of a durable high-payout signal.

The Dec 16-21 window was already inspected in earlier exploratory work, so it is not a pristine holdout. The result is a robustness diagnostic, not a confirmatory estimate. Small daily samples are noisy. High-payout classification is not the same as expected ticket value, hit rate, or ROI.

## Decision
- Keep this model research-only; do not use it to change live picks, confidence labels, or stake sizing.
- Freeze the feature list, preprocessing, and coefficients before any new prospective shadow evaluation.
- Score genuinely new dates without retuning. Report calibration and top-quartile lift by date and venue, and separately calculate the ROI of actual candidate tickets.
- No production files or main branch logic were changed.
