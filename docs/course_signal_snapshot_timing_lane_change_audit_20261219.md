# Course-signal snapshot timing and lane-change audit (2026-12-19)

## Purpose
Audit whether the 688-race paired sample used in `course_signal_three_way_ticket_test_20261219.md` was based on genuinely observed pre-race course assignments, and how often those assignments differed from entry lanes.

## Method
- Joined `data/racer_history.csv` to races with a `base_only` record in `data/second_gen_hierarchical_st_combo.csv`.
- Required exactly six racer rows, six unique `snapshot_course_number` values covering 1–6.
- Used the same date split as the ticket test: train through 2026-12-10; holdout from 2026-12-11 through 2026-12-18.
- Compared `snapshot_course_number` with `entry_number`; checked `snapshot_minutes_before_deadline` for each racer row.

## Findings
- 688 paired complete-course races: 371 train, 317 holdout.
- 81/688 races (11.77%) had at least one racer whose snapshot course differed from their entry lane; 607/688 (88.23%) had all six snapshot courses equal to entry lanes.
- Train: 40/371 races (10.78%) had any lane/course change.
- Holdout: 41/317 races (12.93%) had any lane/course change.
- Across the 4,128 racer rows, 238 (5.77%) had a changed course.
- In this paired sample, snapshot timing relative to deadline: median 2.15 minutes; 10th percentile 0.25 minutes; 90th percentile 9.03 minutes. 3,132/4,128 rows (75.87%) were captured less than five minutes before deadline.
- All six racer rows within each paired race shared the same recorded minutes-before-deadline value (zero within-race spread).

## Interpretation and limitations
1. The snapshot course is pre-deadline and synchronized within each race, but usually very late: median 2.15 minutes before deadline. This is useful as a near-final entry/course signal, not an early forecast.
2. The large ticket lift in the prior test cannot be attributed mainly to lane changes: 88.23% of paired races had no change from entry lane. The result is more broadly a course-order/racer-course-history ranking signal.
3. A separate frozen subgroup evaluation is needed for the 81 races with actual lane changes versus the 607 without changes. The current 317-race holdout remains below the agreed 500-race threshold.
4. Do not promote the course feature to production based on this audit. Keep the current result in shadow research and preserve the separate longshot/backup pathway.

No production prediction code, ticket count, stake, or workflow was changed.
