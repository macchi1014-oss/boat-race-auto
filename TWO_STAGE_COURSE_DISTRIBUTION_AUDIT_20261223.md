# Two-stage course distribution audit — 2026-12-23

Research-only. No production prediction code or live workflow was changed.

## Question

Can two individually promising models be combined into a full six-course probability distribution for every boat?

1. Estimate whether the racer changes from registered entry lane.
2. Conditional on a change, estimate the destination course.
3. Assign probability to the unchanged entry lane as (1-P(\text{change})), and distribute the remaining probability across the other five lanes.

All predictions below use only records dated strictly before the target date.

## Source and evaluation

- Source: `data/racer_history.csv` on `research/multi-team-pilot`.
- 25,842 raw rows; 25,839 valid racer-race observations.
- Rolling evaluation: 15 dates, 2026-12-07 through 2026-12-21.
- 13,896 boat-level predictions; 1,280 actual course changes (9.211%).
- Three consecutive five-date folds; every fold predicts each date from earlier dates only.
- This is a course-probability task, not a trifecta-ticket or ROI test.

## Component A — probability of a course change

Entry-lane baseline uses a Beta(1,9) prior. Candidate shrinks racer+entry history toward that entry-lane baseline with strength 10.

| Metric | Entry baseline | Racer+entry |
|---|---:|---:|
| Brier (lower better) | 0.080732 | **0.077800** |
| Logloss (lower better) | 0.286752 | **0.276987** |
| Accuracy at 0.5 | 90.789% | 90.803% |
| Mean predicted change rate | 8.676% | 8.679% |
| Observed change rate | 9.211% | 9.211% |

The improvement is in probability quality, not threshold accuracy. Calibration is reasonable in the large 0–10% and 10–20% bands. Higher-risk bands are underpredicted (20–30% band: 23.0% predicted vs 35.2% observed, n=531; 30–40%: 34.3% vs 68.3%, n=63). The upper bands are small and need more prospective data.

## Component B — destination conditional on a change

On the 1,280 changed boats, the racer-global destination distribution shrunk toward the venue+entry changed-boat distribution was compared with the venue+entry baseline. The independently reproduced results:

| Metric | Venue+entry baseline | Racer-global candidate |
|---|---:|---:|
| Top-1 destination | 58.750% | **63.281%** |
| Top-2 destination | 78.672% | **80.391%** |
| Logloss | 1.136791 | **1.066041** |
| Multiclass Brier | 0.576168 | **0.539480** |

This is a promising conditional classification signal. It does not by itself estimate the probability that a change occurs.

## Combined two-stage distribution — critical result

The combined candidate was compared with a direct six-course venue+entry distribution (Dirichlet 0.5 smoothing across all six courses). The candidate combines the racer+entry change probability with the racer-global conditional destination probabilities.

### All boats, same 13,896 observations

| Metric | Candidate minus baseline |
|---|---:|
| Top-1 course accuracy | +0.367 pp |
| Top-2 course coverage | +0.770 pp |
| Logloss | **−0.023701** |
| Multiclass Brier | **−0.008158** |

All three five-date folds improved in logloss and Brier:
- Dec 7–11: logloss −0.042764; Brier −0.015233; top-1 +1.243 pp.
- Dec 12–16: logloss −0.015450; Brier −0.004837; top-1 unchanged.
- Dec 17–21: logloss −0.016005; Brier −0.005593; top-1 unchanged.

By entry lane, logloss and Brier improved in all six lanes. By venue, both improved in 20 of 23 venues with at least 30 observations; three venues were worse on both metrics. This is encouraging but not proof of broad future stability.

### Changed boats only — the warning

For the 1,280 boats that actually changed course, the combined probability distribution did **not** beat the direct venue+entry baseline:

| Metric | Candidate minus baseline |
|---|---:|
| Top-1 course accuracy | 0.000 pp |
| Top-2 course coverage | +5.156 pp |
| Logloss | **+0.057381 (worse)** |
| Multiclass Brier | **+0.018086 (worse)** |

The conditional destination model can rank the destination better when evaluated only among changed boats, but multiplying those probabilities by the estimated change probability weakens the probability assigned to the actual destination. The combined model's overall gain is therefore largely driven by correctly assigning probability to unchanged entry lanes, not by a demonstrated improvement on the difficult changed-boat cases.

## Decision

**Do not promote the combined model.** Keep the two component findings separate in research.

Next experiment should focus on calibration of the joint event (P(\text{change and destination}=j)), especially the changed-boat probability mass. Compare:
- direct venue+entry six-course probabilities;
- change probability × conditional destination;
- a jointly fitted, prior-date-only five-destination model with a separate unchanged class.

Freeze any calibration choice on earlier dates and test on genuinely new dates. Require changed-boat logloss/Brier to stop deteriorating before connecting the result to a frozen six-ticket trifecta shadow. No ROI claim is supported by this audit.
