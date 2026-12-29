# Batch367: Partial-course fallback code semantics and paired shadow-vs-selected-prediction correction

## Sources
- Research-branch `main.py` SHA: `2a9b70ee991fedf94e7fbdc16e8f758658e4bd56`
- Research-branch `trifecta_live_model.py` SHA: `71c96805cd42c48c6921884f511463d1f9570697`
- Main-branch `data/predictions.csv` SHA: `7616771c31739f9c1a336419d00903660246704c`
- Research-branch `data/predictions_probability_shadow.csv` SHA: `74a5efb99740f7b2880b1aaa37bf00c9da582de0`
- Main-branch `data/race_results.csv` SHA: `66fa69091d3ecce531cd4d2bda62a01b0cea2865`

## Code-path finding
In `main.py`, when a probability shadow prediction exists and `0 < course_known_count < 6`:
1. The code copies the shadow object.
2. It appends `_partial_course_fallback_base` to the shadow `model_version` as a marker.
3. It replaces the shadow's `main_candidates` and `backup_candidates` with the established rank-model candidates (`baseline_main_text` / `baseline_backup_text`).
4. It sets the top-level probability fields blank.
5. It sets `selection_model = rank_points_v1_partial_course`.

The original PL inference tickets remain separately stored in `pl_inference_*` only on rows where those fields are populated. In `trifecta_live_model.py`, those inference fields are generated from the PL model; they are not the fallback model's probabilities.

**Therefore, the suffix `partial_course_fallback_base` does not identify a new probability fallback model. It marks a row whose selected tickets have been replaced by the existing rank baseline.** The shadow file's `model_version` is not, by itself, a reliable label for the live selected model across historical rows. Batch366's interpretation of the 239 standard-version rows vs 62 fallback-version rows as two model variants was too strong.

## Current selected-prediction performance on partial-course rows
Filter main-branch `predictions.csv` to `course_known_count` 1–5:
- 221 rows recorded; 211 joined to settled results (10 unmatched).
- Every one of the 221 rows has `selection_model=rank_points_v1_partial_course`.
- On 211 settled rows, six tickets per race at ¥100 each:
  - 43 hits
  - return ¥66,940
  - stake ¥126,600
  - ROI 52.88%
  - net −¥59,660

This describes the selected rank baseline on the available partial-course live-prediction rows. It remains substantially below break-even.

## Paired shadow challenger comparison (same-race subset)
Join `predictions.csv` to the probability shadow file and results by exact date + venue + race. For 131 races with all three records:
- 56 rows have shadow marker `partial_course_fallback_base`; their six top-level shadow tickets equal the rank-selected tickets. Both score 4/56 hits and ¥5,200 return (ROI 15.48%).
- 75 rows have top-level shadow model version `pairwise_plackett_luce_2025_v1`; compare its six PL tickets against the rank-selected tickets from `predictions.csv` on the exact same races:
  - Rank-selected tickets: 19/75 hits, return ¥17,760, stake ¥45,000, ROI 39.47%, net −¥27,240.
  - PL shadow tickets: 35/75 hits, return ¥49,360, stake ¥45,000, ROI 109.69%, net +¥4,360.
  - The PL shadow hit 18 races missed by rank; rank hit 2 races missed by PL; both hit 21; both missed 90.
- These 75 PL-shadow rows occurred on Dec22 (13), Dec27 (31), and Dec28 (31), with course-known counts 1:18, 2:14, 3:12, 4:18, 5:13.

## Interpretation and limits
- This 75-race paired slice is a meaningful challenger signal: PL shadow tickets outperformed the selected rank baseline on the exact same partial-course races.
- It is still a small, selected, time-clustered sample, not a randomized test or a broad independent holdout. ROI is especially volatile at n=75.
- It conflicts with the earlier broad historical conclusion that partial-course PL was weaker. The likely issue is cohort/time/input mix, so the blanket fallback rule deserves a targeted re-test rather than immediate removal.
- The 75-race result does **not** prove the current live system selected PL tickets; `predictions.csv` confirms the recorded selected model was rank baseline for all 221 partial-course rows.
- Do not interpret this as a newly trained fallback probability model. No fallback-specific probability vector was found in the inspected code path.

## Decision
**HOLD production policy; reopen the partial-course fallback rule as a high-priority research challenger.** Next validation should freeze both rank and PL six-ticket sets prospectively on every partial-course race, stratify by known-course count (1–5), compare on the same settled races, and use chronological folds. Do not change production until the signal repeats over a larger sample and improves both hit rate and ROI robustly.
