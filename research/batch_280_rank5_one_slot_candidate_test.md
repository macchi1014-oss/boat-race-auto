# Batch 280: rank-5 candidate one-slot replacement test

Date: 2026-12-27
Scope: research-only retrospective audit; no production scorer, ticket policy, stake, or schedule changes.

## Question

The top-four candidate pool contains all actual first-through-third finishers in only 1,792/4,193 races (42.7%), and only 136/658 (20.7%) in the 10,000-yen-plus payout group. Test whether a fifth-ranked boat can be introduced through one backup-slot replacement without changing the main three tickets.

## Data and leakage controls

- Source: `data/predictions.csv` joined to `data/race_results.csv` by date, venue, and race.
- Period: 2026-12-01 onward.
- Included only predictions with `generated_at < closed_at`.
- Valid paired races: 4,193.
- Six-lane score: sum of `evaluation_details[*].points[lane]`; rank lanes by descending score, ties by ascending lane number.
- Baseline construction mirrors the existing third-position research: rank all ordered triples from the top four by `3*first_score + 2*second_score + third_score`; take the top three as main, then the first three backups whose first-place axis differs from the main axis.
- Candidate construction leaves the main three and first two backups unchanged, then replaces the third backup with the highest-scoring unused ordered triple from the top five that contains the fifth-ranked boat. This is a one-ticket substitution, not a larger ticket budget.
- All six tickets are staked at 100 yen each (600 yen/race).
- This is retrospective candidate screening, not a frozen prospective test.

## Results

| Policy | Hits / races | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Baseline top-four pool | 711 / 4,193 | 16.96% | ¥1,617,430 | 64.29% | -¥898,370 |
| Replace backup #3 with best rank-5 ticket | 717 / 4,193 | 17.10% | ¥1,683,740 | 66.93% | -¥832,060 |

Paired outcomes:
- Candidate-only hits: 89
- Baseline-only hits: 83
- Both hit: 628
- Neither hit: 3,393
- Net: +6 hits (+0.14 percentage points), +¥66,310 return (+2.64 ROI points).

A 20,000-resample paired calendar-date cluster bootstrap (27 date clusters) gives:
- Hit-rate delta 95% interval: -0.42 to +0.69 percentage points.
- ROI delta 95% interval: -1.47 to +6.81 percentage points.

Both intervals include zero. The observed lift is therefore not statistically decisive.

Removing the single date with the largest positive paired return contribution (2026-12-15, +¥29,420) leaves:
- Baseline: 688/4,037 hits (17.04%), ROI 64.51%.
- Candidate: 692/4,037 hits (17.14%), ROI 66.03%.
- Difference remains positive but small: +4 hits, +1.52 ROI points.

In the 658 races with payout at least ¥10,000:
- Baseline: 28 hits (4.26%), return ¥430,890, ROI 109.14%.
- Candidate: 32 hits (4.86%), return ¥489,620, ROI 124.02%.
This subgroup is exploratory and is not evidence of overall profitability; the full cohort remains substantially below 100% ROI.

## Interpretation and decision

The fifth-ranked boat may be a useful longshot-rescue candidate for one backup slot. The full-cohort lift is small, bootstrap intervals cross zero, and the policy was evaluated on the same historical window used to develop the idea.

**Decision: HOLD / prospective shadow only.** Do not adopt the replacement or alter live predictions. Freeze the exact one-slot rule and evaluate it on new, chronological races before any further tuning. Preserve the current three main tickets and two highest-ranked backups in the test so the comparison isolates only the sixth ticket.
