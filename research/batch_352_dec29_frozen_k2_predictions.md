# Batch 352 — Dec 29 frozen k=2 prospective predictions

## Status
**Predictions frozen; outcome evaluation pending.** This is a research-only prediction snapshot, not a result or a claim of model improvement.

## Frozen cohort
- 216 races, Dec 29, 2026.
- 216/216 matched by date + venue + race between the probability shadow file and the stored baseline prediction file.
- All 216 have course-known count 0.
- Top1 lane 1 occurs in 144/216 (66.7%).
- Mean PL top1 probability: 39.86%.
- Mean six-ticket probability: 26.98%.
- The exact k=2 rule was held fixed: keep the three PL main tickets; append the first two stored baseline backup tickets not duplicated in main; fill the last backup slot with the highest-probability PL ticket outside the top1-lane axis.
- Six unique tickets generated for 216/216 rows.
- Baseline first-two backup entries collided with the PL main set in 39 rows; the stored-order duplicate filter was applied before filling.
- Errors: 0.

## Evaluation guard
The settled results file currently has no Dec 29 result rows. Therefore no hit rate, payout, ROI, or net result is reported. Do not revise this frozen ticket set after seeing results. When settled outcomes are available, score these six tickets at fixed ¥600/race and compare with PL 3+3 and stored baseline 3+3 on the same matched races.

## Artifact
Frozen ticket-level predictions: `research/batch_352_dec29_frozen_k2_predictions.csv`

## Scope
Research branch only. No production code, model weights, live selection, staking, workflow, or schedule changes.
