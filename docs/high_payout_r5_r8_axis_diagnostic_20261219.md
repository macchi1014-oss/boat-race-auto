# High-payout R5-R8 axis-miss diagnostic (2026-12-19)

## Scope
- Research-only retrospective diagnostic; no live prediction logic or ticket generation changed.
- Joined `data/second_gen_hierarchical_st_combo.csv` (`variant=base_only`) with `data/second_gen_axis_miss_profile.csv` on date, stadium number, and race number.
- 1,934 settled races matched. High payout is defined as payout >= ¥10,000.
- `winner_top4` is whether the actual winner's lane appeared in the model's pre-race top-four candidate list.

## Segment results
| Race segment | High-payout races | Six-ticket hits | Hit rate |
|---|---:|---:|---:|
| R1-R4 | 104 | 5 | 4.81% |
| R5-R8 | 112 | 2 | 1.79% |
| R9-R12 | 104 | 8 | 7.69% |

R5-R8 decomposes into 95 axis-miss/unhit races, 15 axis-correct/unhit races, 1 axis-miss but ticket-hit race, and 1 axis-correct ticket-hit race. Thus the main failure mode is first-axis selection, not only second/third-position coverage.

## R5-R8 by individual race number
| Race | High-payout n | Six-ticket hits | Hit rate | Axis correct | Winner in top four |
|---|---:|---:|---:|---:|---:|
| R5 | 24 | 1 | 4.2% | 16.7% | 70.8% |
| R6 | 36 | 0 | 0.0% | 11.1% | 66.7% |
| R7 | 19 | 0 | 0.0% | 15.8% | 57.9% |
| R8 | 33 | 1 | 3.0% | 15.2% | 75.8% |

R6/R7 are the clearest weak spots in this sample, but per-race samples are small (19-36). Treat this as a hypothesis, not a stable rule.

## What the missed winners looked like
Among 95 R5-R8 high-payout races where the six tickets missed and the first axis was wrong:
- Actual winner's national win rate minus axis: mean -1.4902.
- Local win rate minus axis: mean -1.7466.
- Motor top-two percentage minus axis: mean -4.4378 percentage points.
- Average start timing minus axis: +0.0173 seconds (winner slower on average).
- Pre-race snapshot ST difference: +0.0128 seconds (n=25).
- Exhibition-time difference: +0.0243 seconds (n=37).

This indicates that simply raising the weights of stronger career/motor/ST profiles is unlikely to solve these upsets. In many misses, the winner was weaker on these conventional indicators. The next research should examine whether pre-race formation/course intentions, venue/conditions, and race-flow scenarios explain why the nominally weaker racer wins.

A possible signal to investigate, not deploy: in this 95-race group, the winner's pre-race course differed from their entry lane in 10.0% of cases (n=40), versus 2.6% for the predicted axis (n=39). The denominators are small and this is not evidence of causation.

## Next validation
1. Cross-tab R5-R8 high-payout axis misses by predicted axis lane, venue, class, field score gap, and pre-race course-vs-entry mismatch.
2. Separate R6/R7 from R5/R8 only if the pattern persists in a later chronological holdout.
3. Test a small, train-only adjustment to axis risk / alternative-axis coverage; evaluate exact six-ticket hit rate and ROI, not only winner rank.
4. Keep all changes shadow-only until forward validation shows a repeatable improvement without degrading ordinary-race hit rate or the existing longshot lane.

## Caveats
- Retrospective groupings use payout and finishing result only as labels, never as predictor inputs.
- Small high-payout cells are noisy; no race-number-specific production rule is justified.
- Course/entry mismatch and exhibition data are imperfect proxies for actual race development.
- This report does not modify `main.py`, production predictions, or ticket allocation.
