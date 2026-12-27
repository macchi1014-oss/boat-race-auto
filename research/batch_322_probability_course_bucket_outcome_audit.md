# Batch 322 — probability shadow course-count bucket outcome audit

## Immutable inputs
- Predictions: `main:data/predictions_probability_shadow.csv`, blob SHA `ad7a2309b7b2b27a5fd9021850fb683a9ae7831b`
- Settlements: `main:data/results_probability_shadow.csv`, blob SHA `0e4f14ab7c64a29727eacd750642c6ff88119af7`
- Joined by exact (date, stadium_number, race_number); only settled rows with a matching pre-race prediction included.
- Prediction rows: 3828; settled result rows: 3621; exact joined races: 3621.
- Course bucket is the stored pre-race `course_known_count`: 0, 1–5, or 6.

## Results by course-information bucket
All tickets are six x ¥100, total stake ¥600 per race. Hit means at least one exact ordered trifecta among main or backup tickets.

| Course count | Races | Hits | Hit rate | Return | Stake | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0/6 | 561 | 163 | 29.06% | ¥234,020 | ¥336,600 | 69.52% | ¥-102,580 |
| 1–5/6 | 417 | 52 | 12.47% | ¥113,110 | ¥250,200 | 45.21% | ¥-137,090 |
| 6/6 | 2643 | 859 | 32.5% | ¥1,137,310 | ¥1,585,800 | 71.72% | ¥-448,490 |

## Date coverage and daily dispersion
| Course count | Dates | Daily hit-rate range | Daily ROI range | Positive / negative days |
|---|---:|---:|---:|---:|
| 0/6 | 23 (2026-12-05–2026-12-27) | 17.65–48% | 35.25–124.67% | 4 / 19 |
| 1–5/6 | 23 (2026-12-05–2026-12-27) | 0–38.46% | 0–185% | 4 / 19 |
| 6/6 | 23 (2026-12-05–2026-12-27) | 25–42.57% | 49.59–97.88% | 0 / 23 |

## Interpretation and limitations
- The 1–5 bucket is explicitly routed to rank-points fallback in current `main.py`; it is not a probability-model result. Its performance is a useful routing/control description, not a direct probability-model score.
- The 0 and 6 buckets both use the probability model, but they are different race populations, not randomized matched cohorts. Their raw difference cannot establish that missing course information caused the performance difference.
- The prediction file has 3,828 rows, while 3,621 settled rows were joined; unsettled or unmatched predictions are excluded.
- The 23-day period is Dec5–27, 2026. This is historical shadow evaluation and not a prospective blind holdout. It also does not independently reproduce the baseline-vs-probability paired delta.
- Every bucket has ROI below 100%. Do not interpret higher hit rate as profitability.
- Next required test: on the same exact race keys, reconstruct frozen rank-points baseline tickets and compare probability-vs-baseline separately in 0/6 and 6/6 buckets, with date-cluster uncertainty and payout-cap sensitivity. Keep the 1–5 fallback unchanged pending this test.

## Decision
**HOLD — descriptive bucket audit only.** No evidence here justifies changing the 0/6 route. No production files, model parameters, ticket selection, staking, or schedule changed.
