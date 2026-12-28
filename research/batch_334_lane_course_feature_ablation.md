# Batch 334 — lane identity / course feature ablation

## Scope
Read-only feature-group ablation of the frozen pairwise Plackett–Luce model, using persisted pre-race `model_input_json` and settled outcomes. Two feature groups are separately neutralized while all other model parameters remain frozen:
- Lane identity: set vector indices 18–23 (lane one-hot) to zero.
- Course signal: set indices 12–17 (course one-hot) and index 24 (course-minus-lane delta) to zero. Keep index 25 (course missing indicator) unchanged.

This is a sensitivity diagnostic, not a retrained candidate or a causal estimate.

## Sources
- Predictions SHA: `0e3b87caae168f1705db5c3f018d43f104829c85`
- Results SHA: `4b1a3b23591538ae85115179f4406b300b2fbc1b`
- Frozen model SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- Inference source SHA: `2eb53b7772cc60a18daeb8db5faad860b750f227`
- Settled paired rows: 577 (0/6: 127; 6/6: 450), Dec25–28.

The baseline inference was parity-checked against stored rows in the previous diagnostic; this batch reuses the same feature construction and frozen parameters.

## Results

### Course-known 0/6 (n=127)
Course features are already missing in this cohort, so course ablation correctly produces no change.

| Metric | Baseline | Lane identity removed |
|---|---:|---:|
| Top1 hits | 60 (47.24%) | 36 (28.35%) |
| Mean top1 probability | 37.60% | 33.31% |
| Observed top1 win rate | 47.24% | 47.24% |
| Brier | 0.23706 | 0.26718 |
| Logloss | 0.66653 | 0.73189 |
| Top1 lane changed | 0 | 49 |

Course ablation: unchanged across all 127 rows, as expected.

### Course-known 6/6 (n=450)

| Metric | Baseline | Course signal removed | Lane identity removed |
|---|---:|---:|---:|
| Top1 hits | 245 (54.44%) | 203 (45.11%) | 186 (41.33%) |
| Mean top1 probability | 47.98% | 40.67% | 38.48% |
| Observed top1 win rate | 54.44% | 54.44% | 54.44% |
| Brier | 0.23165 | 0.24671 | 0.26225 |
| Logloss | 0.65532 | 0.68756 | 0.72077 |
| Top1 lane changed | 0 | 93 | 128 |

Both groups are informative in the full-course cohort. Removing lane identity damages the metrics more in this sample, while removing course signals also consistently reduces top1 hits and worsens both proper scoring rules.

## Daily consistency (6/6)
| Date | n | Baseline hits | No course hits | No lane identity hits |
|---|---:|---:|---:|---:|
| Dec25 | 115 | 72 | 58 | 50 |
| Dec26 | 97 | 46 | 36 | 34 |
| Dec27 | 123 | 68 | 59 | 56 |
| Dec28 | 115 | 59 | 50 | 46 |

Both ablations underperform baseline on each of the four dates in this cohort.

## Interpretation and limitations
1. Lane identity and course-position information both contribute materially to this model's current ranking in the settled sample.
2. Lane identity appears especially important when course information is absent (0/6). For 6/6, both feature groups add signal.
3. This is a fixed-parameter ablation: setting features to zero creates inputs outside the original fitted feature distribution. It measures model dependence/sensitivity, not the expected performance of a model retrained without those features.
4. The settled sample is only four consecutive dates and 577 races; it is not independent long-horizon evidence and does not establish causal feature importance.
5. Do not remove either group or manually adjust coefficients based on this test. A retrained alternative must be evaluated chronologically and on new forward dates.

## Decision
**KEEP BOTH FEATURE GROUPS IN THE SHADOW MODEL; HOLD PRODUCTION ADOPTION.** Continue forward observation and consider a separately retrained ablation candidate only if a larger training/holdout design is available. No production files, scoring, ticket selection, staking, weights, or schedules changed.
