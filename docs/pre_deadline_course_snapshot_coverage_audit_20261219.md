# Pre-deadline snapshot course coverage audit (2026-12-19)

## Purpose
Check whether the pre-deadline `snapshot_course_number` used by the recent course-signal ticket experiment is genuinely available before the deadline, how often it differs from the entry lane, and how much of the history can support the paired ticket test.

## Data and method
- Source files: `data/racer_history.csv` and `data/second_gen_hierarchical_st_combo.csv`.
- Grouped racer-history rows by date, venue, and race.
- A complete-course race requires exactly six racer rows and six distinct valid `snapshot_course_number` values covering 1–6.
- A course change means at least one racer's snapshot course differs from their `entry_number`.
- The paired subset additionally requires a matching `base_only` ticket record.
- All timestamps and `snapshot_minutes_before_deadline` values were checked as recorded; no post-deadline negative values appeared in the eligible set.

## Coverage
- Complete six-course snapshots: 2,410 races across 24 dates (2026-11-25 to 2026-12-18).
- Complete snapshots with matching `base_only` ticket records: 688 races.
- In all 2,410 complete snapshots, 325 races (13.49%) had at least one course change; 952 of 14,460 racer rows (6.58%) differed from entry lane.
- In the 688 paired races, 81 (11.77%) had at least one course change; 238 of 4,128 racer rows (5.77%) differed from entry lane.

## Capture timing
For the 688 paired races, the recorded minutes before deadline were:
- Minimum: 0.02 minutes
- 10th percentile: 0.25 minutes
- Median: 2.13 minutes
- 90th percentile: 8.97 minutes
- Maximum: 21 minutes

Each eligible race had one recorded capture timestamp shared by its six racer rows. This is a late pre-deadline snapshot, not a sequence showing when a course change occurred. It supports using the observed course as a final-state feature, but cannot by itself reveal the timing or cause of the maneuver.

## Descriptive baseline split
Using the stored `base_only` six-ticket result records for the 688 paired races:
- Course-change races: 20/81 hits (24.69%).
- No-course-change races: 118/607 hits (19.44%).

This is descriptive only. The course-change group is small and may differ systematically in race conditions; it does not establish that course changes cause better prediction results or that the new course feature is responsible for the difference.

## Decision
The recent 317-race holdout result is based on a valid but late pre-deadline snapshot field. The source history contains a larger pool (2,410 complete snapshots), but the paired ticket-history file currently limits the directly comparable experiment to 688 races. Keep the course signal in shadow research. Next, expand the paired outcome/ticket history over the complete snapshot pool and test course-change races separately, while preserving a strictly chronological split and the longshot pathway. No production code, live picks, or stake settings were changed.
