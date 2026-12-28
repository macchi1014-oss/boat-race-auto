# Batch347 — Feature-25 ablation correction: zero the raw contrast, preserve fitted centering

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: Correct the Batch346 diagnostic after reviewing the original training-pair construction. Research only; no production changes.

## Frozen sources
- `data/predictions_probability_shadow.csv` SHA: `554b786a17100e96749e45b7445da6a5c09ab15c`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `data/race_results.csv` (main) SHA: `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- Join key: date + stadium_number + race_number.
- 588 exact feature-vector rows; all 588 current-model six-ticket predictions reproduced exactly.

## Why Batch346's coefficient-zeroing test was confounded
The training source `trifecta_probability_shadow.py` constructs exactly one training example for each unordered lane pair, always with lane a < lane b:
`feature_diff(vector[a], vector[b])`, target `finish[a] < finish[b]`.
It then fits StandardScaler + LogisticRegression.

Therefore, the fitted intercept and scaler-centering terms are part of the learned pair-order prior. Removing coefficient 25 outright also removes its constant standardized contribution when raw feature difference is zero. That unintentionally changes complete-mask rows and is not the clean counterfactual for testing the missingness contrast.

Batch346's finding that 3/579 complete-mask ticket orders changed under coefficient-zeroing is numerically correct for that particular intervention, but it does not establish that complete-mask inputs are intrinsically affected by missingness differences. The intervention changed the constant contribution as well.

## Corrected counterfactual
Keep the frozen model, intercept, scaler means, scales, and all coefficients unchanged. For each pairwise input only, set raw difference index 25 to zero before standardization:
`d[25] = 0`.
This removes the boat-to-boat missingness contrast while preserving the fitted standardized value at zero difference, including its learned constant contribution.

This is still a fixed-parameter diagnostic, not a retrained candidate.

## Results on 9 settled partial-course instrumented races
Same six-ticket set size and ¥600 stake per race:

| Metric | Current raw PL | Corrected zero-contrast |
|---|---:|---:|
| Races | 9 | 9 |
| Hits | 1 | 2 |
| Hit rate | 11.11% | 22.22% |
| Return | ¥910 | ¥2,280 |
| ROI | 16.85% | 42.22% |
| Net P/L | -¥4,490 | -¥3,120 |

Paired hit discordance: corrected-only 1, current-only 0, both 1, neither 7.
The additional corrected-only hit is 2026-12-28, venue 2, race 6 (winning trifecta 2-6-3, payout ¥1,370).

By course-known count:
- 1 known: n=3; both 0 hits.
- 2 known: n=2; current 0, corrected 1 hit.
- 3 known: n=2; both 0 hits.
- 5 known: n=2; both 1 hit.

## Complete-mask controls
- 0/6: n=231; 0 ticket-order changes.
- 6/6: n=348; 0 ticket-order changes.
- Total: 0/579 changes.

The corrected operation preserves exact current predictions for complete masks, as intended.

## Broader joined cohort (descriptive only)
The result file joins 372 of the 588 instrumented rows (the remaining rows have no settled result in the available result file):
- Current raw PL: 113/372 hits (30.38%), ¥152,010 return, ROI 68.10%.
- Corrected zero-contrast: 114/372 hits (30.65%), ¥153,380 return, ROI 68.72%.
- Difference is exactly one additional hit and ¥1,370 return, from the partial-course venue 2 race 6 above.
- Both remain below break-even. The 372-row pool is dominated by complete-mask rows and should not be used to infer partial-course performance.

## Why the full antisymmetric-centering variant is rejected
A separate exploratory variant removed the entire combined constant `intercept - sum(coef * scaler_mean / scaler_scale)` (about 0.13637) from every ordered pair. This changed 341/588 ticket sets and reduced the joined 372-row hit count from 113 to 107 (return ¥147,200; ROI 65.95%). It is not a valid missingness-only ablation: it also removes the fitted pair-order prior learned from lane-ordered training pairs. Do not use it as a candidate.

## Decision
**HOLD.** Corrected zero-contrast is a cleaner diagnostic and passes complete-mask invariance, but the partial cohort remains only 9 races and both ROI values are negative. No retraining, promotion, production fallback, scoring, staking, or live model changes.

## Next step
Accumulate more exact-vector partial-course rows and settled outcomes. Keep the zero-contrast result as a research-only shadow. Once sample size is adequate, compare it with a model retrained without feature 25 and a race-level missingness representation using chronological forward holdout, paired hit/ROI, and probability proper scores.
