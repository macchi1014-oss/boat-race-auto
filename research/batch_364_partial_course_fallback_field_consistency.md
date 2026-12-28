# Batch364: Partial-course fallback field-consistency audit

## Scope
- Source: `data/predictions_probability_shadow.csv` on `research/multi-team-pilot`
- SHA: `74a5efb99740f7b2880b1aaa37bf00c9da582de0`
- Total rows: 3,372 (latest date Dec29, 216 rows)
- Audit compares the stored top-level prediction fields against the separately stored `pl_inference_*` fields where inference fields are present.

## Findings
- Rows with `pl_inference_top1_lane` populated: 588.
- Exact agreement in model version, top1 lane, and top1 probability: 579/588.
- Divergent rows: 9/588 (1.53%).
- All 9 divergences are dated Dec27–28 and use `pairwise_plackett_luce_2025_v1_partial_course_fallback_base` at the top level, while `pl_inference_model_version` remains `pairwise_plackett_luce_2025_v1`.
- All 9 have blank top-level `top1_probability`, while the inference probability is populated.
- The top-level `top1_lane` differs from `pl_inference_top1_lane` in all 9 rows.
- Course-known masks for these rows are partial (1, 2, 3, or 5 known lanes); none are 0/6 or 6/6.
- In the 9 rows, the fallback top-level lane and original PL inference lane are therefore two distinct prediction outputs, not a harmless formatting difference.

## Interpretation
- This is a field-semantics / provenance issue for the partial-course fallback cohort.
- Analyses that combine top-level `top1_lane` with `pl_inference_top1_probability` would mix the fallback lane with the original PL probability and create invalid calibration observations.
- The 0/6 lane-1 calibration analyses in Batches361–363 are unaffected by these 9 rows because their mask is partial and their top-level probability is blank.
- Keep the two outputs separately named and evaluate only like-for-like fields. Do not impute the missing top-level probability from the base inference probability.

## Decision
**HOLD.** No production edits. Add an explicit provenance-aware filter to future research evaluations: require the intended model version and a non-empty probability from the same prediction output. Investigate why the fallback probability is absent before attempting to calibrate or compare partial-course predictions.
