# Course-ST multiplier replay: holdout contamination and next test (2026-12-20)

## Decision
Research-only. Do not adopt any multiplier or active-boat gate in production. The existing multiplier replay is useful for generating hypotheses, but its chronological final-30%-of-dates section is not an untouched confirmatory holdout because the script reports every family and every multiplier on that same segment and the analyst can inspect/select among them.

## Data and policy
- Source: `data/course_st_live_shadow_evaluation.csv`; 715 settled races from 2026-12-15 through 2026-12-19.
- 3 earlier dates / 2 later dates in the replay's 70/30 date split.
- Six tickets x ¥100 per race; all comparisons use the same race cohort within each subgroup.
- `active_boats=5` means five boats had usable course-specific ST estimates in the saved pre-race score row; it is a pre-race-known coverage condition, not the number of boats that later performed well.
- Multiplier grid: 0, 0.5, 0.75, 1.0, 1.25. Families: raw, profile_raw, shrunk, profile_shrunk.

## Full 715-race replay
For raw ST points and five active boats (228 races):
- Multiplier 0.75: 37 hits (16.23%), ROI 73.44%.
- Multiplier 1.00: 36 hits (15.79%), ROI 68.68%.
- Multiplier 1.25: 39 hits (17.11%), ROI 91.29%.

For shrunk ST points, five active boats:
- Multiplier 0.50: 42/228 hits (18.42%), ROI 79.75%.
- Multiplier 1.25: 42/228 hits (18.42%), ROI 89.84%.

None is profitable over the full 228-race subgroup. The raw 1.25 variant is a plausible candidate for a forward test on hit rate, not a selected production setting.

## Chronological final-30%-date segment (75 five-active races)
This segment is exploratory because the same script evaluated the full grid on it:
- Raw x1.25: 15/75 hits (20.00%), ROI 170.69%; ROI excluding the two highest payouts 83.88%.
- Shrunk x1.25: 16/75 hits (21.33%), ROI 181.27%; ROI excluding the two highest payouts 94.75%.
- Profile-shrunk x1.25: 17/75 hits (22.67%), ROI 182.44%; ROI excluding the two highest payouts 95.96%.
- Raw x0.75: 15/75 hits (20.00%), ROI 139.16%; ROI excluding the two highest payouts 51.48%.

The apparent ROI advantage is strongly payout-sensitive. Even the best of these is below break-even after removing only the two largest payouts. The 75-race subset is small, and the multiple variants create selection risk.

## Methodological correction
The replay's `chronological_holdout` label should be read as a chronological slice, not a truly untouched holdout. Because every candidate is scored on that slice and results are then inspected, choosing x1.25 after seeing it invalidates that slice for confirmation. Do not report the best grid result as an independent validation.

## Recommended next step
Freeze one candidate before collecting any new outcomes:
- Eligibility: exactly five usable course-specific ST estimates in the pre-race saved row.
- Feature family: raw course-ST rank points (no profile adjustment).
- Multiplier: 1.25.
- Tickets: same six-ticket construction and existing baseline scoring; no ticket-count changes.
- Comparator: contemporaneous baseline predictions on the exact same races.
- Prospective target: at least 300 eligible paired races and at least 15 settled dates; no tuning during collection.
- Metrics: hit rate, ROI, profit, ROI excluding top one and top two payouts, candidate-only hits, baseline-only hits, and date-by-date stability.

This is a new hypothesis, not a claim of a profitable strategy. If a forward test is created, it must write a separate append-only research ledger and remain independent of production logic. Do not alter the existing fixed-axis lock or the 9R/12R exploratory finding while this test is running.

## External context
Recent public aggregate analyses also show meaningful course/venue differences in ST and weak correspondence between exhibition ST and actual ST. This supports contextualizing ST rather than treating one raw ST number as universally comparable; it does not validate the multiplier or five-active rule:
- https://1markboat.jp/guide/stadium-start/
- https://kyoteilog.com/kiji/i75/
- https://note.com/kyotei_datalab/n/n3bc0f2b11980
