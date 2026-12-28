# Batch359: 2026-12-29 venue coverage and top1 concentration audit

## Scope
- Source: `data/predictions_probability_shadow.csv` on `research/multi-team-pilot`
- Frozen cohort date: 2026-12-29
- Source blob SHA: `52146b94d63d6721706ca73acc75516d30d60ab2`
- Outcome source: `data/race_results.csv` on `main`
- Outcome blob SHA: `d9e845e228fec934ce3f3c2339e0a628b3900bb9`

## Coverage correction
The 216-row cohort contains **18 active venues × 12 races**, not 24 venues × 12 races. Every represented venue has exactly 12 rows. The cohort is complete for the represented venues, but it does not represent all 24 venues on that date.

Venue numbers represented: 1, 2, 3, 4, 5, 6, 7, 9, 10, 12, 14, 16, 19, 20, 21, 22, 23, 24.

## Top1 lane concentration by venue
| Venue | Rows | Top1 lane 1 | Rate |
|---:|---:|---:|---:|
| 24 | 12 | 12 | 100.0% |
| 1 | 12 | 10 | 83.3% |
| 12 | 12 | 10 | 83.3% |
| 22 | 12 | 10 | 83.3% |
| 10 | 12 | 9 | 75.0% |
| 21 | 12 | 9 | 75.0% |
| 4 | 12 | 8 | 66.7% |
| 5 | 12 | 8 | 66.7% |
| 7 | 12 | 8 | 66.7% |
| 9 | 12 | 8 | 66.7% |
| 19 | 12 | 8 | 66.7% |
| 20 | 12 | 8 | 66.7% |
| 3 | 12 | 7 | 58.3% |
| 16 | 12 | 7 | 58.3% |
| 6 | 12 | 6 | 50.0% |
| 23 | 12 | 6 | 50.0% |
| 2 | 12 | 5 | 41.7% |
| 14 | 12 | 5 | 41.7% |

Across the 216 rows, top1 lane 1 occurs 144 times (66.7%). Venue 24 is a notable concentration outlier (12/12), while venues 2 and 14 are at 5/12.

## Outcome gate
- Results file latest date: 2026-12-28
- Settled results dated 2026-12-29: 0
- Dec28 settled results: 180
- Therefore no hit rate, ROI, or net-return claim can yet be made for the frozen Dec29 k=2 cohort.

## Interpretation and decision
This is a prediction-distribution and coverage audit only. Venue-specific top1 concentration does not prove actual lane-1 win probability or model error. The 18-venue coverage correction is important: do not describe this cohort as 24 venues.

**Decision: HOLD.** Preserve the frozen k=2 tickets unchanged. When results arrive, evaluate only the exact matched frozen rows, and report venue-level performance only with sample-size caveats. No production model changes.
