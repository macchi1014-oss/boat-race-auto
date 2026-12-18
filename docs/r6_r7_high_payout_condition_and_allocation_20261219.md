# R6-R7 high-payout axis failure: condition and ticket-allocation check (2026-12-19)

## Scope and safety
- Research-only. No production prediction, ticket allocation, stake, or `main.py` changes.
- Matched 1,934 races from `second_gen_hierarchical_st_combo.csv`, `second_gen_axis_miss_profile.csv`, `second_gen_axis_condition_grid.csv`, and `racer_history.csv`.
- High payout means actual trifecta payout >= ¥10,000; outcomes/payouts are labels for retrospective evaluation only.
- Race-level weather/course-preview summaries average available racer rows; per-field coverage is shown where material.

## R6-R7 is the weak pocket
- R6-R7: 55 high-payout races; baseline six-ticket hits 0/55.
- R5/R8: 57 high-payout races; baseline hits 2/57.
- Across R6-R7 high-payout misses, 48/55 had the predicted first axis wrong and all 48 were six-ticket misses.
- In the R6-R7 high-payout axis-miss group (n=48), winner-vs-axis mean differences:
  - National win rate: -1.6977 percentage points.
  - Local win rate: -1.9604 percentage points.
  - Motor top-two percentage: -4.2337 percentage points.
  - Historical average ST: +0.0215 seconds (winner slower on average; retrospective).
  - Pre-race snapshot ST: -0.0210 seconds (winner faster on average; only 10 paired records).
  - Exhibition time: +0.0244 seconds (winner slower; only 18 paired records).
- This is consistent with a possible “weak profile, faster immediate start signal” upset pattern, but snapshot ST coverage is too low to trust yet. Historical average ST is a post-race comparison and must not be used as a predictor.

## Environment / course-intent check
R6-R7 high-payout axis-miss races (n=48), compared with R6-R7 low-payout axis-miss races (n=153):
| Field | High payout | Low payout |
|---|---:|---:|
| Mean wind speed | 2.31 | 2.33 |
| Mean wave height | 2.54 | 2.28 |
| Mean preview ST | 0.1167 | 0.1217 |
| Mean exhibition time | 6.7699 | 6.7550 |
| Preview course differs from entry lane | 10.07% | 9.65% |

These differences are modest and do not establish a usable environment or course-change trigger. Snapshot course-number coverage is particularly incomplete (19 high-payout races and 42 low-payout races with any usable snapshot course field).

## Existing backup-axis allocation grid, restricted to R6-R7
| Policy | Low-payout hits / 260 | Low-payout hit rate | High-payout hits / 55 |
|---|---:|---:|---:|
| Current baseline | 66 | 25.38% | 0 |
| Backup spans 2 axes | 71 | 27.31% | 1 |
| Backup spans 3 axes | 67 | 25.77% | 1 |

- The two-axis backup policy adds 5 low-payout hits and 1 high-payout hit in this retrospective slice.
- At 600 yen per race, low-payout-only ROI changes from 74.95% to 79.57%; still below break-even. For high-payout races, the one hit is ¥11,680 on 55 x ¥600 stakes (35.39% ROI). This is not profitable and is only one additional observed hit.
- Across all 1,934 races, the same two-axis policy raised hit rate from 18.72% to 21.61%, but reduced ROI from 77.24% to 72.23% and reduced high-payout hits from 15 to 9. This is a clear hit-rate / payout-capture tradeoff, not a production-ready improvement.

## Decision
Do not deploy a race-number-specific rule or the two-axis policy. The R6-R7 sample is too small, and the overall payout tradeoff is unfavorable.

## Next experiment
1. Build a pre-race-only “fast-start upset” shadow feature from timestamp-valid snapshot ST, with a minimum coverage/reliability gate and shrinkage toward neutral when missing.
2. Compare it with the existing model only on later chronological dates; keep R6-R7 as a pre-registered subgroup, not a training label.
3. Measure exact six-ticket hit rate, high-payout hit count, return, ROI, and ordinary-race degradation together.
4. Keep a separate longshot lane; do not trade away all high-payout capture to improve ordinary hits.

## Interpretation note
Official BOAT RACE guidance says start-exhibition course and actual-race course can differ due to racer tactics. Treat exhibition course as a noisy intent signal, not a guaranteed actual-course prediction.
