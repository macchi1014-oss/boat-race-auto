# Course snapshot and ticket-history coverage mismatch (2026-12-19)

This is a follow-up to `pre_deadline_course_snapshot_coverage_audit_20261219.md`.

## Main finding
The 688 paired races are not limited by a shortage of course snapshots alone. The two source files have different coverage patterns, so only a fraction of their records can be joined for a fair prediction comparison.

Across 2026-11-25 to 2026-12-18:
- `racer_history.csv`: 2,410 complete six-course snapshots.
- `second_gen_hierarchical_st_combo.csv`: 1,934 `base_only` ticket records.
- Exact date + venue + race intersection: 688 races.

## Date pattern
- Nov 25–Dec 3: ticket records are plentiful (126–192/day), but complete course snapshots are sparse (14–24/day); almost all complete snapshots have a matching ticket record.
- Dec 4–12: complete snapshots are plentiful (127–158/day), but ticket records fall to 25–40/day; only 18–34 races/day are paired.
- Dec 13: 172 complete snapshots, 117 ticket records, 85 paired.
- Dec 14–18: 151–160 complete snapshots/day, 33–51 ticket records/day, 29–48 paired/day.

The sharp coverage shift around Dec 4 suggests the data-collection and prediction-history pipelines were recording different subsets or operating with different eligibility conditions. The current files do not establish the exact cause.

## Recommended next diagnostic
Before creating more prediction variants, trace the write path and eligibility filters for:
1. `racer_history.csv` complete six-course rows;
2. `second_gen_hierarchical_st_combo.csv` `base_only` records;
3. the source race key (date, venue, race) and the exact prediction timestamp.

Then create a single joined audit table with one row per race and explicit missingness flags. Do not fill missing tickets by reconstructing them from post-race or otherwise future information. Only once the provenance is understood should the paired walk-forward test be expanded.

No live model, predictions, ticket selection, or stakes were changed.
