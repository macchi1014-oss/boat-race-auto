# Course-provenance comparison audit — corrected 2026-12-22

## Correction notice
This report supersedes the initial version committed earlier on 2026-12-22. The earlier comparison used the `actual_course_by_entry` column in `data/race_level_pre_race_features_quality_corrected_20261219_21.csv` as if it were verified result-side course assignment. A raw-source cross-check shows that this field does not reliably reconcile with the official daily JSON / the `course_number` written by `racer_history_collector.py`. Therefore the earlier counts of 436/446 course matches, 10 exception races, and 34 mismatching racer slots are withdrawn and must not be used.

## Source-level check
The official daily JSON stores each racer under entry-number keys in `result.racers`; `racer_history_collector.py` writes `result.racers[lane].course_number` into `racer_history.csv` as `course_number`.

For 2026-12-19 venue 2 R11:
- The six result records have course_number values 1, 2, 3, 4, 5, 6 in entry-number order.
- The pre-race preview records also have course_number values 1, 2, 3, 4, 5, 6.
- The matrix's `actual_course_by_entry` value is `3;4;1;5;2;`, which does not reconcile with either raw source representation.

This is enough to invalidate the prior comparison, but not enough to identify exactly where the matrix field was misconstructed. The field-generation path must be traced before using it again.

## Valid remaining observations
- In the 2026-12-19 V2 R11, V17 R12, V13 R11, and V2 R12 examples, `snapshot_course_number` is blank in the archived pre-deadline snapshot rows, while the race preview has course numbers 1–6. The previous feature builder used entry-number fallback in these cases.
- In the inspected 2026-12-20 and 2026-12-21 examples, snapshot course and preview course values agree when present; some individual rows are blank and therefore require provenance-aware fallback handling.
- Existing separate audits in `docs/pre_race_course_field_integrity_audit_20261219.md` and `docs/course_signal_snapshot_integrity_audit_20261219.md` document a prior 688-race sample where snapshot and preview course were identical, and course differed from entry lane for 5.77% of racer rows. Those are distinct, explicitly scoped audits and should not be conflated with the invalid 446-race comparison.

## Required next steps
1. Trace the exact construction of `actual_course_by_entry` in the one-off matrix-generation process; do not infer or patch it by guesswork.
2. Rebuild course comparisons directly from raw daily JSON using a stable racer-registration-number key and explicitly document whether the comparison is preview course, latest snapshot course, or result course.
3. Keep pre-race features separate from result-side fields. Result course may be used for retrospective evaluation only, never as a pre-race input.
4. Until the rebuild is complete, exclude the 446-row matrix's course-match count from analysis. Other independent fields in that matrix remain subject to their own quality checks.

## Decision
HOLD. No course-conditioned model adjustment is justified by the withdrawn comparison. No production code or live prediction policy changed.
