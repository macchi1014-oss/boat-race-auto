# Batch 205 — Probability-band and race-time audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: same 446 complete-course paired races used in Batch 204, where PL and baseline tickets are both available. This reuses the existing settled cohort; it is exploratory, not an independent holdout.

## Probability-band results
PL six-ticket event probability bands:

| Forecast band | Races | PL hits | PL hit rate | PL ROI | Baseline hit rate | Baseline ROI |
|---|---:|---:|---:|---:|---:|---:|
| 10–20% | 40 | 5 | 12.50% | 53.33% | 2.50% | 10.04% |
| 20–30% | 149 | 39 | 26.17% | 67.33% | 8.72% | 51.13% |
| 30–40% | 136 | 44 | 32.35% | 70.10% | 15.44% | 119.02% |
| 40–50% | 120 | 49 | 40.83% | 63.90% | 31.67% | 100.15% |

The hit rate generally rises with forecast probability, so the score has useful ranking signal. However, the forecast is not a safe ticket filter: even the 40–50% band returned only 63.90% ROI. The 30–40% band has a baseline ROI spike, likely payout-sensitive and not enough to justify a switch.

## Threshold sensitivity
| Keep races with forecast >= | Races kept | PL hit rate | PL ROI | PL net |
|---|---:|---:|---:|---:|
| 0% (all) | 446 | 30.94% | 66.02% | -¥90,930 |
| 20% | 405 | 32.59% | 67.24% | -¥79,600 |
| 25% | 332 | 34.34% | 65.72% | -¥68,290 |
| 30% | 256 | 36.33% | 67.19% | -¥50,390 |
| 35% | 174 | 38.51% | 63.61% | -¥37,990 |
| 40% | 120 | 40.83% | 63.90% | -¥25,990 |

Higher thresholds mechanically raise hit rate but do not improve ROI materially; all retained subsets remain substantially negative. Threshold selection on this reused cohort would also overfit. Do not introduce a probability cutoff.

## Race-time bands
| Scheduled close time | Races | PL hit rate | PL ROI | Baseline hit rate | Baseline ROI |
|---|---:|---:|---:|---:|---:|
| Before 11:00 | 54 | 27.78% | 76.36% | 12.96% | 84.85% |
| 11:00–13:59 | 167 | 35.33% | 70.83% | 17.37% | 73.53% |
| 14:00–16:59 | 142 | 28.87% | 60.82% | 18.31% | 117.82% |
| 17:00 onward | 83 | 27.71% | 58.51% | 13.25% | 31.73% |

The 14:00–16:59 baseline return is payout-sensitive; no stable time-of-day edge is established. These are close-time bands, not a claim about when snapshots or predictions were generated.

## Decision
**HOLD / no probability threshold, time-of-day rule, or ticket-selection change.** Probability provides useful ranking (observed hit rates rise across bands), but does not currently identify profitable subsets. Need broader paired coverage and a chronological untouched forward test before tuning or deployment. Production unchanged.
