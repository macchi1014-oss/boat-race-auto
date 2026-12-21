# Race-level pre-race feature matrix and exploratory diagnostic — 2026-12-22

## Deliverable
Created `data/race_level_pre_race_features_20261219_21.csv` on the research branch.
- 435 rows, 21 columns, all six boats represented per row.
- Dates: 2026-12-19 (133), 2026-12-20 (167), 2026-12-21 (135).
- Latest official snapshot per race selected by `captured_at`.
- Each boat joined to `second_gen_hierarchical_st_features.csv` by actual pre-race `course_number` / `feature_course`, not by lane number.
- All 435 rows have all-six ST, exhibition time, and course, plus all-six prior-date ST feature joins.
- Feature course source in this selected cohort is preserved per boat; the matrix includes lane-level ST, exhibition time, prior t5 ST mean/std, actual course order, F-flag count, snapshot timestamp, and race-level spreads/ranges.
- No result, payout, post-start ST, or later-day feature was used to construct the matrix.

## Exploratory outcome join
Only 117 of the 435 races had both a settled result and a matching `base_only` six-ticket row in the existing hierarchical comparison file. This is a partial overlap, not a representative sample of all 435 races.
On those 117 matched races, the existing baseline had 25 hits (21.37%), ¥29,550 return on ¥70,200 assumed stake, ROI 42.09%. This is a retrospective diagnostic only.

Quartile diagnostics (each group ~29–30 races; not a model selection or forward validation):
- Prior t5 ST-mean range, lowest to highest quartile: hit rates 34.48%, 31.03%, 17.24%, 3.33%; ROI 77.59%, 38.91%, 27.93%, 24.56%.
- Prior t5 ST-standard-deviation range: hit rates 41.38%, 20.69%, 6.90%, 16.67%; ROI 64.14%, 44.31%, 9.37%, 50.28%.
- Official exhibition ST range: hit rates 20.69%, 31.03%, 20.69%, 13.33%; ROI 39.83%, 53.16%, 35.40%, 40.06%.
- Exhibition time range: hit rates 17.24%, 17.24%, 24.14%, 26.67%; ROI 20.63%, 56.95%, 50.40%, 40.44%.

## Interpretation / decision
The prior-ST spread diagnostics show a potentially useful monotonic-looking pattern for the mean-range buckets, but the sample is only 117, the quartile cutpoints are retrospective, and the matched sample is incomplete. The standard-deviation pattern is non-monotonic. Exhibition ST/time spreads do not show a stable monotonic relationship. These are hypotheses, not validated rules.
No threshold was selected, no ticket policy changed, and no production logic changed. Do not report these retrospective ROI figures as evidence of improvement.
Next: preserve future daily snapshots and prediction rows so that the same feature matrix can be scored prospectively on a complete, genuinely future sample. Freeze any proposed condition before evaluating later dates. Require adequate sample size and stability across dates/venues, plus payout-concentration and drawdown checks.
