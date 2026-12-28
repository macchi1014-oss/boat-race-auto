# Batch 351 — Dec 29 fresh cohort readiness (research only)

## Decision
**HOLD.** No new settled exact-input rows exist for the Dec 29 cohort in the currently fetched results file. Do not score the frozen k=2 blend yet, and do not change production.

## Snapshot
- Shadow rows dated 2026-12-29: **216** (24 venues × 12 races).
- Settled result rows dated 2026-12-29: **0**.
- Course-known mask: **0/6 for all 216 rows**.
- Unique race keys: **216/216**.
- Feature payload: each row contains six lane vectors, each with 26 values: **216/216 valid**.
- Probability payload: each row contains 120 trifecta probabilities summing to 1 within 1e-6: **216/216 valid**.
- Frozen inference main-ticket reconstruction from stored top1 axis and probability payload: **216/216 exact matches**.
- Validation errors: **0**.

## Interpretation
This is a clean, fully captured *pending* cohort, not an outcome test. Because every race is 0/6 course-known, it can later support a fresh 0/6 forward evaluation, but it cannot validate partial-course behavior or the blended backup strategy until results are settled.

The k=2 blend remains a research candidate based on the prior Dec 27–28 retrospective cohort (372 races); its prior advantage is not independently confirmed by this new cohort. Keep the definition frozen and evaluate only after matching official settled results are present. Do not retune k or ticket order against the prior cohort.

## Source snapshots
- `data/predictions_probability_shadow.csv` (research/multi-team-pilot): blob SHA `554b786a17100e96749e45b7445da6a5c09ab15c`
- `data/race_results.csv` (default branch): blob SHA `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- `data/predictions.csv` (default branch): blob SHA `36fb11d1b1cb89892c811659031721ea92c11967`
- Frozen model file `data/trifecta_probability_model.json` (research/multi-team-pilot): blob SHA `fa259cf81ad0838af9fc85d344785b25f79ce94d`

## Scope / safeguards
Read-only audit and research-branch report only. No live code, weights, ticket selection, staking, workflow, or schedule changes.
