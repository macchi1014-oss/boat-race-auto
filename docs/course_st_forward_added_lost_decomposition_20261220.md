# Course-ST forward shadow: added/lost hit decomposition (2026-12-20)

## Scope
- Source: `data/course_st_trend_combo_forward_v2_scored.csv`
- Same settled sample: 391 races, 2026-12-17 through 2026-12-19.
- Compare the six-ticket baseline set (`baseline_main` + `baseline_backup`) with the six-ticket shrunk course-ST set (`course_st_main` + `course_st_backup`).
- Research-only; no production logic, ticket budget, or locked parameters changed.

## Decomposition
- Baseline: 50 hits / 391 (12.79%), return ¥142,250, stake ¥234,600, ROI 60.64%.
- Course-ST: 57 hits / 391 (14.58%), return ¥207,560, stake ¥234,600, ROI 88.47%.
- Course-ST-only hits: 18.
- Baseline-only hits: 11.
- Net hit gain: +7, not seven gross additions.
- Payout sum on the 18 course-ST-only hits: ¥84,810.
- Payout sum on the 11 baseline-only hits: ¥19,500.
- Net return difference: +¥65,310.

## What changed
- Of the 18 course-ST-only hits, winning first lane: lane 1 = 11, lane 2 = 4, lane 3 = 1, lane 4 = 2, lanes 5-6 = 0.
- Of the 11 baseline-only hits, winning first lane: lane 1 = 6, lane 3 = 1, lane 4 = 3, lane 5 = 1.
- The course-ST-only set contains one major payout: 2026-12-17, venue 6 R12, 4-1-3, ¥52,050. The other 17 added hits total ¥32,760.
- All 11 baseline-only payouts were below ¥5,000.
- Added hits by date: Dec 17 = 2, Dec 18 = 10, Dec 19 = 6. Lost hits: Dec 17 = 4, Dec 18 = 5, Dec 19 = 2.

## Interpretation and limits
- This is not simply seven extra ordinary hits: it replaces 11 baseline hits with 18 different hits, and the added group includes one ¥52,050 return.
- The result is encouraging for both hit rate and return in this short paired shadow cohort, but the return advantage is payout-concentrated in one race.
- It does not yet establish a repeatable longshot capture effect: no added hit had lane 5 or 6 as the winner; only two added winners were lane 4.
- The cohort covers only three dates and 391 settled races. Keep the feature shadow-only and continue the frozen prospective test. Do not tune based on this decomposition.
- The next useful audit is to separate whether the ST feature improved second/third-place ordering versus axis selection, then check the added/lost results on future dates without changing the policy.

