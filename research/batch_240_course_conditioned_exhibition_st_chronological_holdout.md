# Batch 240: Chronological holdout test of course-conditioned exhibition/ST interaction

## Objective
Test whether the course × exhibition-time-rank × exhibition-ST-rank interaction carries incremental predictive information beyond course-only and global-category baselines. This is a descriptive first-pass research test, not a six-ticket ROI test.

## Frozen source and split
- Source: `data/official_beforeinfo_asof_audit.json` on `main`
- Source blob SHA: `bf2b87816f249f2a299906450a84e34e0235b9d7`
- Race-level rows with complete six-lane rank maps: 713
- Training dates: 2026-12-04 through 2026-12-19 (16 dates)
- Test dates held out chronologically: 2026-12-20 through 2026-12-26 (7 dates)
- Train/test races: 455 / 258
- Target: winning first-place lane.
- Each lane assigned one of four groups: both time/ST rank ≤2; time-only ≤2; ST-only ≤2; neither.
- Probability estimate uses training-only empirical rates with shrinkage; test outcomes are never used to fit group rates.
- Race probabilities are normalized across six lanes.

## Test results
| Model | Test top-1 lane accuracy | Multiclass Brier / race | Log loss / race |
|---|---:|---:|---:|
| Course-only prior | 56.20% | 0.63671 | 1.33279 |
| Global exhibition/ST group | 27.91% | 0.81980 | 1.75078 |
| Course × group, shrinkage α=20 | 56.20% | 0.63131 | 1.31814 |

Course-conditioned interaction did not change the top-1 lane selection accuracy in this test. It produced a small improvement in probability scores versus course-only: Brier improved by 0.00540 and log loss by 0.01465 per race. The global category-only model was materially worse, consistent with the descriptive evidence that course context cannot be ignored.

## Shrinkage sensitivity
| α prior strength | Top-1 | Brier | Log loss |
|---:|---:|---:|---:|
| 5 | 56.20% | 0.63162 | 1.32055 |
| 10 | 56.20% | 0.63147 | 1.31956 |
| 20 | 56.20% | 0.63131 | 1.31814 |
| 40 | 56.20% | 0.63126 | 1.31667 |
| 80 | 56.20% | 0.63158 | 1.31621 |

The small score gain is not highly sensitive to α in this limited range, but the test is only 258 races from a short date window. These settings are diagnostic only; α=20 was not selected from test payout data, and no coefficient is approved for production.

## Limitations
- No trifecta ticket generation/replay was performed; top-1 lane metrics cannot be translated into 3+3 ticket hit rate or ROI.
- No payout-based metric was optimized or claimed.
- The source audit has only 23 calendar dates and 713 complete races; chronological holdout is small.
- Rank-group categories are coarse and may hide continuous exhibition-time/ST differences.
- The test is conditional on races with complete, time-aligned six-lane inputs and may not represent all races.
- No confidence interval or independent second forward period has yet been established.

## Decision
- Global exhibition/ST group feature: REJECT as standalone signal.
- Course-conditioned interaction: KEEP as research candidate; preliminary probability-score improvement only.
- Production model / weights / capture workflow: unchanged.
- Production adoption: HOLD.

## Next step
Run a second forward/rolling-origin evaluation on a later untouched date range, then replay the exact 3-main + 3-backup ticket policy against the same eligible races. Require stable hit-rate improvement and ROI robustness under payout caps and venue/day breakdowns before considering adoption.
