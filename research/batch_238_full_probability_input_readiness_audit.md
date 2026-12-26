# Batch 238: Full-probability prediction input-readiness audit

## Objective
Check whether the 192 full 120-way probability distributions captured for 2026-12-27 were generated with the dynamic race-state inputs needed for a meaningful probability-retention experiment.

## Frozen inputs
- Research branch: `research/multi-team-pilot`
- `data/predictions_probability_shadow.csv` blob SHA: `ae751b9be976554e013d5e0fa5f53336709cd048`
- `data/predictions.csv` blob SHA: `d544651b05c59a3c238355cb80d112ed2d0e7960`
- Date cohort: 2026-12-27 only
- No code, workflow, production setting, or prediction output was changed.

## Results
- Probability-shadow rows: 192
- Matching full-ranking prediction rows: 192
- Valid 120-combination probability distributions: 192/192
- Mean absolute probability-sum error: 2.307e-12
- Rows with no known course assignment: 192/192
- Rows with zero exhibition observations: 192/192
- Rows explicitly missing exhibition_time: 192/192
- Mean top-1 combination probability: 5.73%
- Mean probability mass in the model's top 3: 15.51%
- Mean probability mass covered by the six saved tickets: 25.94%

## Interpretation
The serialization and normalization of the 120-way probability distribution passed for all 192 rows. However, this cohort has no known course assignments and no exhibition-time observations in any row. The six saved tickets cover an average 25.94% of the model's own probability mass (rounded from the measured mean); this is a model-internal coverage statistic, not a hit-rate estimate and not evidence of profitable selection.

This exposes an important evaluation limitation: the first full-probability cohort is a card-time / early-input cohort, not a near-deadline cohort enriched with official exhibition and course information. It can validate probability payload integrity and early-input behavior, but it cannot establish whether a probability-gated backup policy works with complete race-state inputs.

## Decision
- 120-way probability payload integrity: PASS.
- Input readiness for near-deadline policy evaluation: NOT READY (0/192 known-course; 0/192 exhibition observations).
- Probability-retention performance comparison: WAIT for settled outcomes, and report early-input and complete-input cohorts separately.
- Production adoption: HOLD.
- Keep the official capture schedule and production model unchanged.

## Next experiment
Continue the existing research-only capture. When the cohort settles, evaluate it as an explicitly early-input cohort. In parallel, build a separately timestamp-aligned near-deadline cohort only from snapshots captured at or before the prediction timestamp. Never backfill later exhibition/course values into an earlier prediction.
