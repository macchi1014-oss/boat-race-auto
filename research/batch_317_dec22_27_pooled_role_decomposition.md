# Batch 317 — Dec22–27 pooled paired shadow and role decomposition

## Scope and provenance

This is a pooled descriptive reconciliation of two already-reported, non-overlapping calendar windows:
- Dec22–25: Batch307–310, 647 settled races.
- Dec26–27: Batch311, 336 settled races.
- Combined: 983 settled races across six dates.

The source windows and their reconstruction methods are documented in:
- `research/batch_307_dec22_25_baseline_reconstruction.md`
- `research/batch_310_dec22_25_main_backup_contribution.md`
- `research/batch_311_dec26_27_main_snapshot_recovery.md`

This pooling does not create a new independent holdout. It summarizes the same six dates and inherits the source-window limitations: Dec22 stored baseline ticket equality was directly checked; Dec23–27 baseline is reconstructed from pre-deadline snapshots using the audited rank-points algorithm. Dec22–27 selected tickets are stored or snapshot-frozen pre-deadline tickets. Retrospective shadow only.

## Combined six-day outcome

One ¥100 ticket per combination; six tickets per race; stake ¥600 per race. Hit means at least one exact ordered trifecta hit.

| Set | Races | Hits | Hit rate | Return | Stake | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rank baseline | 983 | 174 | 17.70% | ¥353,980 | ¥589,800 | 60.02% | −¥235,820 |
| Selected stored tickets | 983 | 317 | 32.25% | ¥423,680 | ¥589,800 | 71.83% | −¥166,120 |

Selected-ticket delta:
- Hit rate: +14.55 percentage points.
- ROI: +11.82 percentage points.
- Return uplift: ¥69,700 on the same stake.
- Loss narrowed by ¥69,700, but the combined selected set remains ¥166,120 below break-even.

## Paired race outcomes

| Paired outcome | Races |
|---|---:|
| Selected hit, baseline missed | 193 |
| Baseline hit, selected missed | 50 |
| Both hit | 124 |
| Neither hit | 616 |
| Total | 983 |

Selected-only wins exceed baseline-only wins by 143 races. This is a descriptive paired difference, not a prospective estimate.

## Main and backup role decomposition

Each role has three ¥100 tickets per race, giving ¥300 stake per role per race.

| Role | Hits | Hit rate | Return | Stake | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|
| Baseline main | 100 | 10.17% | ¥155,260 | ¥294,900 | 52.65% | −¥139,640 |
| Selected main | 229 | 23.30% | ¥225,670 | ¥294,900 | 76.52% | −¥69,230 |
| Baseline backup | 74 | 7.53% | ¥198,720 | ¥294,900 | 67.39% | −¥96,180 |
| Selected backup | 88 | 8.95% | ¥198,010 | ¥294,900 | 67.14% | −¥96,890 |

Role interpretation:
- The main group accounts for most of the pooled hit-rate improvement: selected main has 129 more hits than baseline main, while selected backup has 14 more hits than baseline backup.
- Main ROI improves by 23.88 percentage points but remains negative in absolute terms.
- Backup ROI is effectively unchanged (−0.25 percentage points) and remains negative. It still contributes 88 exact hits, so deleting it would reduce coverage; however, this sample does not show that its present construction improves return.
- The selected backup group returned ¥710 less than baseline backup despite 14 more hits. Its additional hits did not translate into additional payout.

## Date stability

Selected hit rate exceeded baseline on all six dates in the source windows. Selected ROI exceeded baseline on four of six dates; it was lower on Dec25 and Dec27. ROI remained below 100% for both pooled sets and all role-level pooled groups.

## Decision and next experiment

1. Keep the six-ticket main+backup architecture in shadow; do not promote it to production.
2. Prioritize a backup-role experiment independently of main. Preserve the current three backup tickets as a frozen control, and test one clearly specified alternative backup construction without changing the main set.
3. Score paired incremental backup coverage, backup-only hits, payout distribution, per-day ROI, and total six-ticket ROI. Use a new prospective frozen window; do not tune against these six dates.
4. Do not optimize venue-specific weights from this six-day sample.

No production prediction code, weights, ticket selection, staking, or schedule changed.
