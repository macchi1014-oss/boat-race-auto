# Batch344 — Partial-course raw/fallback separation and ablation parity gate

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: correction of Batch342 cohort attribution and validation of whether archived snapshots can support a feature-25 counterfactual. No production changes.

## Frozen source snapshot
- `data/predictions_probability_shadow.csv` SHA: `a143ecd060dc2b926b9aadde976b0c48d2fba54e`
- `data/results_probability_shadow.csv` SHA: `5c677ce81cf57eb79a72c32a5f22696547c51d4b`
- `data/predictions.csv` SHA: `e8b1651ab25ab2c2e649f2a68bb362e0ed8f7ca8`
- Exact join key: date + stadium_number + race_number.
- Settled partial-input paired cohort: 292 races.

## Correction: separate raw PL rows from already-fallback rows
The probability shadow CSV contains two model-version populations:
- Raw probability-model rows: `pairwise_plackett_luce_2025_v1`
- Already-fallback rows: `pairwise_plackett_luce_2025_v1_partial_course_fallback_base`

Of the 292 settled partial-input paired races:
- 239 were genuine raw PL rows.
- 53 were already rank-points fallback rows. Their stored six candidates exactly matched the rank baseline, so they must not be counted as raw PL performance.

### Correct raw-model comparison (n=239)
| Strategy | Hits | Hit rate | Return | ROI |
|---|---:|---:|---:|---:|
| Raw PL | 17 | 7.11% | ¥54,860 | 38.26% |
| Rank-points baseline | 38 | 15.90% | ¥109,300 | 76.22% |

Paired hit discordance:
- Raw PL only: 14
- Baseline only: 35
- Both: 3
- Neither: 187

The baseline has 21 more hits and ¥54,440 more return on the exact same 239 races. Both remain below break-even.

The 53 already-fallback rows had 3 hits (5.66%) and 12.04% ROI for both stored strategies; they are excluded from the raw-model comparison above.

### Raw PL by known-course count
| Known courses | n | Raw PL hit | Baseline hit | Raw PL ROI | Baseline ROI |
|---|---:|---:|---:|---:|---:|
| 1 | 55 | 9.09% | 18.18% | 19.36% | 106.85% |
| 2 | 45 | 0.00% | 13.33% | 0.00% | 148.59% |
| 3 | 44 | 4.55% | 18.18% | 14.55% | 54.58% |
| 4 | 58 | 8.62% | 17.24% | 66.75% | 49.86% |
| 5 | 37 | 13.51% | 10.81% | 96.40% | 9.73% |

The baseline hit rate is higher in known counts 1–4, while the raw PL has a higher hit rate at count 5. ROI is volatile in small strata. Do not create count-specific rules from this sample.

## Feature-25 ablation attempt: parity gate failed
A counterfactual inference replay was attempted using archived `data/snapshots/race/YYYYMMDD.part000.jsonl` files for Dec5–21 and the frozen model parameters.

- Reconstructed original six-ticket order exactly matched the stored candidate order in only 4 of 292 paired races (1.37%).
- The archived race snapshots were not the exact model-input payload used when the probability shadow was generated; capture timestamps and course/preview contents differ.
- Therefore the apparent feature-25-zeroed replay results are **invalid and discarded**. No hit-rate or ROI claim is made from that counterfactual.
- The shadow CSV's `feature_vectors_json`, `feature_payload_sha256`, and `model_parameters_sha256` fields are blank in the relevant historical rows, so exact input reconstruction is currently impossible from those records.

This is a hard stop: do not use reconstructed snapshot inputs for feature ablation until original-input parity is demonstrated.

## Interpretation
1. The partial-input raw PL underperformance remains strongly supported after removing rows already using fallback.
2. The feature-25 OOD mechanism remains a plausible code-level explanation based on its scaler and coefficient, but a measured performance improvement from removing it has **not** been established.
3. The previous Batch342 pooled raw-vs-baseline figures included 53 already-fallback rows; the corrected raw-only comparison above is the proper attribution.

## Decision
**HOLD the partial-course rank fallback. HOLD any feature-25 coefficient ablation claim pending exact input parity.**

## Next required research instrumentation
In a research-only capture path, preserve before any fallback mutation:
- exact six raw PL candidate strings and all 120 permutation probabilities;
- exact 6×26 feature vectors used by inference;
- course-known mask and per-lane source/provenance;
- model parameter hash and feature schema version;
- input capture timestamp and the exact official/API source timestamps;
- separately selected/fallback six-ticket candidates.

Then run an inference-parity test requiring exact candidate-order reproduction and tight probability tolerance before any counterfactual. No production logic, ticket selection, stake, or workflow changes.
