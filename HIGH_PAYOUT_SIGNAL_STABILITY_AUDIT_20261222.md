# High-payout signal stability audit — 2026-12-22

## Scope
Research-only audit. No live prediction, ticket construction, staking, or production `main.py` logic was changed.

Inputs on `research/multi-team-pilot`:
- `data/racer_history.csv` (25,842 racer rows)
- `data/second_gen_hierarchical_st_combo.csv` (14,497 prediction rows)

Reconstructed race-level pre-race features from the same feature families used by `second_gen_high_payout_forward_validation.py`. Joined on date / stadium_number / race_number, used `variant=base_only`, deduplicated races, required at least three participant rows and a non-null payout. High payout label: payout >= ¥10,000. CSVs were parsed with quote-aware CSV parsing.

## Primary chronological 70/30 test
- Paired races: 2,071 across 27 dates.
- Train: 1,607 races, 2026-11-25 through 2026-12-12.
- Test: 464 races, 2026-12-13 through 2026-12-21.
- 34 univariate feature/direction candidates were evaluated on train only; the best was frozen.

| Metric | Train | Test |
|---|---:|---:|
| Races | 1,607 | 464 |
| High-payout rate | 15.74% | 18.53% |
| Selected by frozen rule | 404 (25.14%) | 107 (23.06%) |
| High-payout rate among selected | 18.56% | 17.76% |
| Lift vs period base rate | 1.179 | 0.958 |

Train-selected signal: `national_win_rate_range <= 2.09`, train AUC 0.538. It did not transfer: test lift was below 1.0. This feature is rejected for adoption.

## Exploratory holdout scan — diagnostic only
For transparency, all 34 feature/direction candidates were then scored on the same test period. This is a multiple-comparisons scan and must not be interpreted as an unbiased discovery or a fresh holdout result.

| Feature / direction | Train AUC | Test AUC | Test top-quartile high-payout rate | Test lift |
|---|---:|---:|---:|---:|
| average_start_timing_mean / higher | 0.531 | 0.608 | 24.1% (n=133) | 1.298 |
| pre_race_start_timing_field_mean / higher | 0.487 | 0.591 | 27.5% (n=138) | 1.486 |
| national_win_rate_range / lower | 0.538 | 0.563 | 17.8% (n=107) | 0.958 |
| pre_race_start_timing_axis / higher | 0.514 | 0.556 | 20.9% (n=153) | 1.128 |
| average_start_timing_range / lower | 0.533 | 0.547 | 15.9% (n=126) | 0.856 |

The two strongest test-period features were not the train-selected feature. In particular, pre-race field mean ST had train AUC below 0.5 but test AUC 0.591. This reversal is evidence of instability / period sensitivity, not permission to tune on the test set.

## Three-block stability diagnostic
A second split was run: first 16 dates for selection, next 5 for validation, last 6 for a later-period diagnostic. The selected train-only feature was `local_win_rate_mean >= 5.36` (train AUC 0.534).

| Block | Dates | Races | Base high-payout rate | Selected rate | Lift | AUC |
|---|---|---:|---:|---:|---:|---:|
| Train | 2026-11-25–12-10 | 1,551 | 15.93% | 17.78% | 1.117 | 0.534 |
| Validation | 2026-12-11–12-15 | 246 | 15.85% | 18.97% | 1.196 | 0.515 |
| Later diagnostic | 2026-12-16–12-21 | 274 | 19.34% | 16.22% | 0.838 | 0.475 |

The later diagnostic weakens materially. It overlaps the previously inspected Dec 13–21 holdout window, so it is not an untouched final holdout. It is included only as a stability check.

## Decision
1. Do not add any of these features to production or use them to alter stake sizing.
2. The current race-level history fields do not yet support a stable, generalizable high-payout filter.
3. Treat start-timing field aggregates as a research lead only. Before another test, define a hypothesis and freeze it on earlier dates, then collect a new prospective period that has not been inspected.
4. High payout is not equivalent to positive expected value or profitable ticket selection. This audit tests payout-label discrimination only.

No production files were changed.
