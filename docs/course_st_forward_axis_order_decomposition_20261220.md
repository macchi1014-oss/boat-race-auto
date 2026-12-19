# Course-ST forward shadow: axis vs. 2nd/3rd-place ordering decomposition (2026-12-20)

## Scope
- Source: `data/course_st_trend_combo_forward_v2_scored.csv`
- 391 settled races, 2026-12-17 through 2026-12-19.
- Six-ticket baseline compared with six-ticket shrunk course-ST set.
- Axis hit means at least one of the six tickets has the actual winning first-place lane as its first digit. Exact hit remains the full ordered trifecta.
- Research-only; no production change and no parameter tuning.

## First-axis coverage
- Baseline axis covered: 269/391 (68.80%).
- Course-ST axis covered: 282/391 (72.12%).
- Course-ST added first-axis coverage in 23 races; baseline-only first-axis coverage in 10; net +13 races (+3.32 percentage points).
- Across all 391, exact hits: baseline 50 (12.79%), course-ST 57 (14.58%).

## Exact-hit decomposition
Classify exact hits against whether the winning first-place lane was already represented in each six-ticket set:
- Axis covered by both models: 259 races. Baseline exact hits 50; course-ST exact hits 53.
- Axis covered by course-ST only: 23 races. Course-ST exact hits 4; baseline exact hits 0.
- Axis covered by baseline only: 10 races. Neither model exact-hit.
- Axis covered by neither: 99 races. Neither model exact-hit.

For the 18 course-ST-only exact hits:
- 14 races had the winning first-place lane already represented by BOTH models. This is a pure combination/order improvement within an already-covered axis.
- 4 races were newly covered by course-ST at first axis and also exact-hit.
For the 11 baseline-only exact hits:
- All 11 had the winning first-place lane represented by BOTH models. Course-ST did not lose any of these because of a changed first-place axis; it lost them through different second/third-place combinations.
- Thus within shared-axis races, course-ST gained 14 exact hits and lost 11, net +3.
- Newly covered first-axis races contributed 4 exact hits. Net exact-hit improvement = +3 + 4 = +7.

## Interpretation
1. The improvement is not predominantly a first-axis breakthrough. Axis coverage increased by 13 races, but only 4 of those new-axis races became exact hits.
2. Most of the incremental exact-hit gain came from changing the ordered second/third-place combinations while keeping the actual winner's first-place lane already covered: 14 gains vs. 11 losses.
3. This supports treating course-ST as an opponent-ordering feature first, with a smaller but real axis-coverage contribution in this sample.
4. The 10 baseline-only axis races did not exact-hit under either six-ticket set, so the lost axis coverage did not account for any exact-hit loss in this cohort.
5. This does not prove generalizable performance: only three dates, and previous return improvement was concentrated in one ¥52,050 hit. Keep the frozen shadow/forward test intact.

## Next test
- Continue the frozen forward shadow without changing weights.
- On a future untouched cohort, separately track (a) first-axis coverage, (b) exact trifecta conditional on shared-axis coverage, and (c) exact hits among newly axis-covered races.
- Do not select or retune a model using this same cohort.
