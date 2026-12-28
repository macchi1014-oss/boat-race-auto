# Batch 353 — Dec 29 course-missingness pairwise contrast audit

## Finding
For the 216 frozen Dec 29 races, feature index 25 (course-missingness flag) is exactly 1 for all six lane vectors in every race.

- Rows checked: 216
- Rows where all six lane flags equal 1: 216/216
- Rows with lane-to-lane flag variation: 0
- Pairwise feature-25 difference min/max: 0 / 0

## Interpretation
The feature enters the pairwise model through lane-to-lane feature differences. Since the missingness flag is identical across all six boats in every 0/6 race, its pairwise contrast is zero and it cannot affect pairwise ranking for this cohort. The extreme OOD contrast diagnosed for partially known-course races does not apply to these fully missing 0/6 inputs.

This does not validate overall probability calibration or the k=2 blend. The 216 Dec 29 outcomes are not yet present in the repository results file; hit rate and ROI remain pending.

## Decision
Keep the frozen k=2 predictions unchanged. Evaluate only after results are settled. Research branch only; no production changes.

## Source
- `data/predictions_probability_shadow.csv`, research/multi-team-pilot, blob SHA `554b786a17100e96749e45b7445da6a5c09ab15c`
