# Course-provenance exception audit — 2026-12-22

## Scope
Research-only follow-up to `RACE_LEVEL_FEATURE_QUALITY_CORRECTION_20261222.md`.
Source: `data/race_level_pre_race_features_quality_corrected_20261219_21.csv` (446 race rows).
No prediction rules, thresholds, or production workflows changed.

## Findings
- 446 races reviewed.
- 436 races have six prior-ST feature-course values matching the official pre-race snapshot course.
- 10 races have at least one mismatch; these contain 34 mismatching racer slots out of 60 slots.
- The 10 exception races split into:
  - 4 races with 5/6 matches.
  - 1 race with 1/6 matches.
  - 5 races with 0/6 matches.
- Across the 60 racer slots in those 10 races, the provenance labels are 29 `entry_number_fallback` and 31 `snapshot_course_number`.
- Exception dates/venues/races:
  - 2026-12-19: venue 2 R11 (0/6), venue 17 R12 (0/6), venue 13 R11 (0/6), venue 2 R12 (1/6)
  - 2026-12-20: venue 23 R9 (5/6)
  - 2026-12-21: venue 21 R5 (0/6), venue 16 R9 (5/6), venue 11 R11 (5/6), venue 7 R5 (5/6), venue 7 R11 (5/6)

## Interpretation and safeguards
- Do not interpret `actual_course_by_entry` (a result-side field) as a prediction-time feature. It is retained only for post-race comparison.
- The 10 exceptions must not be silently repaired by substituting entry number for actual course. A fallback is provenance, not evidence that the racer started from that course.
- The 5/6 cases are materially different from the 0/6 cases and should be reviewed at racer-slot level before any course-conditioned ST effect is tested.
- For the next prospective feature table, retain separate fields for official pre-race course, prior-ST feature course, feature-course source, and a mismatch flag. Exclude course-conditioned ST interactions when source is fallback or mismatch is unresolved.
- Keep F/L/unknown start statuses categorical; only NORMAL numeric ST values may enter spread calculations.

## Forward-data pipeline check
The existing `.github/workflows/main.yml` already runs `racer_history_collector.py` and `race_snapshot_history_collector.py` after the daily data job. The research branch currently contains 2026-12-22 race snapshots, while its checked-in `racer_history.csv` ends at 2026-12-21. This is consistent with racer history being appended only when race results are present; it is not evidence of a failed pre-race capture.
The corrected 446-race matrix is a static research artifact. No dedicated repeatable builder for that exact quality-corrected matrix was found in the branch tree. A future daily matrix builder is therefore a necessary next engineering task before a genuine prospective feature test can accumulate automatically.

## Decision
HOLD. Do not adopt a course-conditioned ST adjustment from these data. First resolve/flag the 10 exception races and automate reproducible daily feature-table generation on a research-only path. Production predictions remain unchanged.
