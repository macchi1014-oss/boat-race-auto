# Course-ST band shadow: late-race 9/12 exploratory finding (2026-12-20)

## Scope and safety
- Research-only retrospective analysis of `data/course_st_band_live_shadow_evaluation.csv`.
- 1,084 paired settled races overall; history through 2026-12-19.
- No live prediction logic or ticket selection changed.
- The 9/12 split was inspected after looking at aggregate results. Treat it as exploratory, not a confirmatory result.

## Main comparison
For all late races (R9-R12), 373 paired races:
- Baseline: 55/373 hits (14.75%), return ¥145,340, ROI 64.94%.
- Existing late 9-12 band variant: 57/373 hits (15.28%), return ¥157,580, ROI 70.41%.
- Exploratory 9-and-12-only band variant: 59/373 hits (15.82%), return ¥159,420, ROI 71.23%.
- Even the best variant remains below break-even. The ROI increase is not evidence of profitability.

## Where the 9/12-only result came from
The band correction was actually applied in only 44 of the 373 R9-R12 races:
- R9 applied subset: 21 races; baseline 5 hits / ¥7,040 return; corrected 6 hits / ¥16,840 return.
- R12 applied subset: 23 races; baseline 0 hits / ¥0 return; corrected 3 hits / ¥4,280 return.
- Combined applied subset: baseline 5/44 hits and ¥7,040 return; corrected 9/44 hits and ¥21,120 return.
- Combined applied-subset ROI: baseline 26.67%; corrected 80.00% (six tickets x ¥100 per race).

The apparent gain is concentrated in a small selected subset and particularly in R12's 23 cases. This is highly vulnerable to sampling noise and selection bias. R10's corresponding all-race hit count declined (14 to 12), while R11 did not change (15 to 15), which is why the broad R9-R12 gate dilutes the effect.

## Interpretation
1. The current evidence does not justify enabling this correction in live predictions.
2. The R9/R12 pattern is a candidate hypothesis only. Do not repeatedly adjust the band or race-number gate against this same retrospective sample.
3. If tested prospectively, freeze the exact rule before collecting outcomes: only R9 and R12; retain the existing fixed raw-SD band [0.04, 0.06), at least three observed course-ST SD estimates, and the existing prior-start eligibility requirement. Compare against the contemporaneous baseline on identical races.
4. Report hit rate, ROI, profit, capped-return ROI, candidate-only hits, baseline-only hits, and date-by-date consistency. Require a new untouched chronological sample; do not deploy based on the current 44 applied races.
5. Continue to retain the broad all-race and R9-R12 shadow results as controls.

## External context
Public summaries of large race samples support treating ST as course- and venue-dependent, and caution that fastest ST alone does not determine the winner. They do not validate a race-number 9/12 effect:
- 1MARK, all 24 venues / 56,160 races: https://1markboat.jp/guide/stadium-start/
- BOAT RACE official beginner guide to prediction factors: https://boatrace.jp/extent/common/en/howto/how-to-make-predictions/

## Decision
**Exploratory candidate only — no production adoption.** Keep the existing prospective lock unchanged. If a dedicated R9/R12 forward test is later added, register this exact rule once and leave it frozen through the holdout.
