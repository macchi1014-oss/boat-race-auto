# Prospective cohort checkpoint — 2026-12-20

## Scope
Read-only checkpoint of the frozen prospective validation cohorts. No prediction, model, or production code was changed.

## Probability / hybrid cohort
- Prediction rows dated 2026-12-20: 168.
- Probability shadow rows dated 2026-12-20: 168.
- Paired rows with explicit baseline main/backup tickets, probability main/backup tickets, and both recorded before the race closing time: 168.
- Eligible dates: 2026-12-20 only (one date so far).
- Settled results among these eligible races: 0.
- Latest date present in `race_results.csv` at this checkpoint: 2026-12-19.
- All 168 prospective rows have `course_known_count=0`.
- All 168 predictions were generated at 2026-12-20 00:46:11; race closing times span 10:45 through 20:40.

No prospective hit rate, ROI, payout capture, or paired policy difference can yet be calculated. Do not use retrospective results to fill this cohort.

## Course-ST cohort
- `second_gen_course_st_reliability.csv` contains no rows dated 2026-12-20 or later.
- Latest date in that file at this checkpoint: 2026-12-19.
- Therefore the prospective course-ST protocol has no registered post-start rows visible in this artifact yet.

## Interpretation
The hybrid 5+1 rule remains frozen and is not approved for deployment. The prospective sample has started (168 paired eligible forecasts), but outcome evaluation is blocked by missing settlement rows. The current cohort also has no known course assignments, so it cannot yet test the course-known fallback branch. Exhibition inputs are absent in the 2026-12-20 prediction records (`exhibition_count=0`), so this cohort should be interpreted as an early-input test rather than a late pre-race refresh test.

## Next checkpoint
Re-run the same read-only join after settlement data for 2026-12-20 is appended. Keep the 300-race / 15-date minimum, exact frozen 5+1 construction, and no-tuning rule unchanged. Separately verify that course-ST prospective rows begin appearing after protocol registration; do not backfill older dates.
