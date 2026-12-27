# Batch279: actual-course ST experiment re-audit and target-course leakage proxy

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: research audit only; no production/model changes.

## Objective
Re-audit the existing second-generation racer × course ST results, quantify paired uncertainty, and check whether the target race's course value was genuinely available pre-race rather than inferred from the boat lane.

## 1. Existing paired result: raw course ST
Source: main-branch `data/second_gen_course_st_reliability.csv`, 2,313 races, 33 calendar dates (2026-11-25 through 2026-12-27), seven policies per race.

Baseline six-ticket simulation:
- 436/2,313 hits (18.85%)
- return ¥1,016,730 / stake ¥1,387,800
- ROI 73.26%, profit -¥371,070

Raw course-ST six-ticket simulation:
- 459/2,313 hits (19.84%)
- return ¥1,083,980 / stake ¥1,387,800
- ROI 78.11%, profit -¥303,820

Paired ticket outcomes:
- both hit: 396
- raw course-ST only: 63
- baseline only: 40
- neither: 1,814
- net +23 hits (+0.99 percentage points)
- net +¥67,250 return (+4.85 ROI percentage points)

The feature changed at least three boats' ranking values in 1,296/2,313 races (56.03%). The hit-rate uplift is promising but modest.

## 2. Date-cluster uncertainty and payout concentration
A 20,000-replicate paired bootstrap resampling calendar dates (33 clusters; seed 20261227) gives:
- hit-rate delta 95% interval: +0.04 to +2.00 percentage points
- ROI delta 95% interval: -1.39 to +14.67 percentage points

The hit-rate interval is only narrowly above zero; the ROI interval crosses zero. This does not establish a robust ROI improvement.

One date, 2026-12-24, contributed +¥51,840 of the total +¥67,250 return delta (about 77%). Excluding that date:
- baseline: 432/2,272 hits (19.01%), ROI 74.23%, profit -¥351,260
- raw course-ST: 452/2,272 hits (19.89%), ROI 75.36%, profit -¥335,850
- delta: +20 hits (+0.88pp), +1.13 ROI points, +¥15,410 profit improvement

Thus the hit-rate uplift is not entirely a single-day artifact, but most of the ROI uplift is concentrated in one date's payout distribution.

## 3. Important target-course input issue: lane fallback
The existing `second_gen_course_st_reliability.py` builds the target course with:
`snapshot_course_number or lane`.
That silently substitutes the boat's lane when the pre-race snapshot course is missing. This is not a valid guarantee of actual entry course, because entry changes can make lane and course differ.

Cross-check against main-branch `data/racer_history.csv`, restricted to the same 2,313 races:
- 13,878 boat rows (six boats per race)
- only 22,895 of the full 31,602-row history file have a valid pre-race snapshot course overall
- within the 2,313 target races, only 1,029 races have all six snapshot courses known
- only 1,043 races have at least three snapshot courses known
- mean valid snapshot-course coverage: 2.70 boats/race
- 7,634/13,878 target boat rows have no valid snapshot course

The raw-ST experiment reports the feature active in 1,296 races, more than the 1,043 races with at least three genuinely known pre-race courses. This is consistent with the lane fallback activating the feature in races where the pre-race course evidence is insufficient. It does not prove every one of those additional activations is wrong, but it is a material validity risk.

A separate existing historical course-ST script already has the safer behavior: unknown preview course remains missing and is never replaced by lane. The reliability experiment should be rerun with that strict rule before its effect is trusted.

## 4. Adaptive gate result is not yet conclusive
The expanding-window `segment_min25` policy selects raw course-ST only for race segments where earlier dates showed at least one extra hit and higher return:
- 1,527 test races over 28 dates
- baseline: 286 hits (18.73%), ROI 57.82%
- selected policy: 301 hits (19.71%), ROI 63.39%
- net +15 hits, +5.57 ROI points, but still loss-making

A 20,000-replicate date-cluster paired bootstrap gives:
- hit-rate delta 95% interval: -0.08 to +2.22pp
- ROI delta 95% interval: -4.32 to +20.74pp

Both intervals include zero. Treat as exploratory, not proof of a stable gate.

## 5. Related but distinct forward experiment
The official exhibition-ST-rank bonus experiment used 448 strict paired forward races:
- baseline: 85 hits (18.97%), ROI 54.01%
- candidate: 84 hits (18.75%), ROI 53.21%
- 50 ticket sets changed; zero hit-status gains and one loss

This is a different signal from historical racer × actual-course ST, so it does not refute the latter. It does show that not every ST-derived adjustment improves the live shadow.

## Decision
- Keep racer × actual-course ST as a research candidate because the paired hit uplift persists after removing the high-payout date.
- Do not adopt the raw feature yet. The lane fallback in the current reliability experiment must be removed and the same race cohort rerun with unknown pre-race course treated as missing.
- Report coverage separately: all-six known, at-least-three known, and insufficient-course cases. Compare on identical race IDs and use date-cluster bootstrap.
- Keep frozen PL parameters, production scoring, ticket selection, stake, and schedules unchanged.

## Relevant source files
- `second_gen_course_st_reliability.py`
- `second_gen_course_st_policy_selection.py`
- `second_gen_course_st_early_rolling_gate.py`
- `historical_course_st_window_shadow.py`
- `data/second_gen_course_st_reliability.csv`
- `data/second_gen_course_st_reliability.json`
- `data/second_gen_course_st_policy_selection.json`
- `data/official_exhibition_actual_course_st_forward_audit.json`
