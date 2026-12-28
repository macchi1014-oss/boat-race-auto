# Batch342 — Partial-course paired ticket replay and fallback validation

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: settled 1–5/6 course-known rows; exact same-race comparison of raw PL shadow tickets versus the established rank-points tickets. Diagnostic only.

## Frozen source snapshot
- `data/predictions_probability_shadow.csv` SHA: `a143ecd060dc2b926b9aadde976b0c48d2fba54e`
- `data/results_probability_shadow.csv` SHA: `5c677ce81cf57eb79a72c32a5f22696547c51d4b`
- `data/predictions.csv` SHA: `e8b1651ab25ab2c2e649f2a68bb362e0ed8f7ca8`
- Exact join key: date + stadium_number + race_number.
- Settled partial-input cohort: 292 races, Dec 5–21, 2026.
- For each race, raw PL tickets came from the probability-shadow row; baseline tickets came from the ordinary predictions row; both were checked against the same winning combination and payout.
- Fixed stake: ¥600 per six-ticket set. ROI = sum of winning payout / (n × ¥600).

## Paired comparison: all partial inputs (1–5 known courses)
| Strategy | Races | Hits | Hit rate | Return | ROI |
|---|---:|---:|---:|---:|---:|
| Raw pairwise PL | 292 | 20 | 6.85% | ¥58,740 | 33.50% |
| Rank-points baseline | 292 | 41 | 14.04% | ¥113,080 | 64.57% |

Paired hit discordance:
- Raw PL only: 15 races.
- Baseline only: 36 races.
- Both hit: 5 races.
- Neither hit: 236 races.

The rank baseline produced 21 more hits on the exact same 292 races and recovered ¥54,340 more. Both strategies were below break-even; this is a relative comparison, not a claim of profitability.

## Breakdown by course-known count
| Known | n | Raw PL hit | Baseline hit | Raw PL ROI | Baseline ROI |
|---|---:|---:|---:|---:|---:|
| 1 | 68 | 7.35% | 14.71% | 15.66% | 86.42% |
| 2 | 52 | 1.92% | 13.46% | 2.02% | 130.61% |
| 3 | 54 | 3.70% | 14.81% | 11.85% | 44.48% |
| 4 | 71 | 8.45% | 15.49% | 57.32% | 43.52% |
| 5 | 47 | 12.77% | 10.64% | 83.01% | 14.79% |

The baseline is not uniformly better in every subgroup (4/6 and 5/6 ROI are exceptions), but it has a higher hit rate in 1–4 known-course strata and wins on the pooled paired cohort. Small subgroup samples and payout variance mean no lane-specific or count-specific exception should be adopted from this table.

## Relationship to the extreme probability tail
Batch341 found 87 settled rows with stored six-ticket probability between 80% and 100%; all belonged to partial-course input counts 2–4, and only 3/87 (3.45%) hit. Batch202 independently identified the same broader partial-input failure regime. The paired replay here confirms that the raw PL ticket set itself underperformed the rank baseline on the 292-race partial cohort; this is not merely a calibration-label mismatch.

## What is and is not established
Established:
1. Partial course input is a distinct failure regime for raw PL ticket selection in this historical cohort.
2. On the same 292 races, the rank-points baseline had materially higher hit rate and ROI.
3. The 80–100% six-ticket probability tail is unsafe to interpret as confidence when course_known_count is 1–5.

Not established:
1. The exact root cause inside feature construction or training distribution.
2. That rank baseline is profitable in partial-input races (its pooled ROI was only 64.57%).
3. That a particular missing lane or course-known count should get a special rule.
4. Any prospective benefit after Dec21; this is a retrospective paired replay.

## Decision
**HOLD raw PL for partial course input; retain the research-only rank-points fallback.** The paired evidence is materially stronger than the prior 53-row fallback subset, but both methods remain negative ROI overall in this regime. Do not promote or change production. Keep 0/6 and 6/6 model paths separate; no feature weights, confidence calibration, stakes, or ticket-selection rules are changed.

## Next diagnostic
Inspect the training/inference feature distribution specifically for 1–5 known-course races, including exact missing masks where available, then test a frozen fallback rule on a genuinely later untouched cohort. Preserve raw PL candidates separately from selected fallback candidates in future rows so the comparison remains auditable.
