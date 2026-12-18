# Pre-deadline course snapshot quality audit (2026-12-19)

## Scope
Audited the exact paired sample used in `course_signal_three_way_ticket_test_20261219.md`: races from 2026-11-25 through 2026-12-18 that have a `base_only` ticket row and six racer-history rows with six unique `snapshot_course_number` values covering courses 1–6.

- Paired base-only races in the date window: 1,934
- Complete six-course paired races: 688
- All six rows in each eligible race share one `snapshot_captured_at` timestamp.

## Timing quality
The recorded `snapshot_minutes_before_deadline` is the same across all six racer rows in each eligible race.

- Median capture time: 2.15 minutes before deadline
- Minimum / maximum: 0.02 / 21.00 minutes before deadline
- Captured within 15 minutes of deadline: 676 / 688 (98.26%)
- Captured within 10 minutes of deadline: 637 / 688 (92.59%)
- All 688 captures are pre-deadline; none are post-deadline.

## Course identity / change
- In 81 / 688 races (11.77%), at least one racer’s snapshot course differed from their entry lane.
- 607 / 688 races had no course change.
- Across all 4,128 racer rows, 238 rows had a snapshot course different from entry lane.
- In this paired sample, `snapshot_course_number` matched `race_preview_course_number` on every row where both were available.

Examples of observed pre-race course changes include 2→3, 3→4, 4→5, 5→2, and 6→2. These are recorded changes in course assignment, not assumptions inferred from finishing order.

## Interpretation
The 688-race course-signal ticket test uses genuinely pre-deadline course snapshots, not result-derived course positions. The sample is concentrated close to the deadline (median 2.15 minutes), which is useful for capturing late entry changes. However, the eligible sample is still selected: it requires six complete, unique course numbers and a matching `base_only` prediction record. It should not be generalized to races with missing or incomplete snapshots.

This audit improves confidence in the provenance and timing of the feature used in the prior shadow test; it does not increase the holdout size or establish production readiness. The earlier decision remains unchanged: keep the combined course-order + racer course-specific prior win-rate policy in shadow research only, preserve the longshot/backup pathway, and do not change live code or stakes.
