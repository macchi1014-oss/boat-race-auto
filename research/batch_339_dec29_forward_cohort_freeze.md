# Batch339 — 2026-12-29 forward cohort freeze and calibration eligibility audit

## Purpose
Preserve the next genuinely prospective cohort for the top-1 calibration work. This is a readiness/data-integrity audit, not a performance evaluation.

## Source snapshot
- Repository: `macchi1014-oss/boat-race-auto`
- Branch: `main`
- `data/predictions.csv` blob SHA: `4bf1b4e4f74c61ca4a75536c1218f05813e51a08`
- `data/race_results.csv` blob SHA: `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- Exact race key: date + stadium_number + race_number.
- Prediction rows: 5,730; result rows: 5,418.
- Latest settled result date: 2026-12-28.

## 2026-12-29 cohort
- Prediction rows: 216.
- Settled result rows: 0.
- `course_known_count`: 0 for all 216 rows.
- Selection model: `pairwise_plackett_luce_2025_v1` for all 216 rows.
- Therefore all 216 rows are in the 0/6-course-known regime; none are eligible for the 6/6 lane-1 calibration map tested in Batch337/338.
- Do not score hit rate, Brier, log loss, or ROI until matching settled outcomes exist.
- Do not mix these 216 rows into the 6/6 calibration evaluation.

## Recent course-coverage context
| Date | Predictions | 0/6 course known | 6/6 course known | Settled results present |
|---|---:|---:|---:|---|
| 2026-12-25 | 180 | 33 | 118 | Yes |
| 2026-12-26 | 156 | 37 | 97 | Yes |
| 2026-12-27 | 192 | 37 | 123 | Yes |
| 2026-12-28 | 180 | 32 | 115 | Yes |
| 2026-12-29 | 216 | 216 | 0 | No |

## Decision
- Status: **HOLD — outcome evaluation pending**.
- Keep Batch337/338 calibration coefficients frozen; no refitting on this cohort.
- Once outcomes are available, evaluate the 0/6 and 6/6 cohorts separately. The Dec29 cohort can contribute only to the 0/6 evaluation unless course data is subsequently captured before prediction close (do not retroactively relabel).
- No production code, scoring, ticket selection, stake, or workflow changes.
- This audit establishes cohort availability only; it is not evidence of predictive improvement.

