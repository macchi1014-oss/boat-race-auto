# Batch 309 — Dec22–25 venue and race-number stratification

## Scope and decision

Research-only decomposition of the already audited Dec22–25 shadow comparison. This is not a new independent holdout and must not be treated as prospective evidence. No production files, weights, ticket selection, staking, or scheduling were changed.

Decision: retain the selected model in shadow only. The hit-rate improvement is geographically broad in this four-day sample, but ROI remains below break-even overall and varies sharply by venue. Do not tune venue-specific weights from this small sample.

## Immutable inputs

- Branch: `research/multi-team-pilot`
- Parent branch head: `b4e31d0e4a22a562554d79cc91b52dd423cb3a14`
- Race snapshots:
  - Dec22: `895156ded43bbcdee5ff18523bc6a8594f47ae38`
  - Dec23: `69620ae638664d9dca292574a49eafdc04b34f5a`
  - Dec24: `38fae4c7f34d91332e5cd7e5c88bb219f2abbc2a`
  - Dec25: `f08941dac0ab77bcfae88c22aa2710d4020eaa29`
- Baseline and selected predictions for Dec22 taken from the corresponding `data/predictions.csv` rows; Dec23–25 selected tickets taken from the latest pre-deadline snapshot and baseline tickets reconstructed from stored weighted metric points using the audited `main.py` rank-points algorithm.
- Settled outcomes and payouts: `data/race_results.csv`
- Comparison: six exact ordered trifecta tickets per race, ¥100 each, total stake ¥600. One winning ticket credits its listed payout. No refunds/rebates.

## Overall reconciliation

This reconstruction reproduces Batch 307's aggregate exactly:

| Model | Races | Hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 647 | 108 | 16.69% | ¥199,200 | 51.31% | -¥189,000 |
| Selected | 647 | 221 | 34.16% | ¥278,320 | 71.70% | -¥109,880 |

Selected-minus-baseline: +17.47 percentage points hit rate; +20.39 percentage points ROI. Both remain loss-making.

## Venue decomposition

Only 20 of 24 venues appear in this captured cohort. Venues 4, 5, 12, and 14 have no settled joined rows in this four-day set. Small venue samples are descriptive only.

| Venue | Races | Baseline hit % | Selected hit % | Hit Δ pp | Baseline ROI % | Selected ROI % |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 36 | 19.44 | 27.78 | +8.33 | 37.31 | 54.72 |
| 2 | 36 | 5.56 | 22.22 | +16.67 | 8.01 | 38.47 |
| 3 | 12 | 25.00 | 41.67 | +16.67 | 38.89 | 70.00 |
| 6 | 48 | 12.50 | 27.08 | +14.58 | 36.77 | 64.17 |
| 7 | 24 | 16.67 | 25.00 | +8.33 | 55.63 | 32.92 |
| 8 | 48 | 14.58 | 45.83 | +31.25 | 44.10 | 81.22 |
| 9 | 48 | 12.50 | 31.25 | +18.75 | 34.86 | 76.60 |
| 10 | 24 | 8.33 | 20.83 | +12.50 | 24.24 | 38.96 |
| 11 | 48 | 20.83 | 33.33 | +12.50 | 65.42 | 55.10 |
| 13 | 36 | 19.44 | 38.89 | +19.44 | 51.44 | 119.17 |
| 15 | 32 | 25.00 | 18.75 | -6.25 | 287.50 | 40.47 |
| 16 | 24 | 20.83 | 41.67 | +20.83 | 50.07 | 80.63 |
| 17 | 12 | 41.67 | 50.00 | +8.33 | 71.25 | 82.64 |
| 18 | 36 | 22.22 | 38.89 | +16.67 | 74.95 | 103.52 |
| 19 | 47 | 19.15 | 51.06 | +31.91 | 19.47 | 114.82 |
| 20 | 36 | 19.44 | 25.00 | +5.56 | 28.56 | 25.65 |
| 21 | 24 | 20.83 | 45.83 | +25.00 | 34.31 | 179.17 |
| 22 | 12 | 16.67 | 33.33 | +16.67 | 98.89 | 55.97 |
| 23 | 48 | 6.25 | 33.33 | +27.08 | 8.68 | 59.69 |
| 24 | 16 | 12.50 | 43.75 | +31.25 | 19.58 | 48.23 |

- Selected hit rate was higher in 19 of the 20 represented venues; venue 15 was the only exception.
- Selected ROI was higher in 15 venues and lower in 5 (7, 11, 15, 20, 22).
- Venue 15's baseline ROI is strongly payout-skewed in this small sample; its 32 races are not enough to justify a venue-specific rule.
- Selected ROI exceeded 100% in only three represented venues (13, 18, 19, 21 actually four); these isolated results do not offset the overall negative return.

## Race-number decomposition

| Race numbers | Races | Baseline hit % | Selected hit % | Hit Δ pp | Baseline ROI % | Selected ROI % |
|---|---:|---:|---:|---:|---:|---:|
| 1–4R | 220 | 15.91 | 32.73 | +16.82 | 63.11 | 64.33 |
| 5–8R | 215 | 18.14 | 34.42 | +16.28 | 52.07 | 61.07 |
| 9–12R | 212 | 16.04 | 35.38 | +19.34 | 38.30 | 90.11 |

Hit-rate improvement appears in all three race-number bands. ROI is still below 100% in every band. The larger late-race ROI gap is descriptive and could be payout-composition noise; do not introduce a late-race multiplier based on this sample.

## Limitations and next test

- Same four calendar dates as Batch 307/308; this is a decomposition, not independent validation.
- Only 20 venues are represented; four are absent.
- Several venue cells have only 12–24 races.
- No confidence intervals or significance claims are made for these small strata.
- No per-venue or race-number tuning. Preserve the current frozen comparison.
- Next decisive evidence must come from a new prospective window with complete six-racer identity snapshots, frozen ticket capture before deadline, and settled-result joins. Continue to report overall hit rate, uncapped/capped ROI, and venue/day stability separately.
