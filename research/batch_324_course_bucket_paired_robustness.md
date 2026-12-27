# Batch 324 — course-bucket paired robustness and day-cluster uncertainty

## Immutable inputs
Recomputed from the same frozen artifacts as Batch323:
- Probability predictions: `data/predictions_probability_shadow.csv`, SHA `ad7a2309b7b2b27a5fd9021850fb683a9ae7831b`
- Same-time rank baseline: `data/predictions.csv`, SHA `f697a89f4e443045e8f9dc19bf88bd3559be2836`
- Settled outcomes: `data/results_probability_shadow.csv`, SHA `0e4f14ab7c64a29727eacd750642c6ff88119af7`
- Pair requires exact race key, settled result, populated baseline main/backup, and exact `generated_at` match.
- Sample: 0/6 = 208 races; 6/6 = 1,150 races; 10 dates (Dec18–27, 2026).

## Paired hit discordance
Exact two-sided McNemar/binomial test on race-level discordant hit outcomes:
| Bucket | Probability-only hits | Baseline-only hits | Net extra hit races | Two-sided p |
|---|---:|---:|---:|---:|
| 0/6 | 41 | 13 | +28 | 0.000175 |
| 6/6 | 258 | 70 | +188 | 1.91e-26 |

These p-values treat races as independent and do not adjust for date clustering; they are descriptive supporting evidence, not a final deployment gate.

## Daily paired direction
| Bucket | Hit-rate advantage days | ROI advantage days | ROI tie days |
|---|---:|---:|---:|
| 0/6 | 8 of 10 | 8 of 10 | 0 |
| 6/6 | 10 of 10 | 6 of 10 | 0 |

The 0/6 group includes only five races on Dec18; day-level direction is therefore sensitive to small denominators. The 6/6 hit-rate edge is directionally consistent across all ten dates, while ROI is not.

## Day-cluster bootstrap
Resampled the ten calendar-day clusters with replacement (200,000 replicates; each sampled day carries its full race count, hit counts, and returns). Reported difference is probability model minus rank baseline.
| Bucket | Point hit-rate delta | 95% day-cluster interval | Point ROI delta | 95% day-cluster interval |
|---|---:|---:|---:|---:|
| 0/6 | +13.46 pp | +8.33 to +18.09 pp | +25.48 pp | −1.00 to +45.24 pp |
| 6/6 | +16.35 pp | +12.33 to +20.05 pp | +1.40 pp | −18.67 to +19.12 pp |

Interpretation:
- The hit-rate advantage remains positive under day-cluster resampling in both buckets.
- ROI uncertainty is wide and includes zero in both buckets. The apparently larger 0/6 ROI advantage is not yet robust enough to claim a reliable recovery-rate improvement.
- Ten date clusters are still a small basis for inference; bootstrap intervals should be treated as exploratory.

## Decision
**HOLD production selector unchanged.**
- Continue the probability model in 0/6 and 6/6 as shadow candidates; the hit-rate evidence is promising.
- Do not claim profitability or a statistically established ROI advantage.
- Keep 1–5/6 fallback unchanged.
- Next validation should extend the frozen same-time paired comparison to a new, non-overlapping date window. Pre-register the cohort, preserve input hashes, and evaluate hit rate, ROI, payout caps, and day-level dispersion without retuning.
- No production files, model weights, ticket selection, staking, or schedule changed.
