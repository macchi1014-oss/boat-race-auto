# Batch346 — Feature-25 zeroing counterfactual and complete-mask control audit

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: exact-vector replay on instrumented rows, feature-25 zeroing counterfactual, and 0/6 + 6/6 invariance controls. Research only; no production changes.

## Frozen source snapshot
- `data/predictions_probability_shadow.csv` SHA: `a143ecd060dc2b926b9aadde976b0c48d2fba54e`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `data/race_results.csv` on main SHA: `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- Join key: date + stadium_number + race_number.
- The exact 26-feature vectors and raw PL candidate fields are present for 588 rows (Dec27–29).

## Replay parity gate
Recomputed raw PL predictions from the stored feature vectors and frozen parameters. Exact six-ticket order and stored top1/six-ticket probabilities matched on all 588 instrumented rows (588/588).

Only rows passing exact base-inference ticket parity were included in the counterfactual.

## Feature-25-zeroed counterfactual: 9 settled partial-course races
The 9 instrumented rows with 1–5 known courses were all settled in `data/race_results.csv`.

Fixed six tickets and ¥600 stake per race:

| Metric | Current raw PL | Feature 25 zeroed |
|---|---:|---:|
| Races | 9 | 9 |
| Hits | 1 | 2 |
| Hit rate | 11.11% | 22.22% |
| Return | ¥910 | ¥2,280 |
| ROI | 16.85% | 42.22% |
| Net P/L | -¥4,490 | -¥3,120 |

Paired hit discordance:
- Ablation-only: 1
- Current-only: 0
- Both: 1
- Neither: 7

The one ablation-only hit was 2026-12-28, venue 2, race 6 (winning combination 2-6-3; payout ¥1,370). The other hit was shared by both strategies at 2026-12-28, venue 2, race 3 (1-4-6; ¥910).

By known-course count:
- 1 known: n=3; current 0 hits, ablation 0.
- 2 known: n=2; current 0 hits, ablation 1.
- 3 known: n=2; current 0 hits, ablation 0.
- 5 known: n=2; current 1 hit, ablation 1.

This is a tiny exploratory sample, not evidence of a stable improvement. Both strategies are substantially below break-even.

## Complete-mask controls: 579 rows
The 0/6 and 6/6 rows were retained as controls:
- 0/6: n=231; candidate ordering changed in 2 rows.
- 6/6: n=348; candidate ordering changed in 1 row.
- Total: 3/579 rows changed candidate ordering.

Correction to the earlier assumption: feature 25 is constant across boats in 0/6 and 6/6, so its pairwise raw difference is zero, but the standardized feature is `(0 - scaler_mean) / scaler_scale`, not zero. Frozen parameters:
- scaler mean: -0.0001641886345
- scaler scale: 0.0603533619917
- coefficient: -0.297046264667

Thus even a zero raw pairwise difference contributes a small common offset to each ordered pair. Because the inference aggregates one orientation and negates it for the reverse pair, this creates a tiny lane-index/order-dependent perturbation. It is far smaller than the ±1 missingness contrasts in partial-course inputs, but it can reorder near-ties. This explains the 3 control changes.

Do not claim strict invariance of 0/6 or 6/6 under feature-25 removal. A corrected future implementation should explicitly preserve antisymmetry / avoid injecting a nonzero standardized constant for a zero raw difference, and must be retrained/evaluated rather than patched ad hoc.

## Interpretation
1. Exact feature vectors now permit a valid, reproducible feature-25 counterfactual on instrumented rows.
2. In this 9-race partial cohort, zeroing feature 25 produced one additional hit and higher ROI, but the sample is far too small and both ROIs are deeply negative.
3. The feature affects complete-mask controls slightly through scaler centering; 3 of 579 complete-mask candidate orders changed. The earlier statement that 0/6 and 6/6 are guaranteed unchanged was incorrect.
4. This is an inference-time ablation of one frozen coefficient, not a retrained model. It is a diagnostic, not a deployable model variant.

## Decision
**HOLD.** No model promotion, no production fallback changes, no scoring/weight/staking changes.

## Next experiment
- Preserve exact raw vectors and all 120 probabilities.
- Compare three research-only variants: current model; zero feature-25 coefficient with an explicit pairwise-centering correction; retrained model with missingness represented at race level.
- Evaluate only on chronological forward cohorts, stratified by 0/6, 1–5/6, and 6/6.
- Require a meaningful sample, paired hit/ROI comparison, proper-score checks, daily robustness, and no degradation in complete-mask controls before any adoption discussion.
