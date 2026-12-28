# Batch350 — Backup Blend shadow replay (k=1/2/3)

Date: 2026-12-29 (JST)
Branch: `research/multi-team-pilot`
Scope: retrospective exact-input replay only. No production logic, weights, tickets, stakes, or workflows changed.

## Question

Can the PL probability selector retain its three main tickets while using 1, 2, or 3 of the stored baseline's six tickets as backup candidates, with remaining backup slots filled by the next PL-ranked tickets?

## Data and method

- Research shadow predictions: `data/predictions_probability_shadow.csv`, exact-vector rows only.
- Frozen PL probabilities: each row's stored 120-way `pl_candidate_probabilities_json`; axis is stored `pl_inference_top1_lane`.
- Baseline tickets: same race key's `baseline_main_candidates` and `baseline_backup_candidates` from main `data/predictions.csv`.
- Outcomes: main `data/race_results.csv`.
- Exact join and complete six-ticket availability: 372 races, Dec 27–28, 2026.
- Stake fixed at ¥600/race, six distinct tickets.
- PL main: top three PL-ranked tickets with PL top1 axis.
- For k=1/2/3, preserve those three PL main tickets; append the first k baseline tickets in stored order that are not duplicates; fill remaining slots with highest-ranked PL tickets outside the main axis.
- This is a fixed, post-hoc comparison on a small two-day cohort, not a prospective test. It is vulnerable to sample noise and does not establish future profitability.

## Pooled results (n=372)

| Strategy | Hits | Hit rate | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|
| PL 3+3 | 113 | 30.38% | ¥152,010 | 68.10% | −¥71,190 |
| Stored baseline 3+3 | 68 | 18.28% | ¥153,960 | 68.98% | −¥69,240 |
| Blend k=1 | 114 | 30.65% | ¥160,040 | 71.70% | −¥63,160 |
| Blend k=2 | 115 | 30.91% | ¥171,170 | 76.69% | −¥52,030 |
| Blend k=3 | 113 | 30.38% | ¥166,830 | 74.74% | −¥56,370 |

Net for k=2 is ¥171,170 − (372 × ¥600 = ¥223,200) = −¥52,030.

## Course-mask split

| Mask | n | PL ROI | Baseline ROI | k=1 ROI | k=2 ROI | k=3 ROI |
|---|---:|---:|---:|---:|---:|---:|
| 0/6 | 15 | 27.78% | 0.00% | 27.78% | 14.00% | 14.00% |
| 1–5/6 | 9 | 16.85% | 25.37% | 42.22% | 42.22% | 42.22% |
| 6/6 | 348 | 71.17% | 73.08% | 74.36% | 80.28% | 78.20% |

Partial and 0/6 groups are very small; do not infer stable segment effects. In 6/6, k=2 has the best retrospective result, but ROI remains below break-even.

## Date split

| Date | n | PL hit / ROI | Baseline hit / ROI | k=1 hit / ROI | k=2 hit / ROI | k=3 hit / ROI |
|---|---:|---:|---:|---:|---:|---:|
| Dec 27 | 192 | 59 / 69.66% | 38 / 71.34% | 60 / 78.47% | 61 / 82.12% | 61 / 81.25% |
| Dec 28 | 180 | 54 / 66.44% | 30 / 66.46% | 54 / 64.48% | 54 / 70.90% | 52 / 67.81% |

k=2 ranked best on both pooled ROI and each of these two dates, but two date clusters are far too few to support a deployment decision. No strategy reached 100% ROI.

## Decision

HOLD — k=2 is a research candidate, not an adopted setting. The blended candidates recovered more return than either PL-only or baseline-only in this small exact-input cohort, while retaining nearly all of PL's hit rate. However, all strategies remain unprofitable at the fixed ¥600 stake, and the two-day retrospective sample is not a forward validation.

Next gate:
1. Freeze k=2 without changing production.
2. Evaluate on a fresh chronological cohort only after its outcomes settle.
3. Report paired hit/ROI changes, date-cluster uncertainty, high-payout contribution, and course-mask controls.
4. Require sustained improvement in both hit rate and ROI; do not tune k again on this holdout.
