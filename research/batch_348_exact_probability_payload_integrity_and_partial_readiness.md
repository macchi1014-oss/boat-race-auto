# Batch348 — Exact-input probability payload integrity and partial-cohort readiness

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: audit all instrumented shadow rows for complete permutation probability payloads and describe whether the partial-course ablation can progress beyond the current sample. No production changes.

## Frozen source snapshot
- `data/predictions_probability_shadow.csv` SHA: `554b786a17100e96749e45b7445da6a5c09ab15c`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `data/race_results.csv` (main) SHA: `d9e845e228fec934ce3f3c2339e0a628b3900bb9`

## Exact-input payload integrity
Instrumented rows with `feature_vectors_json`: 588 (Dec27–29).
- Stored permutation probability payload present: 588/588.
- Each payload contains all 120 trifecta permutations: 588/588.
- Sum of 120 probabilities within 1e-8 of 1.0: 588/588.
- Malformed/incomplete 120-permutation payloads: 0.

This confirms probability payload completeness and normalization. It does not by itself prove feature-vector or model-parameter hash correctness; Batch345 separately established inference parity for all 588 rows.

## Partial-course cohort remains very small
Among 588 instrumented rows:
- 0/6 known courses: 231
- 1–5/6 known courses: 9
- 6/6 known courses: 348

All 9 partial rows have at least one nonzero pairwise feature-25 contrast. The observed missingness masks are:
- `100010`: 1
- `111101`: 1
- `111110`: 1
- `011100`: 1
- `000010`: 1
- `000111`: 1
- `010000`: 2
- `000011`: 1

By course-known count:
- 1 known: 3/3 contain a nonzero feature-25 contrast.
- 2 known: 2/2.
- 3 known: 2/2.
- 5 known: 2/2.

Thus the 9-race partial set is spread over eight distinct masks, but each mask has only one or two observations. No mask-level performance claim is supportable.

## Outcome availability
The joined official result snapshot still ends on 2026-12-28. The 216 Dec29 instrumented rows have no settled outcomes in the result file. The 9 partial instrumented rows (Dec27–28) are already the entire available partial-course outcome cohort. No additional partial outcomes can be added from this snapshot.

## Research decision
**HOLD / continue shadow-only.**
- Probability payload completeness gate: PASS.
- Current-model exact inference parity: previously PASS, 588/588.
- Corrected feature-25 zero-contrast result: exploratory only, 9 settled partial races; 1 hit to 2 hits; ROI 16.85% to 42.22%; both below break-even.
- Complete-mask controls under corrected zero-contrast: 0 ticket-order changes in 579 rows.
- No promotion, retraining, production fallback, scoring, ticket-selection, stake, or live-code changes.

## Next meaningful gate
Wait for additional days of instrumented partial-course rows to settle. Reassess only after the partial cohort grows materially; require chronological forward evaluation and retain 0/6 and 6/6 as unchanged controls. If partial-course coverage remains sparse, prefer the simpler operational fallback over a complex model branch with no adequately powered evidence.
