
# Batch 320 — frozen backup-3 substitution profile (outcome-blind)

## Scope and input
Read-only descriptive audit of the frozen Dec28 backup-3 shadow rows. No result data, payout, or post-race field used.
- Input: `main:data/role_backup3_forward_shadow.csv`
- Blob SHA: `21aa7cc933db45bc0db92ea42efbda26c1bf35d9`
- Captured races: 180
- Distinct-ticket-set changes: 117
- Identical portfolios: 63

## Where does the reserved backup-3 ticket change the portfolio?
Changed-ticket races by venue:
| Venue | Changed races |
|---|---:|
| 1 | 9 |
| 2 | 7 |
| 3 | 7 |
| 4 | 8 |
| 5 | 7 |
| 7 | 7 |
| 10 | 8 |
| 12 | 7 |
| 14 | 8 |
| 16 | 7 |
| 17 | 10 |
| 18 | 10 |
| 20 | 8 |
| 22 | 6 |
| 24 | 8 |

Changed-ticket races by race-number band:
| Race band | Changed races |
|---|---:|
| 1-4R | 38 |
| 5-8R | 39 |
| 9-12R | 40 |

Reserved ticket first-place lane among changed rows:
| First-place lane | Count |
|---|---:|
| 1 | 19 |
| 2 | 14 |
| 3 | 20 |
| 4 | 22 |
| 5 | 16 |
| 6 | 26 |

The reserved ticket is already present in the role-specific top five in 43 races; in those cases the rule falls back to the role-specific sixth ticket. In 20 additional races, the reserved ticket already equals the role-specific sixth ticket, so the resulting six-ticket set is unchanged. These 20 are included in the 63 identical-portfolio races. This is why the fallback condition must be distinguished from a true ticket-set change.

## Interpretation
This profile is a cohort description only. Venue/race-band counts are not evidence that the candidate performs better at any venue or race number. Do not tune or exclude strata based on these counts. Once results settle, use the same strata as descriptive slices while preserving the all-race paired comparison and the 117 changed-ticket denominator.

## Decision
**HOLD — outcome-blind profile only.** Candidate remains frozen. No hit-rate/ROI claim, no model promotion, and no production changes.
