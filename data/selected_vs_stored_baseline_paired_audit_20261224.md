# 2026-12-18 to 2026-12-22 selected vs stored-baseline paired audit

Research-only retrospective comparison. No production code or prediction logic changed.

## Cohort and method

- Joined `data/predictions.csv` to `data/race_results.csv` on date, stadium number, and race number.
- Included only rows with all four stored ticket fields (selected main/backup and baseline main/backup), a recorded winning combination, and payout.
- Added the 144 officially settled 2026-12-22 races from `data/official_settlement_20261222_paired.csv`.
- Final paired cohort: 698 races (Dec 18: 98; Dec 19: 144; Dec 20: 168; Dec 21: 144; Dec 22: 144).
- Dec 18 had 156 prediction rows, but only 98 met the paired settled-row criteria. This is not a complete-day sample.
- Both strategies use six distinct tickets per race at ¥100 each. Refunds are accounted for in effective stake: Dec 22 selected ¥1,000 and baseline ¥400.
- A hit is one race where the winning combination appears in either main or backup. A race payout is counted once, not once per list.

## Aggregate results

| Metric | Selected | Stored baseline |
|---|---:|---:|
| Paired races | 698 | 698 |
| Distinct hit races | 215 | 116 |
| Hit rate | 30.80% | 16.62% |
| Returned amount | ¥281,020 | ¥289,500 |
| Effective stake | ¥417,800 | ¥418,400 |
| ROI | 67.26% | 69.19% |
| Profit | -¥136,780 | -¥128,900 |
| Main-list hits | 159 | 62 |
| Backup-list hits | 56 | 54 |
| Mean return per hit race | ¥1,307 | ¥2,496 |

Selected minus baseline: +99 hit races (+14.18 percentage points), -¥8,480 return, -1.93 percentage points ROI, and -¥7,880 profit.

## Paired hit overlap

- Both strategies hit: 74 races.
- Selected only: 141 races.
- Baseline only: 42 races.
- Neither: 441 races.

The selected strategy finds substantially more winning combinations, primarily through its main list (+97 main hits). Backup hits are nearly unchanged (+2). However, the 141 selected-only wins returned ¥195,180, while the 42 baseline-only wins returned ¥203,660. This is consistent with the selected strategy adding many lower-payout hits while missing some higher-payout opportunities.

## Daily results

| Date | Races | Selected hits | Baseline hits | Selected ROI | Baseline ROI | Profit difference |
|---|---:|---:|---:|---:|---:|---:|
| Dec 18* | 98 | 29 | 14 | 69.39% | 101.34% | -¥18,790 |
| Dec 19 | 144 | 36 | 22 | 49.99% | 61.20% | -¥9,690 |
| Dec 20 | 168 | 50 | 25 | 66.35% | 45.43% | +¥21,090 |
| Dec 21 | 144 | 42 | 25 | 62.31% | 99.78% | -¥32,370 |
| Dec 22 | 144 | 58 | 30 | 89.36% | 52.36% | +¥31,880 |

*Dec 18 is partial as described above.

## Integrity checks

- All 698 rows had exactly 3 main and 3 backup tickets for each strategy.
- No duplicate tickets across the six-ticket portfolio were found.
- Same race key and same official/stored result were used for both strategies.
- Dec 22 uses official settlement rows with returned-lane refunds.

## Decision

**Do not adopt or describe this as a profitable improvement.** The selected strategy has a large hit-rate advantage, but its aggregate ROI and profit are slightly worse than the stored baseline, and both strategies are deeply below break-even. The result supports a focused next experiment: preserve the selected main-list hit-rate gain while redesigning backup allocation / longshot retention to recover payout quality. Any new rule must be evaluated on a later untouched period; these five dates are retrospective diagnostics, not an untouched holdout.
