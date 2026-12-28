# Batch345 — Exact feature-input capture and inference parity gate

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: verify the existing exact-input audit instrumentation and test whether feature-25 ablation changes partial-course tickets. No production changes.

## Frozen source snapshot
- `trifecta_live_model.py` SHA: `71c96805cd42c48c6921884f511463d1f9570697`
- `main.py` SHA: `2a9b70ee991fedf94e7fbdc16e8f758658e4bd56`
- `data/predictions_probability_shadow.csv` SHA: `a143ecd060dc2b926b9aadde976b0c48d2fba54e`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `data/results_probability_shadow.csv` SHA: `5c677ce81cf57eb79a72c32a5f22696547c51d4b`

## Finding: exact-input instrumentation already exists in the research branch
The current research-branch inference path:
1. Builds the six 26-element vectors once in `build_live_vectors`.
2. Passes those vectors into `predict_probability_from_vectors`.
3. Stores the exact vectors as canonical JSON, their SHA-256 fingerprint, the model-parameter fingerprint, and all 120 permutation probabilities in the returned shadow result.
4. In `main.py`, writes the unmodified raw PL inference fields before the separate partial-course fallback selection is applied to the primary prediction.

The CSV has 588 instrumented rows:
- Dec27: 192
- Dec28: 180
- Dec29: 216

Course-known distribution among those rows:
- 0/6: 231
- 1/6: 3
- 2/6: 2
- 3/6: 2
- 5/6: 2
- 6/6: 348

The earlier historical rows (2,784) have blank vector payloads; the exact-input capture is present only in the newer cohort.

## Inference parity test
Reimplemented the frozen pairwise-logistic + Plackett–Luce inference from the stored 26-feature vectors and frozen model parameters, then compared the recomputed raw tickets and probabilities to the stored `pl_inference_*` values.

- Instrumented rows tested: 588
- Exact six-ticket order and top1/six-ticket probability parity: **588/588 (100%)**

This passes the necessary parity gate for future counterfactual analysis on rows with stored vectors. It does not retroactively repair the missing vectors in older records.

## Feature-25 zeroing: structural effect only, not yet an outcome result
Among the instrumented partial-course rows (1–5/6):
- n=9
- Zeroing feature index 25 changed the six-ticket candidate set in 7/9 rows.
- It left the candidate set unchanged in 2/9 rows.

These nine partial-course rows have no settled outcomes in the currently joined probability-shadow result file. Therefore no hit-rate, ROI, or model-improvement conclusion can be drawn yet.

For 0/6 and 6/6 rows, feature 25 is identical across all six boats, so pairwise feature-25 differences are zero; removing it should not change pairwise logits or tickets in those complete-mask cohorts. The 588-row replay parity check confirms the base implementation before any ablation.

## Decision
- **PASS:** exact-input inference replay parity for the 588 instrumented rows.
- **HOLD:** feature-25 ablation adoption; only 9 partial rows are available and none has settled outcomes yet.
- **NO CHANGE:** production prediction logic, ticket selection, stake, or workflows.

## Next evaluation gate
Wait for the instrumented partial-course cohort to settle. Compare raw PL versus feature-25-zeroed replay and rank-points baseline on the exact same races, with fixed six-ticket/¥600 assumptions. Report hit rate, ROI, paired hit discordance, payout distribution, and daily results. Keep 0/6 and 6/6 as invariance controls. Require adequate sample size and chronological forward evidence before considering any model change.
