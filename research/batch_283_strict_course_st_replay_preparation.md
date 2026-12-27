# Batch 283 — Strict actual-course ST replay preparation

Date: 2026-12-27
Branch: `research/multi-team-pilot`
Status: research-only implementation prepared; replay not yet executed; no production changes.

## Why this batch

Batch279 found a material validity problem in `second_gen_course_st_reliability.py`:

```python
course = engine.lane_key(row.get("snapshot_course_number")) or lane
```

When the prediction-time course snapshot is missing, the experiment silently substitutes the boat's lane. That is not evidence of actual entry course; a changed entry can make lane and course differ. The earlier apparent course-ST gain therefore cannot yet be treated as valid.

## Prior result to treat as provisional

The current main-branch summary file reports 2,344 paired races:
- Baseline: 441/2,344 hits (18.81%), ROI 73.10%.
- Raw course-ST with lane fallback: 464/2,344 hits (19.80%), ROI 77.49%.
- Apparent delta: +23 hits (+0.98 percentage points), +4.39 ROI points.

These are **provisional only** because the input-course fallback can activate course-specific history without a known pre-race course. This batch does not endorse the uplift.

Batch279's separate coverage audit on its 2,313-race snapshot found only 1,029 races with all six pre-race courses known and an average of 2.70 valid courses per race. That earlier coverage snapshot should not be assumed identical to the current 2,344-race file.

## Strict replay implementation

Added `research/course_st_strict_replay.py`:
- Reads the same historical racer and result sources as the original experiment.
- Uses only a valid `snapshot_course_number` (1–6).
- Leaves unknown course blank; never substitutes the entry lane.
- Keeps the existing chronological rule: all races on a date are predicted before that date's results update history.
- Writes outputs only to `research/course_st_strict_replay.csv` and `research/course_st_strict_replay.json`.
- Does not write to production data files or alter live model code.

Verified the committed file contains the strict missing-course branch and no lane-fallback expression.

Commit: `f003a22d2903154bb43640bcad98fad71021313d`
File SHA: `9ae54339979cdaed21726d38cc370a9c2f0ab754`

## Required next checks

1. Execute the strict replay in the research environment.
2. Confirm baseline and candidate are evaluated on identical race keys and report the actual-course coverage strata separately:
   - all six courses known;
   - at least three known;
   - fewer than three known.
3. Recompute paired hit transitions and date-cluster bootstrap intervals.
4. Compare the strict replay with the old lane-fallback result only as a diagnostic; do not mix cohorts or treat the old result as validation.
5. Keep the feature on HOLD unless the strict version retains a reproducible hit-rate gain and improves ROI robustness on later untouched dates.

## Decision

**HOLD — no course-ST feature adoption.** The next task is to execute this strict replay and quantify how much of the earlier uplift survives when unknown actual course is truly treated as missing.