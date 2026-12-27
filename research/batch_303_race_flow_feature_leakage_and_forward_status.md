# Batch 303 — Race-flow and frozen forward-test decision audit

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only review. No production scoring, ticket selection, or staking changed.

## 1. Frozen role-backup-3 forward test
Rechecked `data/role_backup3_forward_shadow.csv`, `data/race_results.csv`, and `data/role_backup3_forward_summary.json` on main.
- Capture rows: 180; unique race keys: 180; duplicates: 0.
- Frozen version and weights remain consistent: `role_backup3_v1_frozen_2026-12-27`, `0.5|0.5|1.0`.
- All role-specific and hybrid rows contain six distinct tickets.
- Settled result joins: 0/180; paired evaluation remains 0.
- No new performance evidence since Batch 302. The summary is consistent with the current result file.

## 2. Race-flow descriptive data audit
Reviewed:
- `data/second_gen_race_flow_cross_analysis.json`
- `data/second_gen_race_flow_summary.json`
- `data/second_gen_venue_flow_patterns.json`
- `data/second_gen_racer_tendencies_summary.json`

Findings:
- The cross-analysis uses 3,048 historical races with top-three results; technique and finish-course labels are retrospective.
- Raw technique codes remain unmapped and must not be given guessed labels.
- The venue pattern file covers 23 venues, not all 24.
- Racer tendency profiles include 1,562 racers, but venue-course profiles are overwhelmingly marked as reference-only (19,269 of 19,407); no high-reliability venue-course profiles exist in this summary.
- The race-flow summary explicitly warns that result technique is a winner-level outcome label, not an attribute to assign to all six racers.

## 3. Modeling implication
Do not feed actual winning technique, actual course, or post-race ST back into pre-race prediction. These are outcome labels and would leak future information.

Potential safe next experiment:
- Build pre-race-only race-shape indicators from strictly prior dates: entry/course-change tendencies, historical course-specific finish rates, and prior ST distributions.
- Apply shrinkage toward venue/field baselines when racer-course samples are sparse.
- Test only in chronological walk-forward folds with race-key parity and refund-adjusted ROI.
- Keep venue-level flow descriptors exploratory until coverage of all 24 venues and sample reliability are adequate.

## Decision
**HOLD — no adoption.** Current role-backup-3 forward test is still awaiting settlement; race-flow descriptive files do not establish predictive lift. Continue frozen capture and develop a prior-date-only race-shape candidate for isolated validation. Production remains unchanged.
