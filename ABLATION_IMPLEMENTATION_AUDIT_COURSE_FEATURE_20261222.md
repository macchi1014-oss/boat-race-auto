# Ablation Implementation Audit: Course Number Is Not a Predictor Feature — 2026-12-22

## Confirmed code path

Inspected `main.py` on `main`:

- `race_with_official_beforeinfo()` copies official `course_number` and `exhibition_time` into `preview.racers`.
- `predict_race()` builds its scoring metrics from exactly five fields:
  1. `national_win_rate`
  2. `local_win_rate`
  3. `motor_top_2_percent`
  4. `average_start_timing`
  5. `exhibition_time`

`course_number` is not in the metrics list and is not otherwise referenced in the scoring path. Therefore official course number cannot directly affect the current `predict_race()` ranking.

## Consequence for the ablation

The stored `both` ticket set being identical to `exhibition_only` in all 343 rows is expected from the current implementation, not evidence that the data found course number uninformative.

Also, the stored `baseline` is the saved live prediction, while the three other variants are freshly recomputed by `predict_race()` from `race.racers` and `race.preview`. These are not a fully controlled four-way ablation: differences from the saved baseline may include differences between the original live prediction input and the reconstructed race input, not just the official field being toggled.

Thus:
- The 74.70% vs 43.10% ROI comparison does not isolate the causal effect of exhibition time.
- The course-only result does not test the predictive value of course number; the current scorer ignores that field.
- The both-vs-exhibition equality is an implementation invariant under the current scorer.

## Required correction to research design

Before interpreting these results as a feature ablation, rerun a paired four-condition experiment from the exact same reconstructed base race and exact same saved prediction version:
1. no official fields (recomputed control);
2. official exhibition time only;
3. official course number only;
4. both official fields.

Then compare the recomputed control against each treatment. If course number is intended to be a predictor, it must first be explicitly added to a research-only scoring variant with a pre-registered encoding and weight; do not silently alter live `predict_race()`.

No production logic changed. Prior outcome summaries remain descriptive of the existing CSV, but their causal interpretation is withdrawn.
