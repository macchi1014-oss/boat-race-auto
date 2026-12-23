# Four-Team Cross-Audit — 2026-12-23

Research-only. No production prediction or ticket logic was changed.

## 1. Risk and robustness comparison

The risk audit compares baseline and second_gen on the same 2,071 races, 27 dates, with a fixed hypothetical stake of ¥600 per race.

| Metric | Baseline | second_gen |
|---|---:|---:|
| Hit rate | 18.83% (390) | 19.56% (405) |
| ROI | 74.82% | 66.52% |
| Net | -¥312,830 | -¥416,020 |
| Maximum drawdown | ¥412,690 | ¥421,320 |
| Longest miss streak | 32 | 32 |
| Positive days | 5/27 | 3/27 |
| Largest single return | ¥91,110 | ¥29,030 |
| Top 3 returns' share of all returns | 15.65% | 10.09% |

The second_gen version records 15 more hit races (+0.73 percentage points) but returns ¥103,190 less and has ROI 8.30 points lower. Its return distribution is less dependent on a few very large payouts, but that did not compensate for the lower total return. Both versions are materially below break-even. The bootstrap intervals for mean profit per race remain negative for both models.

**Decision:** the second_gen version is not a replacement for baseline. The small hit-rate gain is not sufficient; the return and drawdown profile is worse. Do not promote it or change staking based on this audit.

## 2. Race-flow technique-code audit

The race-flow team analyzed 4,305 races with top-three results and 25,842 history rows. Technique codes were retained as raw source codes; no Japanese technique labels were inferred.

Observed winner-course counts:
- Course 1: 2,481
- Course 2: 607
- Course 3: 544
- Course 4: 376
- Course 5: 246
- Course 6: 51

The raw technique-code distribution is strongly associated with the winner's actual course:
- Code 1 occurred 2,392 times and all 2,392 winners were course 1.
- Code 2 occurred 539 times, most often with course 2 (391).
- Code 3 occurred 641 times, most often with course 3 (241) or course 2 (171).
- Code 4 occurred 475 times, most often with course 5 (156) or course 3 (193).
- Code 5 and 6 are sparse (224 and 34 rows).

Course changes from registered entry to actual course also vary by winning course: 1.0% for course 1, 5.3% course 2, 8.6% course 3, 13.0% course 4, 19.9% course 5, and 7.8% course 6.

**Interpretation:** raw technique codes are entangled with actual winning course and should not be treated as an independent racer tendency or assigned to all six racers. The current aggregate table is descriptive only; it does not establish predictive value or causal technique labels. Any predictive follow-up must use only information available before the race and evaluate on later dates.

## 3. Cross-team conclusion

- The racer-term multivariate test did not beat baseline on its final holdout.
- The first-axis portfolio swap lost hit races and remained unprofitable.
- The risk audit shows second_gen's higher hit rate came with materially lower ROI and weaker drawdown/positive-day outcomes.
- Race-flow technique codes are highly course-associated and cannot safely be interpreted as standalone racer traits.

No candidate is promoted. The next useful research step is to test whether pre-race information about likely actual course changes adds value beyond the existing course and racer features, with chronological holdout and exact six-ticket portfolio evaluation. Keep the raw technique code out of the model until its source semantics and availability time are verified.

All results are retrospective, hypothetical research; they are not actual wagers or a guarantee of future performance.
