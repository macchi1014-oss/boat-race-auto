# Pre-deadline course snapshot provenance and coverage audit (2026-12-19)

## Purpose
Audit the course-number field used by the three-way course-signal ticket test before extending or promoting that signal.

## Data and method
- Read `data/racer_history.csv` (22,110 racer rows; 3,685 race groups) and `data/second_gen_hierarchical_st_combo.csv` (13,538 candidate rows; 1,934 race groups).
- A complete course snapshot race requires exactly six racer rows and six unique `snapshot_course_number` values covering 1–6.
- Capture timing is taken from `snapshot_minutes_before_deadline`; all values in eligible groups are positive, and the six rows in each race share the same capture-time value to within 0.01 minute.
- The comparison is limited to stored historical data; no production files or predictions were changed.

## Coverage
- 2,410 race groups have six complete, unique snapshot course numbers.
- 688 of those also have corresponding rows in the hierarchical ticket dataset. This is the paired sample used in the prior three-way ticket test; it is not the total available course-snapshot history.
- The 688 paired races span all 24 dates from 2026-11-25 through 2026-12-18.
- In the paired 688 races, latest capture per race was:
  - 315 races within 0–2 minutes of deadline
  - 208 within 2–5 minutes
  - 114 within 5–10 minutes
  - 49 within 10–20 minutes
  - 2 beyond 20 minutes
  - Mean latest capture: 3.49 minutes before deadline
- Across all 2,410 complete course-snapshot races, the corresponding bins were 673, 722, 707, 306, and 2; mean latest capture was 4.90 minutes before deadline.

## Provenance checks
- In the paired 688 races, 238 of 4,128 racer rows (5.77%) had a snapshot course different from the entry lane.
- Across all 2,410 complete races, 952 of 14,460 racer rows (6.58%) differed from entry lane.
- `snapshot_course_number` and `race_preview_course_number` matched on every eligible row (zero mismatches). This is consistent with both fields representing the same recorded pre-race course assignment; it does not independently prove the original capture source or eliminate upstream data-source errors.
- All eligible capture times were before the deadline. The two records captured more than 20 minutes before deadline should be treated as stale relative to the other observations and excluded in a stricter sensitivity check.

## Implications
1. The previous 688-race evaluation was not limited by the amount of complete course-snapshot history alone. It was limited by the overlap with the stored hierarchical ticket/candidate dataset.
2. The paired sample's course information is generally recent (mean 3.49 minutes pre-deadline), but 51 races were captured more than 10 minutes before deadline. A sensitivity test excluding those 51 is warranted before treating the 34.07% hit rate / 105.67% ROI as robust.
3. The signal is based on the recorded pre-race course assignment, not an independently inferred tactical course choice. Since snapshot and race-preview course fields are identical in this dataset, do not count them as two independent signals.
4. Keep the course-order + racer course-rate feature in shadow only. Preserve the traditional longshot/backup pathway; the earlier 688-race test did not improve high-payout capture versus the fair baseline.
5. Next research priority: expand the common-generator paired evaluation to more of the 2,410 complete-course races, and run capture-age sensitivity bands (<=5, <=10, <=20 minutes). Do not alter live ticket selection until the larger frozen holdout is evaluated.

## Production impact
No changes to `main.py`, live predictions, ticket selection, stakes, or scheduled workflows.
