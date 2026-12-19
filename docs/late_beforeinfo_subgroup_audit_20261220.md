# Late official snapshot subgroup audit — 2026-12-20

## Scope and method
Research-only decomposition of the 252 settled unique races in `data/official_beforeinfo_12_20_shadow_history.csv`, joined to the exact selected capture in `data/official_beforeinfo_snapshots.jsonl`. Each race is counted once using its latest qualifying shadow event. Six tickets per policy, hypothetical ¥600 stake. No model or production logic changed.

## Headline paired result
- Baseline: 39/252 hits (15.48%), return ¥55,000, ROI 36.38%.
- Late snapshot refresh: 36/252 hits (14.29%), return ¥66,200, ROI 43.78%.
- Difference: -3 hits, +¥11,200 return/profit relative to baseline.

## Critical payout concentration
The apparent +¥11,200 advantage is not stable:
- 2026-12-18 alone contributes +¥22,370 to the shadow-vs-baseline return difference (baseline ¥4,970; shadow ¥27,340).
- Excluding 2026-12-18, the remaining 226 races favor baseline by ¥11,170 (baseline return ¥50,030; shadow ¥38,860).
- There were 38 races with trifecta payout >=¥10,000. Baseline hit none; shadow hit one, on 2026-12-18, paying ¥21,410.
This means the aggregate uplift is driven by one high-payout hit on one date; it is not a robust general improvement.

## Entry-to-course movement
Compared the six official `course_number` values with each boat's `entry_number` in the selected snapshot:
- 223/252 races: no boat changed from its entry lane.
- 13 races: 2 boats changed course.
- 8 races: 3 boats changed course.
- 4 races: 4 boats changed course.
- 4 races: 5 boats changed course.
No race in this selected cohort had exactly one changed boat.
The subgroup with zero course changes still showed a positive shadow return delta (+¥13,900), while 3-boat movement showed -¥3,970 across only 8 races. Small movement groups are too small for conclusions. Importantly, this does not support the idea that course changes alone explain the total uplift.

## Winner's exhibition-time rank (descriptive only)
Ranked the eventual winner's official exhibition time among the six boats (1 = fastest):
- Rank 1: 89 races; baseline 15 hits, shadow 18; return delta +¥21,200.
- Rank 2: 54 races; baseline 8, shadow 7; delta -¥3,670.
- Rank 3: 30 races; baseline 4, shadow 2; delta -¥3,410.
- Rank 4: 33 races; baseline 5, shadow 4; delta -¥320.
- Rank 5: 29 races; baseline 4, shadow 4; delta +¥250.
- Rank 6: 17 races; baseline 3, shadow 1; delta -¥2,850.
The rank-1 subgroup also contains the major high-payout contribution. This is outcome-conditioned descriptive analysis, not a usable pre-race rule. Do not convert it into a winner-selection bonus without a separate prospective test.

## Important selection limitation
The qualifying snapshot requires all six boats to have NORMAL exhibition-ST flags and complete ST/time/course values. Thus all 252 selected snapshots have zero F-flagged boats by construction. This cohort cannot test how the model should respond to F-start exhibition flags or missing/abnormal ST; those cases are excluded, not evidence that F flags are harmless.

## Decision
- Do not deploy late refresh as a blanket rule.
- Do not add a fixed exhibition-time rank bonus based on this retrospective subgroup result.
- Preserve the current baseline and frozen shadow protocol.
- Next useful research: collect separate flags for (a) course changes, (b) exhibition-time rank/spread and outliers, and (c) excluded F/L/abnormal ST snapshots, then evaluate each condition with date-blocked prospective holdout. Keep raw snapshot fields alongside each shadow prediction so the reason for every changed ticket can be audited.
