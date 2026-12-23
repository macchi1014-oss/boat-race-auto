# Course-ST sample-availability gate audit — 2026-12-23

Research-only. No production prediction logic changed.

## Question

Does the course-specific ST speed correction behave differently depending on how many of the six racers have at least three prior valid ST observations for their expected course?

In `course_st_band_shadow.py`, `active_boats` is exactly the count of racers with at least three prior valid course-specific ST observations (enough to calculate sample SD). It is not the number of physical boats entered.

## Source and method

- Source: `data/course_st_band_live_shadow_evaluation.csv`, branch `research/multi-team-pilot`.
- 1,259 paired races, 2026-12-13 through 2026-12-21.
- Same six-ticket budget (3 main + 3 backup, ¥100 each).
- Compared baseline tickets with existing course-ST speed-correction tickets.
- Exploratory gate: use course-ST speed correction only when `active_boats` is 3 or 4; otherwise retain baseline tickets.
- The gate was selected after inspecting the full sample. The later-date split below is a diagnostic, **not** a clean holdout, because the gate threshold was informed by the complete period.

## Stratified results

| Prior-history coverage | Races | Baseline hits / ROI | Course-ST hits / ROI |
|---|---:|---:|---:|
| 0 | 118 | 12 / 45.88% | 12 / 45.88% |
| 1 | 295 | 44 / 75.91% | 44 / 75.91% |
| 2 | 322 | 59 / 94.33% | 59 / 94.33% |
| 3 | 301 | 46 / 38.62% | 48 / 45.69% |
| 4 | 147 | 19 / 23.13% | 26 / 38.79% |
| 5 | 65 | 9 / 166.64% | 6 / 59.64% |
| 6 | 11 | 1 / 7.58% | 2 / 136.52% |

The course-ST correction's largest positive differences occur at coverage counts 3 and 4. At 5, the baseline's ROI is dominated by a small sample and is much higher; count 6 is only 11 races and is not interpretable.

## Fixed exploratory gate: apply only at coverage 3 or 4

| Period | Strategy | Races | Hits | Hit rate | ROI | Net |
|---|---|---:|---:|---:|---:|---:|
| All dates | Baseline | 1,259 | 190 | 15.09% | 66.82% | -¥250,670 |
| All dates | Gate | 1,259 | 199 | 15.81% | 70.33% | -¥224,100 |
| Dec 13–18 | Baseline | 1,007 | 152 | 15.09% | 70.54% | -¥177,990 |
| Dec 13–18 | Gate | 1,007 | 158 | 15.69% | 74.53% | -¥153,900 |
| Dec 19–21* | Baseline | 252 | 38 | 15.08% | 51.93% | -¥72,680 |
| Dec 19–21* | Gate | 252 | 41 | 16.27% | 53.57% | -¥70,200 |

*Post-hoc diagnostic split, not an untouched holdout.

In the later three dates, the gate improved on Dec 20 and 21 but was slightly worse on Dec 19. All periods remain loss-making. Overall gain versus baseline is +9 hits, +3.51 ROI points, and +¥26,570.

## Interpretation

- This supports a specific hypothesis: the ST correction may be most useful when enough course-specific history exists to rank some racers, but not so much that the baseline is already highly informative or the correction becomes noisy.
- It does **not** prove the 3–4 threshold is optimal. The subgroup comparison is post-hoc and the samples are modest.
- The correction does not solve the overall negative ROI.
- The `active_boats` gate is a data-availability condition, not a prediction of race dynamics.

## Decision

**Research candidate only; do not adopt in production.**

Freeze the 3–4 gate now and collect a new prospective shadow sample without changing its threshold or ST weighting. Require at least 300 new paired races over at least 10 settled dates, compare against the same baseline, and report hit rate, ROI, daily consistency, paired-only hits, and return concentration. Reconsider only if the new sample independently confirms the direction and the ROI deficit materially narrows.
