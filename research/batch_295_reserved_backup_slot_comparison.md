# Batch 295: Reserved baseline backup slot comparison

## Status
Research-only retrospective comparison. No live predictions, main.py, ticket policy, stake, or production workflows were modified. This is not a confirmatory test: the three reserve choices were compared on the same Dec 18–27 holdout, and reserve_backup_3 was the best observed option. Choosing it after viewing this holdout creates selection bias. Freeze it only as a prospective research candidate.

## Candidate construction
Source script: `role_backup_hybrid_holdout.py`.
- Role-specific weights were selected on prior training dates only: `0.5|0.5|1.0`.
- Start with the five highest-ranked role-specific tickets.
- Add one selected baseline backup ticket (backup slot 1, 2, or 3).
- If that reserved ticket already occurs in the first five, use the sixth role-specific ticket instead.
- Enforce six unique tickets at ¥100 each.
- Compare on identical 461-race cohort, Dec 18–27, 2026, 10 dates.
- Baseline is the original three main + three backup tickets.

## Overall holdout metrics
| Policy | Hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Baseline | 85/461 | 18.44% | ¥157,550 | 56.96% | -¥119,050 |
| Role-specific six | 101/461 | 21.91% | ¥157,590 | 56.97% | -¥119,010 |
| Reserve baseline backup 1 | 96/461 | 20.82% | ¥144,610 | 52.28% | -¥131,990 |
| Reserve baseline backup 2 | 97/461 | 21.04% | ¥155,650 | 56.27% | -¥120,950 |
| Reserve baseline backup 3 | 101/461 | 21.91% | ¥173,530 | 62.74% | -¥103,070 |

Reserve backup 3 equals the role-specific six hit count and adds ¥15,940 return compared with role-specific six. Versus baseline, it adds 16 net hits and ¥15,980 return.

## Paired outcomes vs baseline
| Candidate | Candidate-only hits | Baseline-only hits | Both | Neither | Return delta |
|---|---:|---:|---:|---:|---:|
| Role-specific six | 31 | 15 | 70 | 345 | +¥40 |
| Reserve backup 1 | 27 | 16 | 69 | 349 | -¥12,940 |
| Reserve backup 2 | 25 | 13 | 72 | 351 | -¥1,900 |
| Reserve backup 3 | 27 | 11 | 74 | 349 | +¥15,980 |

## Actual payout band decomposition
| Policy | >=¥10,000 hits / return | <¥10,000 hits / return |
|---|---:|---:|
| Baseline | 2 / ¥34,790 | 83 / ¥122,760 |
| Role-specific six | 1 / ¥12,240 | 100 / ¥145,350 |
| Reserve backup 1 | 1 / ¥12,240 | 95 / ¥132,370 |
| Reserve backup 2 | 2 / ¥29,450 | 95 / ¥126,200 |
| Reserve backup 3 | 2 / ¥29,820 | 99 / ¥143,710 |

Reserve backup 3 restored the baseline count of two hits in the >=¥10,000 band while retaining 99 sub-¥10,000 hits. It did not preserve all high-payout return: ¥29,820 vs baseline ¥34,790. All policies remain below break-even ROI.

## Uncertainty
Paired date-cluster bootstrap, 20,000 resamples, only 10 date clusters, reserve candidates vs baseline:
- Reserve backup 1: hit-rate delta 95% CI [0.00, +5.42] pp; ROI delta [-27.87, +20.06] pp.
- Reserve backup 2: hit-rate delta 95% CI [0.00, +5.72] pp; ROI delta [-23.88, +22.23] pp.
- Reserve backup 3: hit-rate delta 95% CI [+1.13, +6.33] pp; ROI delta [-15.13, +27.35] pp.
The ROI intervals are very wide and include no improvement. Because the best reserve slot was identified by comparing all three on this same holdout, the reserve_backup_3 interval is optimistic as a selection result and is not independent confirmation.

## Decision
**Freeze reserve_backup_3 as a prospective research candidate only.** It is the most promising of these three reserve-slot variants on this retrospective slice, but it is not proven profitable or robust. Do not adopt in production. The next valid test must generate and save the frozen candidate before race close, keep baseline and role-specific controls on the same races, then evaluate only after results settle. Do not change the reserved slot based on incoming outcomes. Report paired hit rate, ROI, payout bands, and date-cluster uncertainty. Accumulate additional dates before any adoption decision.

## Source and reproducibility
- Main-branch script: `role_backup_hybrid_holdout.py`.
- Workflow: `.github/workflows/role-backup-hybrid-holdout.yml`.
- Successful run: `52124324063` (both replay and publish jobs succeeded).
- Published output: `research/role_backup_hybrid_holdout.json` and `.csv` on `research/multi-team-pilot`.
- Source role-specific weights: `0.5|0.5|1.0`.
