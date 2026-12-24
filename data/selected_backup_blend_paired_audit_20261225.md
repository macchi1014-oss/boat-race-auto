# Selected / baseline-backup blend paired audit — 2026-12-25

## Scope and validation
- Source: `main` branch `data/predictions.csv` and `data/race_results.csv`.
- Dates: 2026-12-18 through 2026-12-24.
- Settled prediction/result joins: 1,091 exact `date|stadium_number|race_number` matches.
- The stored baseline fields are absent on 57 of those rows (all on Dec 18). Therefore the paired policy comparison below uses only the 1,034 rows where both current selected and stored baseline tickets exist.
- All 1,034 predictions were generated before their recorded close time.
- Current selected tickets and each blended policy contain six distinct tickets per race.
- Gross payout accounting: 6 tickets × ¥100 per race; no returned-lane refunds are included. Treat ROI as gross and do not compare it to refund-adjusted official settlement figures.

## Policy definition
- Current selected main 3 are fixed.
- For k=1/2/3, fill the backup slots with the first k stored-baseline backup tickets, then selected backup tickets, deduplicating against main and other backups; fill any remaining slot from the remaining selected/baseline backup order.
- Baseline is its stored main 3 + backup 3.

## Paired aggregate (n=1,034)
| Policy | Hit races | Hit rate | Gross return | Gross ROI | Profit | ≥¥10,000 hits |
|---|---:|---:|---:|---:|---:|---:|
| Current selected | 323 | 31.24% | ¥410,580 | 66.18% | -¥209,820 | 1 |
| Stored baseline | 162 | 15.67% | ¥384,620 | 62.00% | -¥235,780 | 8 |
| Blend k=1 | 324 | 31.33% | ¥430,640 | 69.41% | -¥189,760 | 3 |
| Blend k=2 | 310 | 29.98% | ¥466,040 | 75.12% | -¥154,360 | 6 |
| Blend k=3 | 300 | 29.01% | ¥451,780 | 72.82% | -¥168,620 | 6 |

## Daily paired results
| Date | n | Current hits / ROI | Baseline hits / ROI | k1 hits / ROI | k2 hits / ROI | k3 hits / ROI |
|---|---:|---:|---:|---:|---:|---:|
| Dec 18 | 98 | 29 / 69.39% | 14 / 101.34% | 32 / 130.78% | 29 / 128.98% | 28 / 128.74% |
| Dec 19 | 144 | 36 / 49.99% | 22 / 61.20% | 36 / 49.99% | 35 / 63.16% | 35 / 59.66% |
| Dec 20 | 168 | 50 / 66.35% | 25 / 45.43% | 48 / 63.17% | 43 / 56.29% | 42 / 54.81% |
| Dec 21 | 144 | 42 / 62.31% | 25 / 99.78% | 44 / 71.39% | 44 / 111.44% | 44 / 119.94% |
| Dec 22 | 144 | 55 / 84.38% | 28 / 70.81% | 54 / 78.50% | 51 / 55.63% | 48 / 49.12% |
| Dec 23 | 168 | 55 / 70.27% | 25 / 44.40% | 54 / 55.81% | 53 / 74.36% | 52 / 69.27% |
| Dec 24 | 168 | 56 / 61.65% | 23 / 33.94% | 56 / 60.63% | 55 / 59.13% | 51 / 52.97% |

## Interpretation
- Current selected materially improves hit frequency versus stored baseline on this paired sample (+161 hit races, +15.57 percentage points), but the improvement in gross ROI is modest (+4.18 points) and the strategy remains deeply loss-making.
- k=1 has the highest hit rate (324/1,034), just one hit race above current selected. k=2 has the best gross ROI and return, but sacrifices 14 hit races versus current selected. k=3 is between k=1 and k=2 on gross ROI and has still fewer hits.
- No blend dominates across hit rate, payout capture, and ROI. Day-level results are unstable: for example k=2/k=3 improve Dec 21 ROI, while current selected is materially better on Dec 22 and Dec 24.
- High-payout capture remains weak for current selected and inconsistent for blends. The baseline has more ≥¥10,000 hits (8) than any alternative except k=2/k=3 (6 each).
- This is a seven-day retrospective paired audit, not an untouched prospective holdout. The Dec 18 cohort is partial relative to the other dates because baseline fields are missing for 57 settled races.
- **Decision: research-only. Do not adopt k=1, k=2, or k=3 in production.** Continue frozen shadow comparison on future untouched dates, with official refund treatment added before any ROI decision.
