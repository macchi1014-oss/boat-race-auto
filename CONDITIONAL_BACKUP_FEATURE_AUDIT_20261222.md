# Conditional Backup Feature Audit (2026-12-22)

## Decision
HOLD / NO ADOPTION. Do not change production predictions.

## What the current artifacts actually contain
- `data/second_gen_axis_condition_grid.csv` is a deliberately reduced policy-comparison table. It contains date, venue, race number, winning combination, payout, main-axis concentration, candidate backup tickets, and hit flags. It does not contain ST dispersion, exhibition gaps, motor gaps, racer-form gaps, or odds features.
- Its source, `second_gen_axis_condition_grid.py`, derives the concentration from the three main tickets' first-place axes. This is a strictly pre-race structural feature, but not a direct measure of race competitiveness.
- The upstream `data/second_gen_hierarchical_st_combo.csv` likewise stores selected tickets and outcomes, not the raw feature values needed to make a richer conditional policy.
- The upstream generator `second_gen_hierarchical_st_combo.py` uses these base inputs: national win rate, local win rate, motor top-2 percentage, average start timing, and timestamped exhibition time. The hierarchical extension adds prior-date racer ST mean and, in the combined variant, prior-date ST standard deviation.
- Historical ST moments are built only from dates strictly before the target date; same-day outcomes are appended only after that date's races have been scored. The course history prefers snapshot course and falls back to entry lane. This is a defensible pre-race feature construction, but the fallback provenance must be retained.

## Implication
The earlier backup-grid experiment cannot answer whether a condition such as large ST dispersion, weak inside motor advantage, or exhibition-time disagreement should trigger a different backup allocation. Those values were discarded before the grid was built. Testing such rules against the reduced grid would require inventing proxies, which is not acceptable.

## Next experiment specification
1. Rebuild a race-level feature table by joining each target race's six boats to the exact pre-race feature snapshot used to generate its picks.
2. Preserve provenance per boat: feature timestamp/cutoff, course source (snapshot vs entry fallback), prior sample count, prior ST mean/std, exhibition availability, and missingness.
3. Derive a small predeclared set of race-level signals only: prior-ST mean spread across six entrants, prior-ST volatility spread, exhibition-time spread, motor top-2 spread, and main-axis concentration. Do not use results, payouts, post-start ST, or later snapshots as features.
4. Use the training window only to select at most one simple condition and one backup-slot allocation. Penalize complexity and require minimum bucket size; compare against the unchanged baseline on identical races.
5. Treat the already-inspected 2026-12-13 to 2026-12-21 period as exploratory, not an untouched holdout. Freeze the resulting policy now and evaluate only on later newly collected dates. Report hit rate, ROI, high-payout share, capped-return ROI, daily/venue stability, and drawdown.
6. Keep all work in research-only artifacts until a sufficiently large forward sample demonstrates a repeatable improvement without destroying the baseline's high-payout contribution.

## Existing evidence retained
The 2,071-race retrospective grid and the 464-race chronological period already inspected remain useful for hypothesis generation, but not for another claim of untouched validation. No new performance claim is made in this audit.
