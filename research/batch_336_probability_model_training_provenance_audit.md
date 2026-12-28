# Batch 336 — probability model training provenance and holdout integrity audit

## Scope
Read-only source and artifact audit of the pairwise Plackett–Luce probability model. No model fitting, inference changes, or production edits.

## Sources on main
- `trifecta_probability_shadow.py` SHA: `23c35766a3c3b2567c0fefab2412a4203a43385d`
- `trifecta_live_model.py` SHA: `2eb53b7772cc60a18daeb8db5faad860b750f227`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `data/trifecta_probability_shadow/trifecta_probability_shadow.json` SHA: `fa7a65c82eaf7873f9ad85bf1526edbdcb67f3fa`

## What the source actually does
1. Downloads programs, previews, and results for each date from the historical API.
2. Calls `build_race(program, preview)` to construct features from program and preview fields only. Outcome and payout fields are read afterward to form finishing-order labels and payouts.
3. For 2025 dates, creates one binary pairwise comparison for each of the 15 unordered lane pairs per eligible six-boat race. Tied/invalid finishes are excluded.
4. Fits `StandardScaler + LogisticRegression(C=0.25)` on the 2025 pair rows.
5. Uses 2026 dates as the test set; exports the 2025-only fitted scaler and coefficients to the model JSON.
6. Live inference uses the same 26-element feature schema and frozen pairwise coefficients, then converts lane utilities to Plackett–Luce probabilities.

This supports the intended chronological boundary: the exported model parameters are trained on 2025 labels, not 2026 results. The feature construction function itself does not receive result objects.

## Artifact-reported historical holdout
The stored evaluation JSON reports:
- Train period: 2025-01-01 to 2025-12-31.
- Test period: 2026-01-01 to 2026-12-04.
- 54,815 training races; 822,225 pairwise rows.
- 51,324 paired test races across 336 test dates.
- Six-ticket model: 16,183 hits / 31.531% hit rate / ROI 76.241%.
- Reproduced rank baseline: 8,974 hits / 17.485% hit rate / ROI 73.294%.
- Paired advantage: +14.046 percentage points hit rate and +2.947 percentage points ROI.
- Date-cluster 95% interval: hit-rate delta +13.598 to +14.472 pp; ROI delta −0.210 to +6.076 pp.

Interpretation: strong historical hit-rate advantage; ROI advantage is uncertain and does not establish profitability. Both strategies are materially below break-even in this holdout.

## Version/provenance discrepancy requiring resolution
The current source file declares `TEST_END = 2026-12-06`, while the stored evaluation JSON says its test period ends `2026-12-04`. The model JSON contains the training period and counts but no source commit or training-run identifier. Therefore, although the 2025 training boundary is clear, the exact source revision that produced the stored evaluation summary cannot be proven from these artifacts alone.

Before treating the historical test as fully reproducible, pin the training run to a source commit and record the actual downloaded-day manifest, data hashes, run timestamp, and test end date. Do not silently rewrite the old summary to match the current source.

## Decision
**TRAINING BOUNDARY: SUPPORTED. HISTORICAL EVALUATION REPRODUCIBILITY: PARTIAL. HOLD MODEL CHANGES.**

The 2025-only parameter fit and feature/label ordering look chronologically sound from source inspection. The unresolved test-end/source-version mismatch means the old aggregate should remain supporting historical evidence, not a fully reproducible benchmark. Continue the lane-conditional calibration experiment only with explicit chronological train/test dates, frozen parameters, and a forward cohort. No production files, model parameters, ticket selection, staking, or schedules changed.
