# Batch 298 — Course-ST 9/12R Locked Forward Holdout Protocol

## Decision
**HOLD / prospective validation only. No production adoption.**

The existing research-only course-ST variability shadow already records a distinct candidate, `course_speed_band_late_9_12_min3`. This report freezes that candidate for a clean forward holdout; it does not change the live predictor or the shadow implementation.

## Frozen candidate
Apply the existing course-ST speed-correction tickets **only in races 9 and 12**, and only when all of the existing gates pass:

- Mean raw racer/course ST sample SD is in the fixed interval `0.04 <= SD < 0.06`.
- At least three observed racer/course SD estimates are present.
- Every observed racer/course estimate has at least three prior starts.
- History is restricted to prior calendar dates; the candidate is created before the race deadline.
- Otherwise retain the baseline six tickets unchanged.

No threshold, race-number, minimum-history, ticket-count, or weight tuning is allowed during the holdout.

## Retrospective discovery sample (not confirmatory)
The current shadow/evaluation artifact contains 1,511 captured rows and 1,507 settled paired races, through 2026-12-27. In races 9 and 12 combined (287 races):

| Measure | Baseline | Frozen 9/12 candidate |
|---|---:|---:|
| Hits | 40 | 47 |
| Hit rate | 13.94% | 16.38% |
| Return | ¥121,800 | ¥139,230 |
| Stake | ¥172,200 | ¥172,200 |
| ROI | 70.73% | 80.85% |
| Profit/loss | -¥50,400 | -¥32,970 |

The apparent improvement is +7 hits, +¥17,430 return, and +10.12 percentage points ROI. Both policies remain loss-making. Because the 9/12 restriction was selected after examining this same historical window, these figures are exploratory and must not be treated as unbiased confirmation.

## Forward holdout
- Start: first eligible race dated **2026-12-28 or later**.
- Use only newly captured pre-deadline shadow rows after the lock.
- Compare candidate and baseline on exactly the same settled race keys.
- Target: at least **300 paired settled races across 15 distinct dates**.
- Report hit rate, ROI, profit/loss, paired hit delta, daily consistency, venue concentration, and payout-cap sensitivity (cap each winning return at ¥10,000).
- Also report the applied-only subset separately; do not confuse it with the full 9/12R cohort.
- No interim threshold changes. If the target is not reached, continue collecting; if results are mixed or ROI remains below 100%, HOLD.

## Integrity checks
The existing implementation uses a strict pre-deadline capture guard and prior-calendar-date-only racer/course history. The candidate is a research-only column in `data/course_st_band_live_shadow.csv`; production predictions are unchanged.

## Source artifacts
- `course_st_band_shadow.py` (main branch): frozen interval, prior-history gate, race 9/12 selector.
- `data/course_st_band_live_shadow.csv` (main branch): 1,511 prospective captures through 2026-12-27.
- `data/course_st_band_live_shadow_evaluation.json` (main branch): paired evaluation and race-number breakdown.

## Next action
Wait for post-lock races dated 2026-12-28 onward to settle, then evaluate without retuning. No live-code change is authorized by this report.
