# Course signal snapshot integrity audit (2026-12-19)

## Scope
Rechecked the exact paired sample used by `course_signal_three_way_ticket_test_20261219.md`: races present in both `racer_history.csv` and the `base_only` rows of `second_gen_hierarchical_st_combo.csv`, with six unique pre-race snapshot courses covering 1–6.

- Paired eligible races: 688 (371 train / 317 frozen holdout).
- Snapshot timing was present for all 4,128 racer-rows.
- Snapshot timing relative to deadline: minimum 0.02 min, median 2.13 min, 90th percentile 9.03 min, maximum 21 min before deadline.
- No eligible row had a negative or missing minutes-before-deadline value.
- 238 of 4,128 racer-rows (5.77%) had snapshot course different from entry lane.
- At least one racer changed course in 81 of 688 races (11.77%).

## Interpretation
The course field is not simply copied from entry lane: the paired sample contains genuine recorded course changes. All rows in the test sample were timestamped before the deadline, with the latest recorded snapshot no later than 0.02 minutes before deadline. This supports treating the field as pre-deadline information for this sample.

However, most snapshots are very close to deadline (median 2.13 minutes). This is a near-deadline feature, not an early forecast signal. Any future production-oriented test must preserve the same cutoff and explicitly measure performance at earlier cutoffs (e.g. 10, 5, and 1 minute) rather than assuming this result is available earlier.

## Decision
This audit does not change the previous decision: keep the combined course-order + racer course-specific prior win-rate policy in shadow research only. The 317-race holdout remains below the 500-race evidence threshold; preserve the longshot/backup path and do not change live tickets.
