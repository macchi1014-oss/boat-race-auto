# Racer course-direction feature: forward-validation decision (2026-12-19)

## Scope
Research-only. No production prediction, ticket, stake, or `main.py` changes.
This review uses the existing strictly chronological validation artifact:
`data/second_gen_course_direction_forward_validation.json`.

## Frozen test design
- Strict prior-date-only features; same-day results excluded.
- Timestamp-validated pre-race course snapshot only.
- Validation begins 2026-12-02.
- Direction-specific racer history requires at least 5 prior starts and is shrunk toward the racer's overall prior average.
- 1,667 six-racer races / 10,002 racer rows.
- 2,010 racer rows (20.1%) lacked a pre-race course value.

## Forward-test result
| Ranking method | Winner rank 1 | Top-3 ranked racers finish top 3 | Mean winner rank |
|---|---:|---:|---:|
| Prior racer overall finish baseline | 26.99% | 61.87% | 2.833 |
| Direction-specific profile + shrinkage | 26.81% | 61.57% | 2.832 |

The direction-specific feature was slightly worse on all reported ranking measures. It does not justify adding weight to the live model.

## Why the historical pattern is not enough
Retrospective 21,773-row course-change summary:
- Unchanged: 19,832 starts, top-3 rate 51.66%.
- Inner shift: 909 starts, top-3 rate 51.16%.
- Outer shift: 1,032 starts, top-3 rate 33.24%.
- Direction-specific racer profiles are sparse: only 21 inner-shift profiles have at least 5 starts and only 15 outer-shift profiles have at least 5 starts; none has 30 starts.

These are descriptive results, not causal effects. Course changes are selected by racer, lane, venue, opponent, and race context. They cannot be treated as a standalone penalty/boost.

## Decision
- Do not add racer course-direction history as a direct ranking bonus or penalty.
- Do not use post-race actual course or result ST as predictors.
- Keep timestamp-validated pre-race course as a situational input, but its standalone value needs separate race-level ticket/ROI testing.
- Keep this feature shadow-only.

## Next experiment
Test the *race-level signal* rather than the racer's historical finish profile:
1. Use only pre-deadline exhibition course assignments and the six racers' prior-date course-taking propensity.
2. Compare predicted entry order/course map against the existing model without changing candidate scores.
3. On later dates, measure whether it improves identification of the eventual winner/top-3 and exact six-ticket hits, with high-payout capture reported separately.
4. Require coverage and sample-size gates; missing course observations shrink to neutral.
5. Preserve the longshot lane and evaluate normal-race degradation and ROI alongside hit rate.

This separates whether course intent can be forecast from whether a racer tends to perform well after moving.
