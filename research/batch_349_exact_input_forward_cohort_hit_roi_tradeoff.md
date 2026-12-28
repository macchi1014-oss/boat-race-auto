# Batch349 — Exact-input settled cohort: PL vs stored baseline

Date: 2026-12-29 (JST)
Branch: `research/multi-team-pilot`
Scope: research-only audit; no production files or selectors changed.

## Frozen inputs

- `data/predictions_probability_shadow.csv` (research branch), SHA `554b786a17100e96749e45b7445da6a5c09ab15c`
- `data/trifecta_probability_model.json` (research branch), SHA `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `data/race_results.csv` (main), SHA `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- `data/predictions.csv` (main), SHA `36fb11d1b1cb89892c811659031721ea92c11967`

The current probability shadow contains 3,372 rows; 588 rows have exact feature-vector payloads and hashes. Of these exact-input rows, 372 had a settled result available in main race_results.csv through Dec 28. Frozen-model replay reproduced the stored six-ticket order on 372/372 joined rows.

## Same-race six-ticket comparison

Fixed stake: ¥600 per race (three main + three backup). Current PL tickets compared against the stored `baseline_main_candidates` + `baseline_backup_candidates` from the production prediction record, on the exact same settled races.

| Course-known mask | Races | PL hits | PL hit rate | PL return | PL ROI | Baseline hits | Baseline hit rate | Baseline return | Baseline ROI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6/6 | 348 | 109 | 31.32% | ¥148,600 | 71.17% | 67 | 19.25% | ¥152,590 | 73.08% |
| 0/6 | 15 | 3 | 20.00% | ¥2,500 | 27.78% | 0 | 0.00% | ¥0 | 0.00% |
| 1–5/6 | 9 | 2 | 22.22% | ¥1,930 | 35.74% | 1 | 11.11% | ¥1,370 | 25.37% |

Important interpretation:
- The 6/6 PL selector gains 42 hits over baseline (+12.07 percentage points), but ROI is 1.91 points lower and return is ¥3,990 lower on the same 348 races. This is a hit-rate/return trade-off, not a clear overall win.
- Both 6/6 strategies are substantially below break-even (100% ROI). Do not interpret higher hit rate as profitability.
- 0/6 and 1–5/6 samples are too small for a stable decision. The 0/6 comparison is only 15 settled rows; baseline tickets are available but produced no hits in this small cohort.
- The date split for 6/6 is consistent in direction: Dec 27 PL 59/181 hits and ¥80,250 vs baseline 38/181 and ¥82,180; Dec 28 PL 50/167 and ¥68,350 vs baseline 29/167 and ¥70,410. PL hits more often, baseline returns slightly more on both days. Only two day clusters.

## Feature25 corrected zero-contrast diagnostic

On the exact-input partial-course cohort, keep all frozen parameters and replace only each pairwise raw feature difference at index 25 with zero before standardization. This preserves the learned intercept, scaler means/scales, and all other coefficients.

- Exact partial rows: 9 settled (known-course counts 1:3, 2:2, 3:2, 5:2).
- Current PL: 1/9 hit, ¥910 return, ROI 16.85%, net −¥4,490.
- Zero-contrast diagnostic: 2/9 hits, ¥2,280 return, ROI 42.22%, net −¥3,120.
- Paired discordance: zero-contrast only 1, current only 0, both 1, neither 7.
- Both variants remain below break-even; n=9 is not sufficient to promote the diagnostic.

## Decision

HOLD. Keep the current production selector unchanged. Do not promote zero-contrast or replace the 6/6 PL selector based on this small and recent cohort. The result shows a measurable trade-off: probability ranking improves hit coverage in 6/6 inputs, while the stored baseline slightly outperforms on return. Next validation should expand the chronological forward sample, report hit rate and ROI together, and retain day-cluster uncertainty. Partial-course tests remain separately gated by exact feature payload parity.

No production scoring, ticket selection, stake, schedule, or model parameters were modified.
