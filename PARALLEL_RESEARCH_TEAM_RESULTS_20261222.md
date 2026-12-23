# Parallel Research Team Pilot — Results 2026-12-22

## Execution

The GitHub Actions matrix ran four independent research scripts in parallel from one frozen revision. All four specialist jobs and the summary job completed successfully. Each team uploaded a separate artifact. This is deterministic Python analysis, not four autonomous LLM agents. The run did not change production prediction logic.

Workflow run: 51087957593  
Commit: cf7fd9fd3afa853d0b0a3ba318b6a16d1360a70f

## 1. Racer and recent-form analysis

Source coverage:
- 39,572 official term-development rows.
- 24,846 race-feature rows.
- 4,141 complete six-boat races.
- Strict effective-date cutoff applied; no future term data used.

Best univariate ranking signal was `term_ability_change`:
- Winner ranked top 1: 20.74% (baseline chance 16.67%).
- Winner ranked top 3: 56.56% (baseline chance 50.00%).
- Mean finish of the top-ranked boat: 3.372.
- Mean Spearman association with finish rank: 0.0599.

Next strongest course-specific signal was `course_top2_change`: 19.52% top-1 and 55.35% top-3, across 4,058 races.

Interpretation: term ability change is a candidate feature for a future research-only multivariable test. This is a retrospective univariate ranking audit, not evidence of incremental lift over the current model, trifecta accuracy, or positive ROI. No feature is promoted.

## 2. Race-flow analysis

Source coverage:
- 25,842 racer-history rows.
- 4,305 races with a valid top three.
- No missing winner technique code in those valid races.
- 2,807 racer/course/technique profile groups.

Winner course counts:
- Course 1: 2,481 (57.6%)
- Course 2: 607 (14.1%)
- Course 3: 544 (12.6%)
- Course 4: 376 (8.7%)
- Course 5: 246 (5.7%)
- Course 6: 51 (1.2%)

Technique codes were retained as raw source codes (1: 2,392; 2: 539; 3: 641; 4: 475; 5: 224; 6: 34). No undocumented mapping to Japanese decision labels was assumed. These are descriptive outcome patterns, not predictive effects or racer-specific action labels.

## 3. First-axis reliability analysis

Across 3,905 settled races:
- Current first-axis hit: 1,381 / 3,905 = 35.36%.
- When the selected axis was lane 1: 837 / 1,135 = 73.74%.
- When the selected axis was not lane 1: 544 / 2,770 = 19.64%.
- In non-lane-1-axis races, the model's runner-up lane was the actual winner in 772 / 2,770 = 27.87%.

A retrospective rule that keeps lane 1 when it is the selected axis, but switches to the runner-up for non-lane-1 axes, would have produced 1,609 / 3,905 = 41.20% first-place-axis hits (+5.84 percentage points). It was better on 23 of 28 dates and 19 of 23 venues, but worse on the last three dates in this sample. This is a hypothesis for a prospective paired ticket test, not a deployment recommendation; first-place-axis accuracy alone does not establish trifecta ROI.

## 4. Risk and robustness analysis

Same 2,071-race, 27-date sample; fixed hypothetical ¥600 per race:
- Baseline: 18.83% hit rate, 74.82% ROI, -¥312,830 net, ¥412,690 maximum drawdown, 32 consecutive misses, 5 positive days.
- Second-generation model: 19.56% hit rate, 66.52% ROI, -¥416,020 net, ¥421,320 maximum drawdown, 32 consecutive misses, 3 positive days.

The second-generation model improved hit rate by 0.73 percentage points but reduced ROI by 8.30 points and worsened net loss/drawdown. Neither model was profitable. Bootstrap intervals and leave-one-date-out checks were also negative for both. Risk calculations are exploratory and do not recommend a staking policy.

## Overall research decisions

1. Advance `term_ability_change` to a leakage-safe multivariable shadow test; do not use it as a live weight yet.
2. Advance the non-lane-1 runner-up axis rule to a locked prospective paired-ticket test; preserve the lane-1 axis.
3. Keep technique codes as raw codes until an authoritative mapping is verified.
4. Treat the second-generation hit-rate improvement as insufficient because ROI and drawdown worsened.
5. No production model, live scoring, or staking logic changed.
