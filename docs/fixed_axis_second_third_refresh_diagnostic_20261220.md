# Fixed-axis second/third-place refresh diagnostic — 2026-12-20

## Purpose
Test whether late official exhibition/course refresh can improve second/third-place combinations while preserving the saved prediction's first-place axis. This is a research-only diagnostic; no live prediction or wagering logic was changed.

## Data and paired construction
Source: `data/official_beforeinfo_12_20_shadow_history.csv`.
- 252 settled races with both saved baseline and late-refresh ticket lists.
- For each race, define the fixed axis as the first boat in the first saved baseline ticket.
- Retain only tickets from each policy whose first boat matches that fixed baseline axis.
- To make exposure equal within each race, compare the same number of tickets from both policies: the smaller of the two available same-axis ticket counts.
- Five races had no same-axis ticket in at least one policy and were excluded; 247 paired races remained.
- Total equalized exposure: 542 tickets per policy, ¥54,200 each.

This is deliberately a conditional diagnostic, not a six-ticket betting policy. Available artifacts contain only six tickets per policy, often split across two or more first-place axes; they do not contain a complete ranked list of second/third combinations conditional on a fixed axis.

## Results
| Policy | Races | Tickets | Hits | Hit rate per race | Stake | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Saved baseline, fixed baseline axis | 247 | 542 | 14 | 5.668% | ¥54,200 | ¥23,040 | 42.509% | -¥31,160 |
| Late refresh, filtered to same fixed axis | 247 | 542 | 12 | 4.858% | ¥54,200 | ¥15,870 | 29.280% | -¥38,330 |

Equalized ticket-count distribution per race: 1 ticket in 11 races, 2 tickets in 177 races, 3 tickets in 59 races.

## Interpretation
- On the common baseline axis and equalized ticket exposure, the late-refresh combinations did not improve outcomes: two fewer hits and ¥7,170 less return.
- This weakens the current hypothesis that the late refresh is useful mainly for rearranging second/third-place combinations while keeping the axis fixed.
- It does not prove that every form of second/third-place refresh is harmful. The available six-ticket lists are not a full conditional ranking, and the test has only 247 races with 542 total tickets per policy.
- Both policies remain deeply unprofitable. This result is not a deployment recommendation.

## Next data requirement
A proper six-ticket fixed-axis experiment requires the shadow scorer to export a complete ranked list of candidate second/third-place ordered pairs conditional on a specified fixed axis (or per-axis conditional probabilities). The evaluator can then choose exactly six distinct combinations per race, preserve the baseline axis, and compare against the baseline six tickets on a prospective date-held-out cohort. Do not manufacture missing candidates or tune on this retrospective sample.

## Safeguards
- Keep exhibition ST as a snapshot completeness gate only; it was not used as a model feature.
- Keep the existing live model and ticket/stake settings unchanged.
- Treat all results as hypothetical shadow evaluation, not actual purchases.
