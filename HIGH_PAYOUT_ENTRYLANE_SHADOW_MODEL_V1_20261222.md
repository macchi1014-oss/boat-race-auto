# Frozen entry-lane high-payout shadow model v1 — 2026-12-22

## What was built
A research-only ridge-logistic ranking model using only information available in the race entry file before race-specific exhibition/start preview data is populated. This is deliberately a separate, smaller feature set from the earlier 17-feature diagnostic model.

- Model artifact: `research_models/hp_entrylane_ridge_v1_frozen_20261222.json`
- Dec 22 score file: `research_outputs/hp_entrylane_ridge_v1_scores_20261222.csv`
- Source snapshot: `data/20261222.json` (SHA `7eca66e4446d5ec4c2976f2c6ac13a39388b5c60`)
- Historical sources: `data/racer_history.csv`, `data/second_gen_hierarchical_st_combo.csv`, using only `variant=base_only` for the high-payout label.
- Target: payout at least ¥10,000. This is a classification/ranking target, not expected value or ticket profitability.

## Frozen feature set
12 features:
1. Field mean / range / entry-1 value of national win rate.
2. Field mean / range / entry-1 value of local win rate.
3. Field mean / range / entry-1 value of motor top-2 percentage.
4. Field mean / range / entry-1 value of average start timing.

Entry-1 refers to the pre-race entry lane, not the eventual course after course changes. Preview ST, exhibition time, actual course changes, race results, and odds are not model inputs.

Training: 2026-11-25 through 2026-12-10 (1,551 races).
Validation for ridge penalty: 2026-12-11 through 2026-12-15 (246 races). Chosen lambda = 10 (validation logloss 0.42941).
Final coefficient fit: 2026-11-25 through 2026-12-15 (1,797 races).
Diagnostic holdout: 2026-12-16 through 2026-12-21 (274 races).

## Holdout result
- High-payout outcomes: 53/274 (19.34%).
- Top quartile: 16/69 (23.19%), lift 1.199 over the full holdout base rate.
- Mean predicted probability: 15.87%; this underestimates the realized 19.34% event rate.
- Logloss: 0.4923.

Daily top-quartile lift:
| Date | Races | High-payout rate | Top-quartile high-payout rate | Lift |
|---|---:|---:|---:|---:|
| 2026-12-16 | 42 | 28.57% | 36.36% | 1.273 |
| 2026-12-17 | 44 | 22.73% | 45.45% | 2.000 |
| 2026-12-18 | 51 | 23.53% | 7.69% | 0.327 |
| 2026-12-19 | 49 | 12.24% | 7.69% | 0.628 |
| 2026-12-20 | 42 | 16.67% | 9.09% | 0.545 |
| 2026-12-21 | 46 | 13.04% | 16.67% | 1.278 |

The apparent lift is concentrated in Dec 16-17 and collapses on Dec 18-20. This is unstable; do not promote to live picks or staking.

## Dec 22 shadow scores
- 144 races across 12 venues were scored from the Dec 22 entry file.
- 36 races (top quartile) are marked in the CSV.
- The top-ranked race scores are ranking scores only; they are not calibrated probabilities and do not mean a ticket should be purchased.
- The Dec 22 source file contains empty result payouts and null preview start/exhibition fields. Therefore no outcome evaluation is possible from this snapshot.
- The daily JSON has scheduled close times spanning the day; the snapshot does not prove that every row was captured before its own betting deadline. Treat this as a same-day shadow score archive, not a clean blind prospective trial.
- The next proper prospective check must capture and freeze each race before its close time, then append outcomes only after settlement, without refitting or changing the ranking.

## Safety / deployment status
Research only. No changes to `main.py`, production predictions, ticket construction, confidence labels, stakes, or default branch. No production merge.
