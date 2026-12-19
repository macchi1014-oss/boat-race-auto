# Course-ST availability-stratified validation (2026-12-20)

## Scope and safeguards

- Research-only retrospective comparison using `data/second_gen_course_st_reliability.csv`.
- 1,983 unique races, 2026-11-25 through 2026-12-19.
- Compared `baseline` with `course_st_raw`; identical race outcomes and payouts were used for both.
- 600 yen assumed stake per race (six tickets x 100 yen).
- Availability strata are based on `feature_available_boats` on the `course_st_raw` row.
- This is a diagnostic stratification of the existing sample, not an untouched prospective holdout. Do not deploy from these results alone.

## Results by available course-ST boats

| Available boats | Races | Baseline hit rate | Course-ST hit rate | Baseline ROI | Course-ST ROI |
|---|---:|---:|---:|---:|---:|
| 0 | 580 | 19.83% | 19.83% | 115.78% | 115.78% |
| 1-2 | 437 | 16.70% | 16.70% | 65.73% | 65.73% |
| 3-5 | 585 | 18.46% | 20.85% | 58.52% | 66.50% |
| 6 | 381 | 19.69% | 19.69% | 56.54% | 53.04% |
| All | 1,983 | 18.71% | 19.42% | 76.48% | 78.16% |

Only the 3-5 boat stratum showed a meaningful aggregate ticket change and improvement in this sample. The 0 and 1-2 strata had no active course-ST information and predictions remained unchanged. The six-boat stratum did not improve ticket hit rate and ROI declined.

## Chronological split inside availability strata

Split date: 2026-12-07 (dates through this date treated as earlier; later dates after it).

| Available boats | Period | Races | Baseline hits | Course-ST hits | Baseline ROI | Course-ST ROI |
|---|---|---:|---:|---:|---:|---:|
| 3-5 | Earlier | 328 | 62 | 69 | 61.41% | 70.67% |
| 3-5 | Later | 257 | 46 | 53 | 54.83% | 61.17% |
| 6 | Earlier | 126 | 24 | 30 | 61.26% | 61.73% |
| 6 | Later | 255 | 51 | 45 | 54.22% | 48.75% |

The 3-5 group retained a positive hit-count difference in both halves, but the six-boat group reversed and deteriorated in the later period. This argues against a simple rule that more complete ST data should receive more weight.

## First-axis and high-payout diagnostic

- In the 3-5 group, first-axis accuracy was 36.59% baseline vs 39.02% course-ST in the earlier split, but 44.36% vs 41.63% in the later split. The axis effect is therefore not stable.
- High-payout races (payout >= 10,000 yen; n=326): first-axis accuracy moved from 17.18% to 16.26%; winner-in-top-four moved from 70.25% to 72.39%; six-ticket hit rate moved from 4.60% to 4.29%.
- Course-ST may have helped some second/third-place combinations in the 3-5 stratum, but it did not solve the high-payout first-axis miss problem.

## Decision

1. Do not change the production model.
2. Do not apply course-ST as a universal additive score.
3. Keep 3-5-boat availability as a research-only candidate condition, not a live rule.
4. Investigate why the 3-5 group benefits while the six-boat group does not; check per-lane coverage, missingness mechanism, race-date/venue concentration, and whether the signal affects only second/third selections.
5. Require a fresh forward-only date block before any deployment decision. Preserve missing ST as unknown, never as a negative performance signal.
