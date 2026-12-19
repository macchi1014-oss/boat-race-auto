# Course-ST robustness check: date, venue, and winning-lane exclusions (2026-12-20)

## Scope
- Source: `data/second_gen_course_st_reliability.csv`
- Pair each race's `baseline` and `course_st_raw` rows.
- Restrict to races with 3–5 available course-ST boats (585 races).
- Six-ticket set = `main_candidates` plus `backup_candidates`.
- Newly covered = winning combination appears only in course-ST ticket set; lost coverage = appears only in baseline ticket set.
- ROI assumes 600 yen stake per race and credits the published trifecta payout only when that ticket set contains the winning combination.
- Retrospective diagnostic only; no production change.

## Main robustness results

| Sample | Races | Baseline hits | Course-ST hits | Hit delta | Baseline ROI | Course-ST ROI |
|---|---:|---:|---:|---:|---:|---:|
| All 3–5 availability | 585 | 108 | 122 | +14 | 58.52% | 66.50% |
| Excluding 2026-11-29 | 529 | 97 | 107 | +10 | 60.09% | 68.40% |
| Excluding venues 15, 18, 23 | 487 | 92 | 98 | +6 | 61.08% | 66.96% |
| Excluding both 2026-11-29 and venues 15, 18, 23 | 459 | 88 | 94 | +6 | 63.59% | 70.28% |

The positive hit-count difference remains after removing the date with the largest concentration and after removing the three venues with the most added winning combinations. This weakens, but does not eliminate, the hypothesis that the aggregate effect is solely due to those concentrations.

## Ticket-set membership robustness

| Sample | Newly covered winners | Lost winner coverage | Net |
|---|---:|---:|---:|
| All 585 | 25 | 11 | +14 |
| Excluding 2026-11-29 | 17 | 7 | +10 |
| Excluding venues 15, 18, 23 | 14 | 8 | +6 |
| Excluding date and those venues | 13 | 7 | +6 |

## Winning first-lane split

| Actual winning first boat | Races | Baseline hits | Course-ST hits | Hit delta | Baseline ROI | Course-ST ROI | Newly covered / lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1号艇 | 352 | 73 | 81 | +8 | 29.67% | 34.87% | 15 / 7 |
| 2–6号艇 | 233 | 35 | 41 | +6 | 102.10% | 114.28% | 10 / 4 |

The observed net hit gain appears in both actual winning-lane groups, rather than only in races won by lane 1. However, these are retrospective strata defined by the actual result and are not a pre-race selection rule. The non-lane-1 ROI is especially sensitive to a small number of larger payouts.

## Axis diagnostic
- In the full 585-race group, baseline and course-ST first-axis top1 matched the actual winning first boat at 40.00% and 40.17%, respectively.
- After excluding 2026-11-29 and venues 15, 18, 23 together, the corresponding rates were 40.31% and 40.52%.
- This is only a very small axis-level difference. Most of the ticket hit improvement still appears to come from combination coverage rather than a meaningful first-axis improvement.

## Interpretation / decision
1. The net hit gain survives the specified concentration checks: +10 without 11/29, +6 without venues 15/18/23, and +6 after both exclusions.
2. The effect is not confined to races won by lane 1, but the result-based split must not be mistaken for a usable pre-race condition.
3. ROI remains below 100% in both full and exclusion samples. The comparison is not profitable under the assumed six-ticket 600-yen stake.
4. This dataset is retrospective and the subgroup checks were selected after inspecting the same sample. No p-value or causal claim is made; the repeated venue/date slices are not independent replications.
5. Keep course-ST research-only. Do not deploy or modify `main.py`. Next requirement: freeze the feature rule and evaluate on a new, later date block that was not used to select the condition. Track hit rate, ROI, first-axis accuracy, and added-vs-lost winning ticket membership separately.
