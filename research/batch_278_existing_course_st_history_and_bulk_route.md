# Batch278: existing actual-course ST history audit and bulk-source route

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: research only; no production/model changes.

## Objective
Reassess the course-conditioned ST feature after discovering that the research branch already stores racer-level completed-race history. Determine whether the missing piece is data acquisition, aggregation, or leakage-safe as-of feature generation.

## 1. Existing local data already contains the core fields
Inspected `racer_history_collector.py`, `racer_history.py`, `data/racer_history.csv`, and `data/racer_profiles.csv` on `research/multi-team-pilot`.

`racer_history.csv` stores, per racer and race:
- race date, venue, race number, entry/boat number, racer registration number;
- actual `course_number` from the result record;
- `result_start_timing` from the result record;
- finish position and decision method;
- pre-race snapshot fields separately, including snapshot timestamp and preview ST/exhibition fields.

The current profile builder already groups by racer × venue × actual course and racer × ALL × actual course, and calculates mean result ST plus population standard deviation. So the data schema and a basic descriptive aggregation are already implemented. The missing capability is not a brand-new API schema.

## 2. Measured current dataset coverage
Parsed the committed `data/racer_history.csv` directly from the research branch.

- 25,842 data rows (excluding header/blank tail)
- 1,553 distinct racer registration numbers
- 28 distinct race dates, 2026-11-24 through 2026-12-21
- 25,839/25,842 rows have actual course 1–6
- 25,689 rows have valid numeric result ST in [0,1]
- 8,622 distinct racer × actual-course pairs
- median only 3 observations per racer-course pair; 75th percentile 4; 90th percentile 5
- pair sample counts: 1 observation 1,357 pairs; 2–3 observations 4,548; 4–5 observations 2,232; 6–10 observations 452; 11+ observations only 33

This is enough to prove that the joinable fields exist and that a recent ST feature can be calculated, but the 28-day sample is far too sparse for unshrunk racer-course estimates. A 30-day mean/stddev for each racer-course will be noisy.

## 3. Leakage risk in the existing profile file
`racer_history.py` currently builds profiles by grouping all rows in the local history file. It does not build a separate as-of profile for each target race. Therefore the resulting `racer_profiles.csv` is a current descriptive snapshot, not a safe historical feature table for replaying past predictions.

For a prediction-time feature, every target row must use only result rows strictly earlier than its prediction timestamp. Safest first implementation:
- conservative date cutoff: history date < target race date;
- later, if result timestamps and race ordering are trustworthy, allow only races completed before the target prediction timestamp;
- compute rolling windows (e.g. 90/180 days) and career-to-date fallback separately;
- store counts, recency, mean, median, spread, fast-ST rate and top-start rate;
- shrink racer-course estimates toward course population / racer-wide priors, with strength driven by sample count;
- never use current `racer_profiles.csv` to reconstruct old predictions.

## 4. Better bulk historical acquisition route
The official BOAT RACE download page lists daily all-venue competition-result downloads and daily program downloads, in addition to half-year racer-term statistics:
https://www.boatrace.jp/owpc/pc/extra/data/download.html

The provider's data documentation says its source competition-result files contain finish, decision method, start timing, exhibition time, race time, payout, popularity and weather; the provider's racer history page displays actual course and ST together. The provider documents one CSV per racer but recommends only a few API fetches per day, so fetching thousands of racer CSVs is not a sensible bulk route.

Community technical references describe the official daily K archive pattern as `https://www1.mbrace.or.jp/od2/K/YYYYMM/kYYMMDD.lzh`, with LZH-compressed Shift-JIS fixed-width text; some parsing examples identify the actual entry course field in each racer result record. This pattern is corroborating technical evidence, not a substitute for testing one official archive file and validating its exact layout.

Preferred acquisition order:
1. Test one official daily K archive for a recent date using a normal network-capable runner.
2. Inspect LZH decompression, character encoding, BGN/END blocks, record boundaries, and exact fields.
3. Confirm actual entry course, racer registration number, ST, date, venue, race, boat, and result against 2–3 official published race results and current local history rows.
4. If validated, cache daily K files and parse once per day; avoid per-racer API fan-out.
5. Extend the historical window only as far back as parser compatibility and source integrity are proven.

## 5. Prediction-side experiment design
Do not immediately add features to the frozen PL model. Build a shadow feature set first:
- `racer_course_st_mean_90d`
- `racer_course_st_std_90d`
- `racer_course_fast_start_rate_90d` (threshold defined before evaluation)
- `racer_course_st_median_90d`
- `racer_course_sample_count_90d`
- analogous racer-wide fallback features

Use shrinkage / reliability weighting rather than treating 1–3 starts as a stable estimate. The first ablation should compare current PL baseline against baseline + only the shrunk mean and spread; add fast-start frequency only if the first pair demonstrates a signal.

Validation sequence:
1. Verify as-of feature generation on a hand-audited sample with no same-day/future rows.
2. Chronological train/validation/test; do not randomly split rows from the same racer or date across folds.
3. Measure 1st-place Brier/log loss and rank quality first, then 6-ticket hit rate, then ROI.
4. Report date-clustered uncertainty and sample-size coverage; separate full-coverage from missing/thin-data races.
5. Keep all changes shadow-only until out-of-time validation demonstrates repeatable lift.

## Decision
The course-specific ST feature is now an existing-data extension, not a speculative new source integration. The immediate priority is to fix as-of aggregation and improve the historical window. The official daily K archive is the preferred route for bulk expansion, but its parser must be verified on one real file before implementation. No frozen model parameters, candidate policy, production workflow, or live predictions changed.

## Sources
- Official BOAT RACE download page: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Provider data/API documentation: https://boatrace-db.jp/about/data/
- Provider racer-history example: https://boatrace-db.jp/racer/results/regno/4503/year/2026/
- Community description of daily K archive naming and format: https://qiita.com/tosikazu-s/items/e443a58a8e3725269e99
- Community parsing example identifying actual entry course in K result rows: https://qiita.com/teruqii/items/14bdffe71cff061e55
