# Batch 290 — timestamp-gated preview course replay artifact readout

## Status
- Run: 52119833619
- Artifact: preview-course-replay-output (ID 17980870199)
- Artifact saved successfully before research-branch publishing.
- Replay and identical paired-cohort validation succeeded.
- Live prediction logic was not changed.
- The artifact contains 34 paired races, not the 2,510-race cohort described in the earlier run log. These are different data snapshots/cohorts and must not be conflated.

## Frozen method and safety checks
- Four policies: baseline, strict snapshot-course raw ST, timestamp-gated preview-course raw ST, timestamp-gated preview-course k=5 ST.
- Same 34 race keys for all four policies.
- Chronological prior-date features; same-day results excluded.
- Preview course accepted only for 1–6 with capture timestamp and positive minutes before deadline.
- No lane fallback.
- Current race results used only for evaluation.
- Six tickets x ¥100 hypothetical stake per race.

## Results (34 paired races)
| Policy | Hits | Hit rate | Return | Stake | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 7/34 | 20.59% | ¥7,870 | ¥20,400 | 38.58% | -¥12,530 |
| Snapshot-course raw ST | 8/34 | 23.53% | ¥8,520 | ¥20,400 | 41.76% | -¥11,880 |
| Preview-course gated raw ST | 8/34 | 23.53% | ¥8,520 | ¥20,400 | 41.76% | -¥11,880 |
| Preview-course gated k=5 | 9/34 | 26.47% | ¥9,410 | ¥20,400 | 46.13% | -¥10,990 |

## Paired differences vs baseline
| Policy | Candidate-only hits | Baseline-only hits | Both | Neither | Net hits | Return delta |
|---|---:|---:|---:|---:|---:|---:|
| Snapshot-course raw ST | 1 | 0 | 7 | 26 | +1 | +¥650 |
| Preview-course gated raw ST | 1 | 0 | 7 | 26 | +1 | +¥650 |
| Preview-course gated k=5 | 2 | 0 | 7 | 25 | +2 | +¥1,540 |

Exploratory date-cluster bootstrap (20,000 paired resamples; 34 date clusters):
- Raw ST vs baseline: hit-rate delta 95% interval 0.00 to +8.82 percentage points; ROI delta 0.00 to +9.56 points.
- k=5 vs baseline: hit-rate delta 95% interval 0.00 to +14.71 points; ROI delta 0.00 to +19.46 points.
- Very small sample and sparse wins; intervals are unstable and do not establish generalizable uplift.

## Interpretation and decision
- Raw ST shows a small positive point estimate; preview-course and snapshot-course raw ST are identical on this cohort.
- k=5 has the highest point estimates in this tiny cohort, but this conflicts with the larger earlier 2,510-race historical aggregate where k=5 materially underperformed. Do not select it based on 34 races.
- All four policies have ROI far below 100%.
- Decision: HOLD / continue prospective shadow only. No production adoption, no scoring or staking changes.
- Priority next: explain why the current replay produced only 34 paired races while the earlier computation log reported 2,510; reconcile input snapshot/date coverage, then rerun on a verified fixed cohort and retain the artifact as well as branch output.
