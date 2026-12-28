# Batch 333 — pairwise model intercept ablation diagnostic

## Scope
Read-only, paired historical ablation of the frozen pairwise Plackett–Luce inference. The current model is reproduced from each stored `model_input_json`; the only change in the counterfactual is setting the pairwise intercept to zero. This is a diagnostic, not a proposed model change.

## Sources
- `data/predictions_probability_shadow.csv` SHA: `0e3b87caae168f1705db5c3f018d43f104829c85`
- `data/results_probability_shadow.csv` SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `trifecta_live_model.py` SHA: `2eb53b7772cc60a18daeb8db5faad860b750f227`
- Frozen intercept: 0.850596710844342

## Inference parity check
Reimplemented the live feature-vector and pairwise-utility calculations against stored `model_input_json`.
- Valid probability rows with stored inputs: 808 (355 course-known 0/6, 453 course-known 6/6).
- Recomputed top1 lane matched stored top1 lane: 808 / 808.
- Maximum absolute difference in recomputed top1 probability: < 5.0e-9.
- Course-known count reconstructed from input JSON matched stored count.

This parity check validates the counterfactual starting point for these 808 rows.

## Settled paired subset
The results file currently joins to 577 of those valid-input rows:
- course-known 0/6: 127 settled rows (the remaining 228 in this subset do not yet have a joined settled result)
- course-known 6/6: 450 settled rows

The settled sample covers Dec25–28 only. It is a limited recent sample, not a full historical refit or broad out-of-time validation.

## Results: current intercept vs intercept forced to zero

### course-known 0/6
| Metric | Current frozen intercept | Intercept = 0 |
|---|---:|---:|
| n | 127 | 127 |
| Top1 hits | 60 (47.24%) | 21 (16.54%) |
| Mean top1 probability | 37.60% | 35.30% |
| Observed top1 win rate | 47.24% | 47.24% |
| Brier | 0.23706 | 0.27031 |
| Logloss | 0.66653 | 0.73873 |
| Top1 lane changed | — | 87 / 127 |

### course-known 6/6
| Metric | Current frozen intercept | Intercept = 0 |
|---|---:|---:|
| n | 450 | 450 |
| Top1 hits | 245 (54.44%) | 144 (32.00%) |
| Mean top1 probability | 47.98% | 36.47% |
| Observed top1 win rate | 54.44% | 54.44% |
| Brier | 0.23165 | 0.28327 |
| Logloss | 0.65532 | 0.76567 |
| Top1 lane changed | — | 218 / 450 |

Both cohorts show worse Brier and logloss and substantially fewer top1 hits when the intercept is removed. The change affects more than just probability scale: it changes the top1 ranking in 305 of 577 settled rows.

## Interpretation
1. The intercept is an active structural part of the pairwise ranking, not a harmless constant that can be discarded.
2. Because comparisons are enumerated in ascending lane order and reverse comparisons negate the stored logit, a positive intercept creates a systematic lower-lane-number prior in the derived utilities. This may be one mechanism through which the model encodes lane advantage.
3. The model also includes lane-identity and course-position difference features. The intercept's separate contribution should therefore be understood as part of the jointly fitted structure, not interpreted as an independently causal lane effect.
4. The ablation is a recent, partially persisted, four-date settled subset. It does not prove that the intercept is optimal or that its effect generalizes. It does show that removing it without retraining is strongly damaging in this sample.
5. Do not zero the intercept, manually adjust it, or modify lane priors based on this diagnostic. Any alternative needs a retrained model and a frozen forward test.

## Decision
**KEEP CURRENT INTERCEPT IN SHADOW MODEL; HOLD PRODUCTION ADOPTION.** Preserve the frozen model as-is for continued forward validation. Investigate the lane prior only through a separately trained candidate, with chronological holdout and independent forward dates. No production code, scoring, ticket selection, staking, weights, or schedules changed.
