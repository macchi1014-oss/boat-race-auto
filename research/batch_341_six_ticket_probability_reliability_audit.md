# Batch341 — six-ticket probability reliability audit

## Purpose
Check whether the live shadow field `six_ticket_probability` corresponds to the observed hit rate of the six displayed tickets. This is a probability-quality audit, not a change to ticket selection.

## Source snapshot
- `data/predictions_probability_shadow.csv` SHA: `2a3c61203c227306f3c56071a39063934e4f6e71`
- `data/results_probability_shadow.csv` SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Exact join key: date + stadium_number + race_number.
- Eligible rows with valid six-ticket probability: 3,590 settled races.
- Hit label cross-check: actual winning combination membership in concatenated main+backup candidates matched the stored main_hit/backup_hit flags for all 3,590 rows (zero mismatches).

## Overall and recent performance
| Cohort | n | Mean predicted six-ticket probability | Observed six-ticket hit rate | Brier | Log loss |
|---|---:|---:|---:|---:|---:|
| All settled rows | 3,590 | 33.13% | 29.92% | 0.22389 | 0.64896 |
| Dec 22–28 | 1,005 | 31.26% | 32.14% | 0.21361 | 0.61802 |
| 0/6 course known, all | 593 | 25.61% | 28.33% | 0.19675 | 0.58045 |
| 0/6, Dec 22–28 | 186 | 25.71% | 29.03% | 0.20745 | 0.60513 |
| 6/6 course known, all | 2,758 | 32.32% | 32.23% | 0.21217 | 0.61413 |
| 6/6, Dec 22–28 | 819 | 32.52% | 32.84% | 0.21501 | 0.62095 |

## Critical high-probability tail
The 80–100% probability band contains 87 settled races:
- Mean predicted probability: 89.01%.
- Actual six-ticket hit rate: 3/87 = 3.45%.
- 39 rows had course_known_count=2: 0/39 hits, mean predicted 87.97%.
- 44 rows had course_known_count=3: 2/44 hits, mean predicted 90.62%.
- 4 rows had course_known_count=4: 1/4 hits, mean predicted 81.33%.
- None of these 87 rows were 0/6 or 6/6; they were partial-course rows (2–4 known).

The hit label was independently reconstructed from the exact winning combination and candidate strings; the extreme gap is not caused by a disagreement between stored hit flags and ticket membership.

## Interpretation and caveats
- Overall average calibration is only moderately optimistic, but the upper tail is severely overconfident in this snapshot.
- The high-probability tail is small (87 races) and concentrated in partial-course coverage, so it must not be generalized to 0/6 or 6/6.
- Recent Dec22–28 aggregate calibration looks closer, but its probability bins have small counts and do not resolve the upper-tail failure.
- This is a major warning about the probability output, not proof that the six-ticket selector itself should be changed.
- Before any calibration fitting, audit partial-course feature construction, course-known mask semantics, the exact probability export path, and whether the six selected candidate strings correspond to the same probability dictionary used for summation. The inference code sums probabilities for the six candidate strings, but the extreme mismatch warrants a focused row-level reconstruction and partial-course stratification.
- Do not use the 80–100% values as confidence/staking signals.

## Decision
**HOLD — critical partial-course probability reliability issue.** Keep current live output untouched for now, but flag partial-course six-ticket probability as unreliable. Do not tune ticket selection or stakes from this field until the source of the tail mismatch is identified and corrected in a research-only branch.

No production code, scoring, ticket selection, stake, or workflow changed.
