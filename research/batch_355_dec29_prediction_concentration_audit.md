# Batch 355 — Dec 29 frozen cohort prediction concentration audit

## Scope
Descriptive audit of the 216 frozen Batch 352 k=2 predictions. No outcomes were used to alter predictions.

## Top-1 lane concentration
- Lane 1: 144/216 (66.67%)
- Lane 2: 25/216 (11.57%)
- Lane 3: 23/216 (10.65%)
- Lane 4: 10/216 (4.63%)
- Lane 5: 7/216 (3.24%)
- Lane 6: 7/216 (3.24%)

## Race-number bands
- Races 1–4: lane 1 top-1 in 43/72 (59.72%); mean top-1 probability 36.82%; mean six-ticket probability 25.36%.
- Races 5–8: lane 1 top-1 in 42/72 (58.33%); mean top-1 probability 42.11%; mean six-ticket probability 29.15%.
- Races 9–12: lane 1 top-1 in 59/72 (81.94%); mean top-1 probability 40.67%; mean six-ticket probability 26.44%.

The late-race band has a notably stronger lane-1 top-rank concentration than the first two bands. This is a descriptive property of this 216-race cohort, not evidence that lane 1 actually wins more often or that the model is miscalibrated. Outcome-stratified evaluation is required.

## Venue coverage
The frozen file contains 18 venue IDs with 12 races each (216 total). Venue-level lane-1 top-rank rates range from 5/12 to 12/12. These small per-venue samples are descriptive only and should not be used to tune venue weights.

## Outcome gate
The current results file still ends at 2026-12-28 (180 rows); no Dec 29 settled rows are available. Therefore hit rate, payout, ROI, and net remain unevaluated.

## Decision
Keep the frozen k=2 tickets unchanged. When outcomes arrive, report performance by race-number band and venue alongside pooled and paired comparisons. Do not tune from these descriptive distributions alone. Research branch only; no production changes.
