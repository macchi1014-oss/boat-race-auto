# Exact six-ticket course-signal validation (2026-12-19)

## Execution
- GitHub Actions research workflow completed successfully.
- Script: `second_gen_course_signal_ticket_validation.py`
- Output: `data/course_signal_ticket_validation.json` and `data/course_signal_ticket_validation.csv`
- Research only. No live prediction code, stake, or ticket construction was changed.
- Features use strictly earlier calendar dates; target course uses only the pre-deadline snapshot course field. Target-race finish and payout are labels only.
- Train dates: 2026-12-02 through 2026-12-12.
- Holdout dates: 2026-12-13 through 2026-12-18.

## Holdout results
All three methods were compared on the same 273 races with six valid pre-deadline course assignments. Six tickets x ¥100 per race.

| Method | Hits | Hit rate | Return | ROI | High-payout hits |
|---|---:|---:|---:|---:|---:|
| Base metrics only | 45/273 | 16.48% | ¥91,240 | 55.70% | 2 |
| Base + course order (weight 2.0) | 58/273 | 21.25% | ¥98,240 | 59.98% | 1 |
| Base + prior course win-rate (weight 0.5; course-order weight selected as 0) | 43/273 | 15.75% | ¥103,390 | 63.12% | 3 |

All methods lost money in this holdout. Course order added 13 hits and +4.28 ROI points versus baseline, but reduced high-payout hits from 2 to 1. The course-rate-only variant had fewer hits than baseline but higher ROI because it caught 3 high-payout races; this is a very small count and not stable evidence.

## Missing-course cases
There were 54 holdout races without a complete six-course snapshot. Baseline-only performance on these was 12/54 hits (22.22%), return ¥14,210 on ¥32,400 stake, ROI 43.86%. No course-based reranking was applied to these cases.

## Train-only weight selection
- Course-order weight selected: 2.0. Training: 82/253 hits (32.41%), ROI 87.18%.
- Combined grid selected course-order weight 0.0 and prior course-rate weight 0.5. Training: 61/253 hits (24.11%), ROI 90.44%.
- Thus the combined winner is effectively a prior-course-rate-only model, not a synergistic blend of both course signals.

## Interpretation and decision
1. Course-order reranking is the only variant that materially raised holdout hit rate (+4.77 percentage points) and slightly improved ROI (+4.28 points).
2. The prior course-specific win-rate signal did not improve holdout hit rate; its higher ROI comes from only three high-payout hits and needs much more evidence.
3. The course-order signal is promising for a shadow track, but 273 complete-course holdout races are below the pre-set 500-race threshold.
4. Do not adopt either variant in production yet. Continue accumulating complete pre-deadline snapshots and repeat the frozen comparison on a later independent block.
5. Keep the existing longshot coverage; the course-order variant caught fewer high-payout outcomes in this holdout.

## Method notes
- Base score uses the existing second-generation core inputs: national win rate, local win rate, motor top-two rate, average start timing, and snapshot exhibition time.
- Six-ticket construction uses the same weighted top-four permutation scheme as the existing second-generation ticket logic.
- Prior course win rate is smoothed as (wins + 2) / (starts + 12). Historical missing snapshot course values fall back to historical entry number; target-race course values do not.
- The test is short and the complete-course subset is selected by snapshot availability. ROI is highly sensitive to a few high-payout races.
