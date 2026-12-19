# Course-ST Shadow: subgroup robustness diagnosis (2026-12-20)

## Scope
- Source: `data/course_st_live_shadow_evaluation.csv`
- 2,418 settled paired races, 2026-12-04 through 2026-12-19, 22 venues represented.
- Compare the saved baseline six-ticket set with the raw course-ST six-ticket shadow set.
- Research only. No live prediction logic changed. All figures are hypothetical six-ticket comparisons.

## Overall result
- Baseline: 373/2,418 hits (15.43%), return ¥922,240, ROI 63.57%.
- Raw course-ST: 395/2,418 hits (16.34%), return ¥1,037,880, ROI 71.54%.
- Difference: +22 exact hits (+0.91 percentage points), +¥115,640 simulated return.
- Both variants remain below 100% ROI; this is not evidence of profitability.

## Where the hit-rate change appears
### Winning first lane (post-outcome descriptive split)
| Actual winning first lane | Races | Baseline hits | Course-ST hits | Difference | Return difference |
|---|---:|---:|---:|---:|---:|
| 1 | 1,398 | 226 | 227 | +1 | -¥6,970 |
| 2 | 358 | 50 | 59 | +9 | +¥31,550 |
| 3 | 300 | 37 | 43 | +6 | -¥230 |
| 4 | 174 | 24 | 28 | +4 | +¥37,730 |
| 5 | 129 | 30 | 29 | -1 | -¥11,320 |
| 6 | 59 | 6 | 9 | +3 | +¥64,880 |

The raw course-ST lift is not coming from first-lane-1 wins (+1 only). Most incremental hits are in winning lanes 2–4 (+19 combined); lane 5 is slightly worse. Lane 6 has a very small denominator (59), so its large return difference is payout-sensitive and not a stable basis for a special rule.

### Number of course-ST-active boats
| Active boats | Races | Baseline hits | Course-ST hits | Difference | Return difference |
|---|---:|---:|---:|---:|---:|
| 0 | 20 | 4 | 4 | 0 | ¥0 |
| 1 | 54 | 6 | 6 | 0 | ¥0 |
| 2 | 89 | 15 | 15 | 0 | ¥0 |
| 3 | 216 | 36 | 37 | +1 | +¥13,490 |
| 4 | 344 | 48 | 52 | +4 | +¥20,280 |
| 5 | 715 | 123 | 140 | +17 | +¥100,390 |
| 6 | 980 | 141 | 141 | 0 | -¥18,520 |

The observed improvement concentrates in races with exactly five active boats; races with all six active boats show no hit-count improvement and lower return. This may reflect the quality/coverage of the course-specific history rather than a causal “five boats” effect. Counts are descriptive and subgroup selection is not a pre-registered rule.

## Venue heterogeneity
Hit-count differences by venue:
- Positive: venue 7 (+7/104), 8 (+6/144), 15 (+5/132), 14 (+4/100), 9 (+3/79), 12 (+3/84), 3 (+2/120), 10 (+2/114), 18 (+1/132), 21 (+1/102), 23 (+1/108).
- Negative: venue 5 (-1/116), 6 (-1/72), 11 (-1/120), 22 (-1/143), 24 (-2/99), 20 (-3/84), 19 (-4/103).
- No hit-count change: venues 2, 13, 16, 17.

Venue 7's +7 hit lift corresponds to +¥63,200 simulated return; venue 8 has +6 hits but -¥20,240 return. This demonstrates why hit-rate and payout concentration must be evaluated separately. The sample is short and venue-specific counts are modest.

## Interpretation / next experiment
1. Do not deploy a hard venue, winning-lane, or active-boat-count gate based on these post-outcome splits.
2. Preserve the all-race raw course-ST candidate as the reference shadow; test any proposed eligibility gate only with a rule fixed before new races.
3. For the next forward test, predefine strata using only pre-race-known information: active-boat count, per-lane course-ST history sample size/reliability, and whether the prediction is changing the first-axis lane or only 2nd/3rd ordering.
4. Report exact-hit rate, ROI, capped-return ROI (to expose payout concentration), and candidate-only/baseline-only hits together.
5. Wait for an untouched chronological forward sample before considering any production change.

## External context
Public ST summaries also show that course context matters: nationwide averages differ by actual entry course, and the fastest ST alone does not guarantee a win. These aggregate references support treating ST as a context-dependent signal, not a standalone winner predictor. They do not validate this model's course-ST adjustment:
- [Kyotei Data Lab: ST and course averages](https://kyotei-data.com/guide/st/)
- [1MARK: venue and course ST variation](https://1markboat.jp/guide/stadium-start/)

## Status
Research-only. Production model unchanged.
