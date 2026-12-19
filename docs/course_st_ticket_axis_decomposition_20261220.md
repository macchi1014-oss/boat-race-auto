# Course-ST paired ticket-change decomposition (2026-12-20)

## Scope
Research-only paired analysis of `data/second_gen_course_st_reliability.csv`, restricted to 585 races with 3-5 available course-ST records. Compared `baseline` vs `course_st_raw`. The first-axis field is `top1_candidate`. Six-ticket hit and ROI use 600 yen stake per race. This is retrospective and not an untouched forward holdout.

## Decomposition by whether first-axis candidate changed

| First-axis candidate | Races | Baseline hits | Course-ST hits | Baseline ROI | Course-ST ROI |
|---|---:|---:|---:|---:|---:|
| Same | 510 | 95 (18.63%) | 107 (20.98%) | 58.39% | 68.43% |
| Changed | 75 | 13 (17.33%) | 15 (20.00%) | 59.40% | 53.36% |

In the same-axis group, 20 races changed from miss to hit and 8 changed from hit to miss (net +12). First-axis accuracy was exactly unchanged at 41.76%. Thus the gain in this group is attributable to ticket combinations around an unchanged axis, not improved winner-axis identification.

In the changed-axis group, 5 races changed from miss to hit and 3 from hit to miss (net +2). First-axis accuracy moved only from 28.00% to 29.33%, while ROI declined from 59.40% to 53.36%. This is not evidence that changing the first axis is a reliable benefit.

## Interpretation

- Most of the observed overall improvement in the 3-5 availability stratum comes from second/third-position ticket construction around an unchanged first-axis candidate.
- This result does not address the main high-payout failure mode, where the selected first-axis candidate is often wrong.
- Keep course-ST use research-only and do not change `main.py`.
- Next: compare exactly which second/third combinations are added/removed, and test whether the gain survives on a future frozen date block. Track high-payout axis misses separately from ordinary combination hits.
