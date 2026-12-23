# Research Team Pilot — Consolidated Findings

Run: [50912180388](https://github.com/macchi1014-oss/boat-race-auto/actions/runs/50912180388)  
Research revision: `e2f24d5ae2ff86361a2cd710de88dfa7da2a1f5c`  
Scope: research-only. No production prediction or ticket logic was changed.

## Execution result

All four isolated specialist jobs completed successfully, and the summary job completed successfully. Five artifacts were produced: racer-form, race-flow, first-axis reliability, risk/robustness, and the pilot summary.

## Findings by team

### 1. First-axis reliability — strongest actionable diagnostic

The audit contains 3,905 settled races where the stored prediction was generated before the close and the stored first-axis lane agreed with the lane ranking reconstructed from `evaluation_details`.

- All axes: 1,381/3,905 first-place winners (35.36%).
- When lane 1 was selected as axis (1,135 races): 73.74% first-place-axis hit rate.
- When a non-lane-1 boat was selected as axis (2,770 races): 19.64%.
- In those same non-lane-1 races, the score-ranked runner-up lane was the actual winner's lane in 27.87% of races: +8.23 percentage points over the selected axis.
- Before Dec 19, the non-lane-1 subset was 2,681 races: selected axis 18.99%, runner-up 28.20% (+9.21 points for runner-up). The last three dates reverse direction, but contain only 89 non-lane-1 cases.

This is a diagnostic of the **first-place lane only**, not exact trifecta ticket hit rate or ROI. It does not prove that swapping the axis improves six-ticket returns. It does identify non-lane-1 axis selection as the next high-priority controlled experiment. The late three-day reversal must be checked with a longer holdout before any rule is considered.

### 2. Racer term / recent development

The leakage-aware audit evaluated 4,141 complete six-boat races using term-development records selected with an effective-date cutoff. The most promising single ranking feature was `term_ability_change`:

- Feature top-ranked boat was the winner in 20.74% of races.
- Winner appeared in the feature's top two in 39.43%, and top three in 56.56%.
- On the earlier/later date split, top-one was 20.95% / 20.56%, respectively.

This is an association audit, not a paired comparison against the live model. It does not establish incremental lift, calibrated probabilities, or ticket ROI. It is a candidate feature for a chronological, paired shadow test—not a production change. Other term rate/ST features were weaker or less stable.

### 3. Race-flow / technique history

The analysis linked 4,305 races with a complete top three to the winner's recorded technique code and actual course. There were 25,842 history rows and no missing technique code among those valid races.

Winner course counts were 1: 2,481; 2: 607; 3: 544; 4: 376; 5: 246; 6: 51. Technique codes were retained as raw codes; no undocumented label mapping was invented. This provides a clean descriptive foundation for future race-flow features, but is not yet a predictive model. In particular, the race-level winning technique must not be assigned to all six racers as if it were each racer's personal action.

### 4. Risk / robustness — current second-generation candidate does not pass

On the same 2,071-race paired set (27 dates, hypothetical fixed ¥600 per race):

| Metric | Baseline | Second generation |
|---|---:|---:|
| Hit rate | 18.83% | 19.56% |
| ROI | 74.82% | 66.52% |
| Net result | -¥312,830 | -¥416,020 |
| Maximum drawdown | ¥412,690 | ¥421,320 |
| Longest losing streak | 32 | 32 |

Second generation gained 0.73 percentage points in hit rate, but lost 8.30 ROI points and ¥103,190 of return/profit relative to baseline on this sample. Its largest single return was ¥29,030 versus ¥91,110 for baseline, and its top-three-return share was lower. This is consistent with more frequent smaller hits but weaker payout capture. Both strategies lost money in this hypothetical six-ticket test. The second-generation candidate should **not** replace baseline on the basis of hit rate alone.

## Cross-team conclusion

The teams did not independently test one shared hypothesis, so this pilot is an execution/parallelization success—not yet a multi-team consensus or model-improvement proof.

Priority order for the next research cycle:

1. Run a strictly paired, chronological **non-lane-1 axis challenger** test. Compare current axis, runner-up substitution, and a no-bet/abstain filter. Measure exact six-ticket hit rate, payout, ROI, drawdown, and day/venue stability—not just first-place-lane accuracy.
2. Run `term_ability_change` as an incremental feature against the same baseline on identical races, with a frozen pre-date training window and later untouched holdout.
3. Convert race-flow history into prior-date-only racer/course tendencies; test whether those features add lift beyond existing inputs.
4. Have an independent opposition/audit pass challenge all positive findings for leakage, selection effects, small-sample reversals, and payout concentration.

## Decision

**No production adoption.** Keep the existing live model unchanged. The first-axis diagnostic and the second-generation ROI regression are the two clearest results from this pilot. The next iteration should test those directly rather than add more descriptive data collection.
