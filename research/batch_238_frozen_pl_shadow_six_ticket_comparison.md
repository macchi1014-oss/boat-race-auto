# Batch 238: Frozen PL shadow six-ticket comparison against recorded live outcomes

## Objective
Use the newly synchronized settled outcomes to measure the six-ticket Pairwise Plackett-Luce (PL) shadow selections against the recorded live selection outcomes on the exact same race keys. This is a ticket-level shadow comparison, not the 120-way probability-retention experiment.

## Data and validation
- Research branch `data/predictions_probability_shadow.csv`: 2,976 rows.
- Matched to settled outcomes: 2,782 unique race keys, 2026-12-05 through 2026-12-22.
- All 2,782 shadow rows had `generated_at` at or before `closed_at`.
- All 2,782 rows had exactly six valid, distinct trifecta tickets (three main + three backup).
- Settlement outcome and payout taken from `data/race_results.csv`.
- Both policies charged the same assumed stake: six tickets × ¥100 = ¥600 per race.
- One winning payout at most per race. Also report a ¥5,000 per-hit payout cap to reduce jackpot sensitivity.
- Live hit classification uses the stored `main_hit` or `backup_hit` result flags. Shadow hit classification independently checks the frozen PL six tickets against the winning combination.

## Overall results

| Metric | PL shadow six | Recorded live six |
|---|---:|---:|
| Races | 2,782 | 2,782 |
| Hits | 812 | 562 |
| Hit rate | 29.19% | 20.20% |
| Return | ¥1,118,790 | ¥1,064,790 |
| ROI | 67.03% | 63.79% |
| Profit | -¥550,410 | -¥604,410 |
| ROI with ¥5,000 payout cap | 62.92% | 53.01% |

PL shadow improves hit rate by 8.99 percentage points and nominal ROI by 3.24 points, with ¥54,000 more return on the same stake. However, both policies remain materially below break-even. The capped ROI difference (+9.91 points) suggests the pooled difference is not solely due to uncapped jackpots, but it is not proof of a robust future edge.

## Paired hit transitions
- Both hit: 409 races.
- PL shadow only: 403 races.
- Recorded live only: 153 races.
- Neither: 1,817 races.

Net paired hit difference: +250 races for PL shadow. This is a meaningful hit-rate signal on this historical sample.

## Time stability
Across the 18 date cohorts (Dec 5–22), PL shadow hit rate was higher on 11 dates, lower on 4, and equal on 3. The late Dec 19–22 subset was close:
- PL shadow: 186/600 hits (31.00%), ROI 66.73%, capped ROI 61.81%.
- Recorded live: 183/600 hits (30.50%), ROI 65.78%, capped ROI 61.25%.

The early Dec 5–18 subset showed the larger difference:
- PL shadow: 626/2,182 hits (28.69%), ROI 67.11%, capped ROI 63.23%.
- Recorded live: 379/2,182 hits (17.37%), ROI 63.24%, capped ROI 52.45%.

This early-window difference is encouraging but should be treated cautiously: it compares shadow PL tickets to the live-recorded selection, which used different selection logic during part of this period. The late-window comparison is closer to a same-model consistency check and shows only a small advantage.

## Interpretation
1. PL shadow's six-ticket selection has a materially higher observed hit rate in the pooled historical comparison.
2. ROI remains below 100%; higher hit rate has not translated into profitability.
3. The strongest pooled gain comes from Dec 5–18, when the shadow PL policy and recorded live policy were different. Do not interpret this as a clean randomized model comparison.
4. Dec 19–22 is the more conservative recent comparison: +0.50pp hit rate and +0.95pp ROI, not enough evidence for deployment.
5. The 120-way probability-retention experiment remains separate and still needs settled races captured with full probability payloads. Older shadow rows do not have those 120-way payloads.

## Decision
- PL shadow six-ticket hit-rate signal: PROMISING / REQUIRES FORWARD VALIDATION.
- ROI / positive expectation: NOT ESTABLISHED.
- Production adoption: HOLD.
- Do not change the production model or ticket allocation from this result alone.

## Next validation
Continue frozen forward shadow capture and compare on the next independent settled dates. Preserve exact prediction-time tickets and timestamps. Report paired hit transitions, capped and uncapped ROI, and daily stability. Separately continue the 120-way probability-retention evaluator once full-payload prediction dates settle.
