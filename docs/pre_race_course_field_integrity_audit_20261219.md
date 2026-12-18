# Pre-race course field integrity audit (2026-12-19)

## Scope
Audited the exact 688-race sample used by `course_signal_three_way_ticket_test_20261219.md`, selecting each racer's latest available pre-deadline row by minimum non-negative `snapshot_minutes_before_deadline`.

- Base-only paired race keys in the combo file: 1,934
- Complete six-course races after matching racer snapshots: 688
- Boat-level rows: 4,128
- Snapshot timing: median 2.13 minutes before deadline; p10 0.25, p90 9.03, range 0.02–21 minutes.

## Field integrity findings

| Check | Result |
|---|---:|
| `snapshot_course_number` differs from entry lane | 238 / 4,128 (5.77%) |
| `snapshot_course_number` differs from `race_preview_course_number` | 0 / 4,128 (0.00%) |
| `snapshot_course_number` differs from `course_number` | 198 / 4,128 (4.80%) |

Every eligible race has exactly one snapshot boat assigned to each course 1–6.

## Interpretation
1. `snapshot_course_number` and `race_preview_course_number` are exact duplicates in this sample. They must be treated as one signal, not two independent confirmations.
2. The snapshot course differs from the entry lane for 5.77% of boats. So the feature is not merely a relabeling of entry lane; it captures a pre-race course assignment change in a meaningful minority of cases.
3. The snapshot course differs from `course_number` for 4.80% of boats. This field relationship needs source-level clarification before interpreting every mismatch as a real course change; the two columns may have different semantics or capture timing.
4. The 688-race holdout's latest snapshots are generally close to deadline (median 2.13 minutes), but the range extends to 21 minutes. A stricter timing sensitivity check is still needed.

## Decision
The previous course-signal result remains a promising shadow result, but it should be described as a single pre-race course-assignment signal plus a separate historical racer-by-course win-rate signal. Do not count snapshot course and preview course as separate features. Before production consideration, rerun the same frozen test under timing caps (e.g. 5 minutes and 2 minutes), and verify the precise meaning of `course_number` against its data source. No live code or production settings changed.
