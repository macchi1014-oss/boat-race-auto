# Batch 310 — Dec22–25 main/backup contribution audit

## Scope and decision

Research-only decomposition of the same 647-race Dec22–25 retrospective shadow cohort used in Batches 307–309. This is not an independent holdout or prospective blind test. No production files, weights, ticket selection, staking, or scheduling were changed.

Decision: retain both three-ticket groups in shadow testing. The selected model's main group supplies most hits, but the backup group contributes a material additional share of exact trifecta hits. Neither group nor the combined six-ticket set is profitable in this cohort. Do not remove or reweight backup tickets based on this four-day sample.

## Immutable inputs and reconstruction

- Branch: `research/multi-team-pilot`
- Parent branch head: `b3cfe115fae1682991bb4ccba77db5b6a0d2189f`
- Race snapshots:
  - Dec22: `895156ded43bbcdee5ff18523bc6a8594f47ae38`
  - Dec23: `69620ae638664d9dca292574a49eafdc04b34f5a`
  - Dec24: `38fae4c7f34d91332e5cd7e5c88bb219f2abbc2a`
  - Dec25: `f08941dac0ab77bcfae88c22aa2710d4020eaa29`
- Dec22 baseline and selected main/backup tickets use the corresponding `data/predictions.csv` rows.
- Dec23–25 baseline main/backup tickets are reconstructed from the latest pre-deadline snapshot's stored weighted metric points using the audited rank-points ticket-generation method; selected main/backup tickets use the stored latest pre-deadline snapshot.
- Settled outcomes and payouts: `data/race_results.csv`
- Each group contains three ¥100 exact ordered trifecta tickets per race, so the group stake is ¥300 per race. Each race can produce at most one winning trifecta combination; main and backup groups are disjoint by their first-place axis.

## Main and backup results

| Group | Races | Hits | Hit rate | Return | Stake | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline main | 647 | 64 | 9.89% | ¥84,780 | ¥194,100 | 43.68% | -¥109,320 |
| Baseline backup | 647 | 44 | 6.80% | ¥114,420 | ¥194,100 | 58.95% | -¥79,680 |
| Selected main | 647 | 159 | 24.57% | ¥140,630 | ¥194,100 | 72.45% | -¥53,470 |
| Selected backup | 647 | 62 | 9.58% | ¥137,690 | ¥194,100 | 70.94% | -¥56,410 |

The selected six-ticket total is 221 hits (34.16%) and ¥278,320 return on ¥388,200 stake (71.70% ROI). The two groups' hits sum exactly to 221 because a single exact trifecta result cannot match tickets with different first-place axes.

Selected main contributes 159/221 (71.95%) of the six-ticket hits. Selected backup contributes 62/221 (28.05%), or an additional 9.58 percentage points of race-level hit rate. Backup therefore has a measurable role in coverage, even though it is not profitable on its own.

## Selected group stability by date

| Date | Races | Main hits | Main hit rate | Main ROI | Backup hits | Backup hit rate | Backup ROI |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dec22 | 144 | 39 | 27.08% | 77.29% | 19 | 13.19% | 99.35% |
| Dec23 | 168 | 43 | 25.60% | 76.21% | 12 | 7.14% | 64.33% |
| Dec24 | 168 | 41 | 24.40% | 70.95% | 15 | 8.93% | 52.34% |
| Dec25 | 167 | 36 | 21.56% | 66.01% | 16 | 9.58% | 71.80% |

- Selected main hit rate remained above 21% on all four dates, but main ROI remained below break-even on every date.
- Backup hit rate ranged from 7.14% to 13.19%; backup ROI was highest on Dec22 and fell on Dec23–24 before recovering somewhat on Dec25.
- The backup contribution is not driven by one isolated date: it recorded 12–19 hits on each date.
- Backup's return is payout-sensitive; the four-date ROI is not evidence of positive expected value.

## Interpretation and limitations

- This analysis reuses the same four calendar dates and underlying source snapshots as Batches 307–309. It is a decomposition, not new validation.
- Dec22 has stored baseline main/backup ticket fields; Dec23–25 baseline tickets are code-faithful reconstructions, not independent stored-output equality checks.
- Four days are insufficient to tune the main/backup allocation, venue-specific rules, or confidence thresholds.
- Overall selected ROI remains 71.70%; main ROI 72.45%; backup ROI 70.94%. All are below 100%.
- Do not promote to production or change the six-ticket allocation from this result.

## Next test

On a new prospective window, freeze main and backup tickets separately before the race deadline. Evaluate per-group hit rate, ROI, payout concentration, daily stability, and incremental backup coverage (races hit by backup but missed by main). Keep the 3+3 allocation unchanged until that independent test supports a change.
