# Batch 311 — Dec26–27 main-branch snapshot recovery and paired shadow audit

## Scope and decision

Research-only recovery of race-level snapshots that were present on `main` but had not been copied into `research/multi-team-pilot`. This corrects the source-coverage conclusion in Batch 306: Dec26–27 identity snapshots were missing from the research branch's copy, not from the repository's main branch.

No model, production code, ticket selection, staking, schedule, or workflow was changed. The comparison is a retrospective evaluation of tickets frozen in pre-deadline snapshots; it is not a prospective deployment test. **Decision: HOLD; retain the selected and rank-points sets in shadow only.**

## Immutable inputs

- Source branch: `main`
- `main.py` blob SHA: `fb4249eaa9437c7883ddfbad23abf6767a83a79d`
- `data/race_results.csv` blob SHA: `cb5eb18403faf816e8833c0673805f8bd601eeac`
- `data/snapshots/race/20261226.part000.jsonl` blob SHA: `bbe3838319afc1123534707140d9483271cdab13`
- `data/snapshots/race/20261227.part000.jsonl` blob SHA: `87b570585eb54a8b9b8acd47b77d020be3e3683a`
- Pending Dec28 source: `data/snapshots/race/20261228.part000.jsonl` blob SHA `3b913d73d2e00dc4355e9b36f6058fa6978f4c2c` (180 race keys; not evaluated because results were not yet settled in the source results file).

## Coverage and eligibility

| Date | Snapshot events | Unique race keys | Settled joins used | Excluded without settled result |
|---|---:|---:|---:|---:|
| 2026-12-26 | 587 | 156 | 144 | 12 |
| 2026-12-27 | 703 | 192 | 192 | 0 |
| Total | 1,290 | 348 | 336 | 12 |

For each race, the latest snapshot was selected only if `captured_at < closed_at`, all six racer entries and racer IDs were present, and both three-ticket groups were present and valid. Every evaluated race had six distinct selected tickets (three main, three backup). The median time from the selected snapshot to deadline was 6.98 minutes on Dec26 and 7.15 minutes on Dec27. The twelve Dec26 races without a settled result were excluded; no result or ticket was inferred for them.

## Baseline reconstruction

The established rank-points baseline was reconstructed from the same snapshot's stored `prediction.evaluation_details` using the audited `main.py` algorithm:

1. Sum the stored per-metric weighted points for each lane.
2. Rank lanes by total points, breaking ties by lane number; retain the top four.
3. Score ordered three-lane permutations as `3 × first + 2 × second + third`, with the code's lane-number tie-break.
4. Use the top three permutations as main tickets.
5. Build backup tickets from the remaining ranked permutations, excluding the main first-place axis and exact tickets already in the main set.

The selected set is the six tickets stored in the latest pre-deadline snapshot. Results were joined by date, stadium, and race number. One ¥100 ticket per combination means ¥600 stake per race; return is the exact trifecta payout when any ticket in the six-ticket set hits. No refunds or rebates are included.

## Paired results

| Date | Races | Rank baseline hits | Baseline hit rate | Baseline return | Baseline ROI | Selected hits | Selected hit rate | Selected return | Selected ROI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dec26 | 144 | 28 | 19.44% | ¥72,600 | 84.03% | 47 | 32.64% | ¥85,100 | 98.50% |
| Dec27 | 192 | 38 | 19.79% | ¥82,180 | 19.79% | 49 | 25.52% | ¥60,260 | 52.31% |
| Total | 336 | 66 | 19.64% | ¥154,780 | 76.78% | 96 | 28.57% | ¥145,360 | 72.10% |

Total stake was ¥201,600. Rank baseline profit was -¥46,820; selected-ticket profit was -¥56,240. Selected hit rate improved by 8.93 percentage points, but selected ROI was 4.67 points lower. Selected hit rate was higher on both dates; selected ROI was higher on Dec26 and lower on Dec27.

Paired race outcomes:
- Selected hit, baseline missed: 50
- Baseline hit, selected missed: 20
- Both hit: 46
- Neither hit: 220

The selected hit advantage is therefore not only a few extra coincident wins. However, the return advantage did not follow.

## Main and backup contribution

Each group stakes ¥300 per race (three ¥100 tickets).

| Group | Hits | Hit rate | Return | Stake | ROI |
|---|---:|---:|---:|---:|---:|
| Rank baseline main | 36 | 10.71% | ¥70,480 | ¥100,800 | 69.92% |
| Rank baseline backup | 30 | 8.93% | ¥84,300 | ¥100,800 | 83.63% |
| Selected main | 70 | 20.83% | ¥85,040 | ¥100,800 | 84.37% |
| Selected backup | 26 | 7.74% | ¥60,320 | ¥100,800 | 59.84% |

The selected main group supplied most of the hit-rate gain. The selected backup group had fewer hits than the rank baseline backup group and materially lower ROI. This is a reason to keep measuring the two groups separately, not to remove backup tickets based on only two dates.

## Payout concentration sensitivity

Capping each race's selected return at ¥10,000 gives 71.26% ROI; a ¥20,000 cap gives 72.10%, the same as uncapped at the displayed precision. The selected set's lower ROI versus baseline is therefore not explained solely by one extreme payout.

## Data-pipeline finding

The main branch contained the Dec26–28 `data/snapshots/race/` files, while the research branch's audit had only inspected its own copied race-snapshot directory. The current `near-deadline-snapshot.yml` same-cycle research step copies date-partitioned files from `data/snapshots/official` into `research-engine/data/snapshots/official`; it does not copy `data/snapshots/race`. This explains why the main-branch race snapshots were invisible to the earlier research-branch-only audit. It is a branch synchronization gap, not evidence that the main capture source stopped.

The Dec28 race file contains 180 unique race keys and six racer IDs/ticket sets per row, but is pending settlement and is not included in performance figures. The Dec28 official exhibition capture was a separate issue: the official page loaded for seven in-window races, but all three preview fields were blank at that capture time, so zero official preview records were saved. That must not be confused with missing race identity/ticket snapshots.

## Interpretation and next decision

- The selected set raised exact-trifecta hit rate on both dates, but remained unprofitable overall and lost more money than the rank baseline over the combined sample.
- Selected ROI fell sharply on Dec27; two days are insufficient to establish a durable return improvement.
- The selected main group is the clearest source of hit-rate lift; selected backup contribution is weaker in this window.
- Do not tune weights, alter ticket counts, or promote a model from this two-day sample.
- Preserve the exact source SHAs and frozen pre-deadline snapshots. Add Dec28 only after result settlement and a key/timestamp reconciliation. Future research imports should copy the race snapshot partitions as well as official preview partitions, but that workflow change is not applied here.
