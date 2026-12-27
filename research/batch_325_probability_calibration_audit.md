# Batch 325 — probability-shadow calibration audit by course completeness

## Immutable inputs
- `data/predictions_probability_shadow.csv`, SHA `ad7a2309b7b2b27a5fd9021850fb683a9ae7831b`
- `data/results_probability_shadow.csv`, SHA `0e4f14ab7c64a29727eacd750642c6ff88119af7`
- Join: exact date, venue number, race number. Prediction fields are pre-race; outcomes are read only from settled result rows.
- This is a calibration audit of all available joined probability-shadow outcomes, not the narrower same-`generated_at` paired baseline cohort used in Batch323/324.
- Cohorts: 0/6 = 561 settled races; 6/6 = 2,643 settled races. 1–5/6 omitted because current selector uses the rank-points fallback rather than the probability selector.

## Six-ticket event calibration
Event = at least one exact ordered trifecta hit in the six frozen tickets.
| Course count | Races | Mean predicted six-ticket probability | Observed hit rate | Observed minus predicted | Brier score |
|---|---:|---:|---:|---:|---:|
| 0/6 | 561 | 25.62% | 29.06% | +3.44 pp | 0.2004 |
| 6/6 | 2,643 | 32.33% | 32.50% | +0.17 pp | 0.2132 |

Reliability bins (predicted probability band → mean prediction / observed hit rate):
- 0/6:
  - 0–20%: 15.92% / 19.88% (171 races)
  - 20–40%: 27.87% / 31.30% (345)
  - 40–60%: 45.16% / 46.67% (45)
- 6/6:
  - 0–20%: 16.59% / 16.94% (307)
  - 20–40%: 29.63% / 31.59% (1,719)
  - 40–60%: 46.74% / 41.92% (582)
  - 60–80%: 63.58% / 57.14% (35)

## Top-1 win-probability calibration
| Course count | Races | Mean predicted top-1 probability | Observed top-1 win rate | Observed minus predicted | Brier score |
|---|---:|---:|---:|---:|---:|
| 0/6 | 561 | 37.78% | 50.09% | +12.31 pp | 0.2505 |
| 6/6 | 2,643 | 48.10% | 59.18% | +11.08 pp | 0.2348 |

Top-1 reliability bins:
- 0/6:
  - 20–40%: 31.51% / 41.36% (353)
  - 40–60%: 47.02% / 63.35% (191)
  - 60–80%: 63.96% / 82.35% (17)
- 6/6:
  - 0–20%: 19.01% / 0.00% (1; too small to interpret)
  - 20–40%: 33.34% / 42.77% (851)
  - 40–60%: 49.60% / 62.79% (1,255)
  - 60–80%: 67.53% / 76.60% (517)
  - 80–100%: 82.77% / 84.21% (19)

## Interpretation
1. The six-ticket probability is close to aggregate calibration in the 6/6 group (+0.17 pp); the 0/6 group underpredicts hit frequency by 3.44 pp.
2. Top-1 win probability is materially underconfident in both groups (about +11 to +12 pp observed-over-predicted). This is a clearer calibration defect than the six-ticket probability.
3. The top-1 gap does not by itself justify multiplying probabilities or changing ticket ranks. The top-1 event and six-ticket exact-trifecta event are different targets; calibration should be fitted separately.
4. Bins at the extremes have small counts, particularly 0/6 60–80% (17) and 6/6 80–100% (19). Treat bin-level rates as noisy.
5. Calibration sample overlaps historical dates and is not a fresh prospective holdout. The 0/6/6/6 cohorts are selected by available-course coverage, not randomized populations.

## Recommended next experiment
- Keep ticket ranking and live selector unchanged.
- In a research-only branch, fit a simple monotone calibration map for top-1 probability using strictly chronological training folds, then test on later untouched dates. Compare raw vs calibrated log loss, Brier score, reliability, top-1 accuracy, and six-ticket hit/ROI separately.
- Do not use the same dates both to fit and report calibration. Preserve a fixed date boundary and source SHAs.
- Continue collecting new prospective settled races, especially 0/6 and 6/6, and keep 1–5/6 as the unchanged rank-baseline control.

## Decision
**HOLD production changes.** The audit identifies a concrete research target—top-1 probability underconfidence—but does not prove that calibration changes will improve ticket selection or ROI. No production weights, probabilities, tickets, staking, or schedules changed.
