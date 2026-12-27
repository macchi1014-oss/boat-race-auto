# Batch 307 — Dec22–25 baseline reconstruction and four-day shadow comparison

## Scope and decision

Research-only retrospective comparison. No production files, weights, ticket selection, staking, or scheduling were changed. This result is not a live deployment recommendation.

The previous reconstruction audit compared the latest snapshot event with the CSV's baseline tickets. That was not a like-for-like comparison: each race has multiple snapshot events, and the event matching the prediction row's stored evaluation details may be earlier than the latest event. The corrected procedure matches the Dec22 CSV evaluation_details to the corresponding snapshot event before checking baseline reconstruction.

## Immutable inputs

- Branch: `research/multi-team-pilot`
- `main.py` blob SHA: `2a9b70ee991fedf94e7fbdc16e8f758658e4bd56`
- `data/predictions.csv` blob SHA: `a153ae8029811d4ba244c99a67b5f156bd86cd1c`
- `data/race_results.csv` blob SHA: `fbf977225009e0bb803b47fe58630637b07d385b`
- Race snapshot blobs:
  - Dec22: `895156ded43bbcdee5ff18523bc6a8594f47ae38`
  - Dec23: `69620ae638664d9dca292574a49eafdc04b34f5a`
  - Dec24: `38fae4c7f34d91332e5cd7e5c88bb219f2abbc2a`
  - Dec25: `f08941dac0ab77bcfae88c22aa2710d4020eaa29`

## Snapshot and result coverage

| Date | Snapshot events | Unique races | Settled result joins |
|---|---:|---:|---:|
| 2026-12-22 | 598 | 144 | 144 |
| 2026-12-23 | 678 | 168 | 168 |
| 2026-12-24 | 635 | 168 | 168 |
| 2026-12-25 | 180 | 180 | 167 |
| Total | 2,091 | 660 | 647 |

Dec25's 13 races without a settled result are excluded. Latest snapshot event used for Dec23–25 was captured before its race deadline in every evaluated race.

## Baseline reconstruction check

The baseline algorithm was reconstructed from the research-branch `main.py` logic:
1. Sum the stored per-metric weighted `evaluation_details.points` for each lane.
2. Rank lanes by total score, breaking ties by lane number.
3. Keep the top four lanes.
4. Rank all ordered three-lane permutations by `3 × first + 2 × second + third`, then the code's lane-number tie-break.
5. Select the top three main tickets; select three backup tickets with a different first-place axis.

Important serialization detail: snapshot `prediction.evaluation_details` is stored as a JSON string, so it must be parsed before reconstruction.

Dec22 validation:
- 144/144 prediction rows joined to 144 unique race keys.
- 491 snapshot events had evaluation details exactly matching the corresponding CSV row.
- Every one of the 144 races had at least one matching snapshot event.
- Using a matching event for each race, reconstructed baseline main tickets matched `baseline_main_candidates` in 144/144 races; reconstructed backup tickets matched `baseline_backup_candidates` in 144/144 races.

This resolves the earlier apparent 492/598 discrepancy: 598 is the number of snapshot events, not the number of distinct races. Comparing only each race's latest snapshot to a CSV row can compare different prediction states. The correct Dec22 reconstruction check is 144/144 race-level matches.

## Four-day comparison

One ticket is 100 yen; six tickets per race (three main + three backup) cost 600 yen. Hit rate means at least one of the six tickets matched the exact ordered trifecta. Return counts the payout for a matching ticket. No refunds or rebates are included.

| Date | Races | Baseline hits | Baseline hit rate | Baseline return | Baseline ROI | Selected-ticket hits | Selected hit rate | Selected return | Selected ROI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dec22 | 144 | 30 | 20.83% | ¥45,030 | 52.12% | 58 | 40.28% | ¥76,310 | 88.32% |
| Dec23 | 168 | 25 | 14.88% | ¥44,760 | 44.40% | 55 | 32.74% | ¥70,830 | 70.27% |
| Dec24 | 168 | 23 | 13.69% | ¥34,210 | 33.94% | 56 | 33.33% | ¥62,140 | 61.65% |
| Dec25 | 167 | 30 | 17.96% | ¥75,200 | 75.05% | 52 | 31.14% | ¥69,040 | 68.90% |
| Total | 647 | 108 | 16.69% | ¥199,200 | 51.31% | 221 | 34.16% | ¥278,320 | 71.70% |

Total stake for 647 races: ¥388,200.
- Baseline profit: -¥189,000.
- Selected-ticket profit: -¥109,880.
- Selected tickets improved hit rate by 17.47 percentage points and ROI by 20.39 percentage points in this retrospective sample, but both approaches remained substantially below break-even.

## Interpretation and limitations

- The Dec22 baseline is directly checked against the CSV's stored baseline ticket fields.
- Dec23–25 baseline tickets are reconstructed from the latest available pre-deadline snapshot using the audited `main.py` scoring and ticket-generation rules; no equivalent per-race baseline ticket CSV rows were available for those dates. Treat those three days as a code-faithful reconstruction, not a separate stored-output equality check.
- Selected-ticket values for Dec22 come from the CSV; Dec23–25 use the latest pre-deadline snapshot's stored selected tickets. This is a retrospective shadow comparison, not a prospective blind test.
- Only four calendar dates are covered. The results do not establish stable out-of-sample performance, positive expected return, or suitability for real-money use.
- Dec26–27 remain excluded because the necessary race-level participant identity snapshots are unavailable in the audited source set.
- Do not tune weights or promote any model from this result. Next step: preserve this reconstruction method, obtain a longer untouched prospective window with complete race identity snapshots, and separately verify the exact source state for each date before calculating adoption metrics.
