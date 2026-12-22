# Joint racer-entry course probability shadow — 2026-12-23

Research-only evaluation. No production code, scheduled workflow, or prediction tickets were changed.

## Purpose

The previous two-stage experiment improved overall course probability scores but degraded logloss and Brier on boats that actually changed course. This follow-up tests a simpler joint distribution that avoids a separate change-probability × destination multiplication.

For each target date, using only records strictly earlier than that date:

1. Build a six-course venue+entry distribution with Dirichlet smoothing (0.5 per course).
2. Count each racer's historical course outcomes for the same entry lane across venues.
3. Shrink the racer+entry distribution toward the venue+entry distribution:

`P(course=j) = (racer_entry_count_j + k × venue_entry_probability_j) / (racer_entry_sample_count + k)`

This is a single six-class distribution, including the unchanged entry lane.

## Data and protocol

- Source: `data/racer_history.csv` on `research/multi-team-pilot`.
- 25,842 rows; 25,839 valid observations.
- Hyperparameter selection window: rolling dates 2026-12-07 to 2026-12-16 (10 dates); each date scored from earlier dates only.
- Locked forward holdout: 2026-12-17 to 2026-12-21 (5 dates).
- Holdout: 4,608 boat observations, including 413 actual course changes.
- Compared with the direct venue+entry six-course distribution.
- No target-date outcomes were used to construct that date's prediction.

## Hyperparameter selection

On the 10-date selection window, racer+entry shrinkage strength k=8 had the lowest aggregate logloss among tested values (1, 2, 4, 8, 16, 32, 64, 128): 0.388846. k=4 had a slightly lower Brier score (0.167718 vs 0.168217), but k=8 was selected by the predeclared primary criterion, logloss, and then held fixed for the forward dates.

## Locked forward holdout

| Metric | Venue+entry baseline | Joint racer+entry k=8 | Difference |
|---|---:|---:|---:|
| Top-1 course | 91.037% | 91.146% | +0.109 pp |
| Top-2 course | 96.311% | 96.571% | +0.260 pp |
| Logloss | 0.383310 | **0.369617** | **−0.013693** |
| Multiclass Brier | 0.163707 | **0.157365** | **−0.006342** |

### Actual course-change subset (413 boats)

| Metric | Venue+entry baseline | Joint racer+entry k=8 | Difference |
|---|---:|---:|---:|
| Top-1 destination/course | 0.000% | 1.211% | +1.211 pp |
| Top-2 coverage | 58.838% | 61.743% | +2.905 pp |
| Logloss | 3.217411 | **3.134458** | **−0.082953** |
| Multiclass Brier | 1.637405 | **1.565269** | **−0.072136** |

Top-1 on this subset is very low for both because the baseline's most probable class is almost always the registered entry lane. The paired improvement is small in absolute terms; do not interpret it as a high-accuracy destination predictor.

### Five individual forward dates

All five dates improved in overall logloss and Brier. The changed-boat subset improved on four of five dates; Dec21 changed-boat logloss was slightly worse (+0.017436), while Brier improved.

| Date | All-boat logloss delta | All-boat Brier delta | Changed-boat logloss delta |
|---|---:|---:|---:|
| Dec 17 | −0.019183 | −0.009628 | −0.153939 |
| Dec 18 | −0.008954 | −0.004018 | −0.040859 |
| Dec 19 | −0.021660 | −0.009027 | −0.217467 |
| Dec 20 | −0.013855 | −0.003744 | −0.095870 |
| Dec 21 | −0.004724 | −0.005648 | +0.017436 |

## Interpretation and decision

This joint formulation addresses the prior failure mode better than the factorized two-stage combination: the changed-boat subset now improves on aggregate logloss and Brier, while the all-boat scores also improve on the locked five-date holdout.

However:
- Only five forward dates have been evaluated.
- The holdout is from the existing historical file, not a newly collected blind prospective period.
- The changed-boat top-1 rate remains extremely low.
- This is course probability evaluation, not a trifecta prediction or ROI test.
- The five dates are not enough to justify production deployment or staking changes.

**Decision: retain as a promising shadow candidate only.** Keep k=8 frozen for a genuinely new prospective period. Do not tune on Dec17–21 or promote it until it survives additional dates, venues, and changed-boat-only calibration checks.
