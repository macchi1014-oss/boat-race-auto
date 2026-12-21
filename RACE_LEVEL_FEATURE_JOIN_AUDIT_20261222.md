# Race-level pre-race feature join audit — 2026-12-22

## Scope
Research-only audit of the research branch data. No production files or live prediction logic were changed.

Sources:
- `data/second_gen_hierarchical_st_features.csv`
- `data/snapshots/official/20261219.part000.jsonl`
- `data/snapshots/official/20261220.part000.jsonl`
- `data/snapshots/official/20261221.part000.jsonl`

The feature table contains 24,846 boat-level rows across 2026-11-25 through 2026-12-21. Its `feature_cutoff_rule` is `strictly_before_target_date`; its compound key (date, stadium, race, feature_course) is unique. Feature course provenance is retained: 17,277 rows use `snapshot_course_number`, 7,569 use `entry_number_fallback`.

## Correct latest-snapshot join
Official snapshot files contain multiple captures per race. The audit therefore selects the latest `captured_at` record per (date, stadium, race), then checks six-boat completeness and joins each official boat's `entry_number` to the corresponding `feature_course` row. This is a pre-race join; no result, payout, or post-start data is used.

| Date | Unique races | All six have ST | All six have exhibition time | All six have course | All three fields complete | Six-boat feature join |
|---|---:|---:|---:|---:|---:|---:|
| 2026-12-19 | 138 | 133 | 133 | 134 | 133 | 137 |
| 2026-12-20 | 168 | 167 | 167 | 168 | 167 | 167 |
| 2026-12-21 | 140 | 135 | 135 | 138 | 135 | 136 |
| **Total** | **446** | **435** | **435** | **440** | **435** | **440** |

Thus 435/446 races (97.53%) have all six boats' ST, exhibition time, and course in the selected latest official snapshot. 440/446 (98.65%) have a complete six-boat join to the historical feature table, even if one or more official exhibition fields are missing. The intersection of the three required snapshot fields and six-boat historical feature join is not yet counted at the per-race level in this summary; do not assume it equals 435.

## Important caveats / next step
- The join is by entry/course lane, not racer number, because the official beforeinfo boat objects do not expose racer number in this payload. The historical feature table is indexed by feature course; course provenance must remain visible.
- The 435 count is data completeness, not predictive improvement and not an ROI result.
- The selected latest snapshot may be earlier than the final available snapshot if capture ordering is not chronological; currently the selection uses lexicographic ISO timestamp ordering, which is safe for these normalized timestamps.
- Next, create the race-level feature matrix only for races where all required fields are present, retain per-feature missingness and provenance, and derive simple pre-race spreads/ranges (ST, exhibition time, prior ST mean/std, motor top-2, main-axis concentration). Before any model selection, freeze rules using train-only data and evaluate only on future untouched dates. The repeatedly inspected 2026-12-13–21 period is exploratory, not a fresh holdout.
- No candidate policy is adopted. Production remains untouched.
