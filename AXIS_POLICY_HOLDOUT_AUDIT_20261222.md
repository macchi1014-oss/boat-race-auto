# Axis-policy holdout audit — 2026-12-22

## Scope
Research-only audit of `data/second_gen_axis_policy_forward_validation.json` and its generating script `second_gen_axis_policy_forward_validation.py` on `research/multi-team-pilot`. No production code or live predictions changed.

## Verified split and selection
- Whole-date chronological split: train 2026-11-25 through 2026-12-12 (1,607 races); test 2026-12-13 through 2026-12-21 (464 races).
- The script chooses one of nine predeclared policies using training ROI, then reports all policies on the held-out test.
- Training selected `fixed_3_axes`: ROI 82.19% versus baseline 82.02% (+0.17 percentage points); hit rate 19.42% versus 18.98% (+0.44pp). This is a very small training advantage.
- On the untouched test, the selected `fixed_3_axes` scored 20.69% hits and 54.39% ROI, versus baseline 18.32% and 49.91% (+2.37pp hits, +4.48pp ROI). Both policies still lost money at the assumed six x ¥100 stake: -¥126,980 versus -¥139,460.
- Other policies scored higher on this same test (fixed_2_axes and conc1_to3_else2: 62.14% ROI; conc3_to3_else2 and conc2_to2_else3: 59.81%). These are descriptive holdout results only. Selecting one now would leak test outcomes and invalidate the holdout; do not promote them.
- No policy achieved break-even ROI (100%) on test.

## Interpretation
The fixed_3_axes result is a modest positive relative comparison, not evidence of profitability. The selected policy's training edge over baseline was only 0.17pp ROI, while the test edge was +4.48pp; the absolute test ROI remained 54.39%. This needs replication on a new prospective lock and stability checks by date, venue, and payout concentration before any adoption decision.

## Decision
- Keep all variants research-only; no deployment and no production changes.
- Do not choose a different policy based on the test leaderboard.
- Next: extend prospective paired evaluation, then report date/venue dispersion, payout concentration, drawdown, and hit-rate/ROI jointly. Preserve the policy definitions during the lock.
