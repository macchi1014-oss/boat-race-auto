# Batch 282: corrected rank-5 replay parity and exploratory lane stratification

Date: 2026-12-27
Branch: `research/multi-team-pilot`
Scope: research-only correction of Batch 281's replay implementation and exploratory subgroup analysis. No production changes.

## Correction to Batch 281

Batch 281's 29.27% exact-ticket parity result was produced by a faulty local reconstruction. It treated all three main-ticket first-place lanes as excluded backup axes. The production ranking logic in `main.py` uses only the first main combination's first-place lane (`main_axis = main[0][1]`) when selecting the three backups. The Batch 280 report's phrase “main axis” is consistent with this singular-axis rule.

Therefore Batch 281's 29.27% comparison against stored live tickets was not a valid parity test of the Batch 280 baseline. Its HOLD conclusion (do not tune/adopt based on an unverified subgroup table) remains prudent, but the stated parity failure is superseded by this correction.

## Corrected reconstruction

Rebuilt the Batch 280 rule from saved `evaluation_details[*].points`:
- Aggregate six-lane points across the five metrics.
- Rank lanes by total score descending, then lane number ascending.
- Enumerate ordered triples from top four; sort by `3*first + 2*second + third` descending, then first/second/third lane ascending.
- Main = first three combinations.
- Backup = first three combinations whose first-place lane differs from the first main combination's first-place lane, excluding main tickets.
- Candidate = preserve main three and first two backups; replace backup #3 with the highest-scoring unused ordered triple from top five containing rank-5 lane.

This reproduces the reported Batch 280 aggregate result to within the four additional settled race rows now present in the current data snapshot.

## Current paired cohort (Dec 1 onward)

- Current valid paired races: 4,197 (Batch 280 report: 4,193).
- Baseline: 712 hits (16.96%), return ¥1,621,020, ROI 64.37%, profit -¥897,180.
- Rank-5 one-slot candidate: 718 hits (17.11%), return ¥1,687,330, ROI 67.01%, profit -¥830,870.
- Paired: candidate-only 89, baseline-only 83, both 629, neither 3,396.
- Net candidate delta: +6 hits and +¥66,310 return; +2.63 ROI points.
- Compared with Batch 280, the paired advantage is the same net +6 hits and +¥66,310 return. Current data contains four more paired races than the report's cohort.

The original Batch 280 date-cluster bootstrap intervals were -0.42 to +0.69 percentage points for hit-rate delta and -1.47 to +6.81 ROI points. Both include zero. These intervals were calculated on the original 4,193-race cohort, not recomputed for the four-row-expanded current snapshot.

## Exploratory rank-5 lane breakdown

The table groups races by the lane number of the fifth-ranked boat. This is exploratory, not a pre-registered decision rule; no multiple-comparison adjustment is applied.

| Rank-5 lane | Races | Baseline hits | Candidate hits | Baseline ROI | Candidate ROI | Hit delta | Return delta |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 474 | 36 (7.59%) | 40 (8.44%) | 43.07% | 55.62% | +4 | +¥35,690 |
| 2 | 685 | 97 (14.16%) | 113 (16.50%) | 56.25% | 59.48% | +16 | +¥13,260 |
| 3 | 714 | 113 (15.83%) | 118 (16.53%) | 88.68% | 91.96% | +5 | +¥14,050 |
| 4 | 765 | 125 (16.34%) | 120 (15.69%) | 53.97% | 51.30% | -5 | -¥12,260 |
| 5 | 788 | 169 (21.45%) | 166 (21.07%) | 66.21% | 74.80% | -3 | +¥40,640 |
| 6 | 771 | 172 (22.31%) | 161 (20.88%) | 70.62% | 65.20% | -11 | -¥25,070 |

## Interpretation and decision

- The corrected replay restores aggregate parity with Batch 280; Batch 281's prior parity failure should not be used as evidence against the method.
- The candidate's aggregate improvement remains small, and the original confidence intervals cross zero.
- Lane-specific effects are mixed: lanes 1–3 improve hit counts, lanes 4–6 do not; return deltas are also mixed. These subgroup patterns may be noise and are not a basis for lane-specific filtering.
- The top-five/rank-5 substitution remains a plausible longshot-rescue hypothesis, but there is no evidence of full-cohort profitability (ROI remains below 100%).

**Decision: HOLD / keep the frozen prospective shadow only.** Do not add rank-5-lane filters or change production tickets. Continue collecting genuinely forward, paired observations and revisit only after sufficient new races and a predeclared comparison.
