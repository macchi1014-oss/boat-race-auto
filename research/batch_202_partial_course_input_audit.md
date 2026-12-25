# Batch 202 — Partial-course input failure audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: existing paired PL shadow predictions/results; diagnostic only.

## Data freshness
- Re-fetched `data/predictions_probability_shadow.csv` and `data/results_probability_shadow.csv`.
- Forecasts still end on 2026-12-22; settled results still end on 2026-12-21.
- 2,784 PL forecast rows, 2,638 settled result rows; 2,638 exact date/venue/race joins.
- No new forward cohort is available. No prospective hit-rate or ROI gain is claimed.

## Main diagnostic: course-known count
For each settled race, a six-ticket hit means either the main or backup six-ticket set contained the winning combination. ROI uses recorded total return divided by the fixed ¥600 stake.

| Known courses | Races | Six-ticket hits | Hit rate | Mean stored six-ticket probability | ROI |
|---|---:|---:|---:|---:|---:|
| 6 of 6 | 1,939 | 620 | 31.98% | 32.23% | 70.60% |
| 0 of 6 | 407 | 114 | 28.01% | 25.57% | 66.51% |
| 1–5 of 6 | 292 | 20 | 6.85% | 50.11% | 33.50% |

The partial-input group is not merely a slightly weaker segment: its observed six-ticket hit rate is far below the stored probability estimate. In the 239 partial-input rows still evaluated as raw PL, the mean stored six-ticket probability is 61.22%, against 17 hits / 7.11% observed hit rate and 38.26% ROI. This is a severe calibration / ranking failure signal. It is not evidence that the true event probability is exactly 7.11%; the sample is a selected, historically observed subgroup.

## Existing fallback state
- The current research-branch `main.py` contains a shadow-only fallback for `0 < course_known_count < 6`: use the rank-points baseline tickets, clear the PL probability fields, and label the selection `rank_points_v1_partial_course`.
- In the 2,638 settled rows, 53 partial-input rows are recorded as `pairwise_plackett_luce_2025_v1_partial_course_fallback_base`; the other 239 partial rows are raw PL.
- Cross-check against `data/predictions.csv`: all 53 fallback rows with baseline candidates available have selected main/backup tickets exactly matching the stored baseline main/backup tickets (53/53).
- The 53 fallback rows themselves show 3/53 hits (5.66%) and 12.04% ROI. This is a small, time-confounded, non-paired subset; it does not establish that fallback improves outcomes versus raw PL.
- Therefore retain the fallback only as a research-branch guard against a demonstrated raw-PL failure mode. Do not claim it improves hit rate or ROI, and do not promote it to production on this evidence.

## Interpretation and next test
1. Treat partial course availability (1–5 of 6) as a distinct input-quality regime, not as equivalent to complete or wholly unknown course data.
2. Keep PL probability outputs blank / unavailable in the fallback regime; do not use their raw probability or confidence values for ticket confidence.
3. The next valid comparison is a prospective, same-race paired replay: preserve raw PL outputs and baseline outputs separately for each 1–5-known race, then compare both against the same settled result and ¥600 stake. Include course-known mask and capture timing to identify which missing lane patterns drive the failure.
4. Keep 0-known and 6-known regimes separate; this audit does not justify changing either.
5. Production branch, live ticket selection, scheduled collector and user-facing stats remain untouched.

## Decision
**HOLD / keep research-only fallback.** Strong evidence of raw-PL failure under partial course inputs; insufficient evidence that the fallback is a net improvement. No production adoption.
