# Batch 292 — Role-specific ticket holdout decomposition

## Purpose
Decompose the training-selected role-specific ticket-ordering candidate on the frozen holdout (2026-12-18 through 2026-12-27) to determine whether its hit-rate gain preserves high-payout coverage and whether gains accrue to the main three or backup three. Research only; no live prediction changes.

## Frozen selection and evaluation
- Candidate selected on training dates only: position weights `0.5|0.5|1.0`.
- Selection rule in the existing evaluator: training hit percentage, then hypothetical ROI, then second/third-position coverage.
- Holdout: 461 paired races across 10 dates.
- Six unique tickets per race, ¥100 each (¥600 assumed stake).
- Baseline tickets are the current saved main 3 + backup 3.
- Candidate tickets are the six highest-scoring ordered triples from the same fixed top-four racer pool; candidate's first three are treated as main and next three as backup for decomposition.
- Same-day results are excluded from features. No live files or prediction logic were changed.

## Overall paired result
| Metric | Baseline | Role-specific candidate | Difference |
|---|---:|---:|---:|
| Hits | 85/461 | 101/461 | +16 |
| Hit rate | 18.44% | 21.91% | +3.47 pp |
| Return | ¥157,550 | ¥157,590 | +¥40 |
| ROI | 56.96% | 56.97% | +0.01 pp |
| Profit | -¥119,050 | -¥119,010 | +¥40 |

Paired outcomes: candidate-only hits 31, baseline-only hits 15, both 70, neither 345.

Date-cluster paired bootstrap (20,000 resamples; 10 date clusters):
- Hit-rate delta 95% interval: +0.87 to +6.41 percentage points.
- ROI delta 95% interval: -25.31 to +24.45 percentage points.

The hit-rate interval is positive in this small set of date clusters, but the ROI interval is very wide and crosses zero. This is not evidence of profitability.

## High-payout versus lower-payout decomposition
Payout bands are based on the race's winning trifecta payout, not a forecast made by the candidate.

| Winning payout band | Races | Baseline hits | Candidate hits | Baseline ROI | Candidate ROI | Return difference |
|---|---:|---:|---:|---:|---:|---:|
| ¥10,000 or more | 75 | 2 (2.67%) | 1 (1.33%) | 77.31% | 27.20% | -¥22,550 |
| Under ¥10,000 | 386 | 83 (21.50%) | 100 (25.91%) | 53.01% | 62.76% | +¥22,590 |

The candidate's net +16 hits are not a broad improvement across payout types: it gains 17 hits in races whose winning payout is under ¥10,000, but loses one hit in the ¥10,000+ band. The additional lower-payout returns almost exactly offset the lost high-payout return. This is a material trade-off against the goal of retaining longshot upside.

## Main-three / backup-three decomposition
| Period | Races | Baseline main hits | Candidate main hits | Baseline backup hits | Candidate backup hits |
|---|---:|---:|---:|---:|---:|
| Dec 18–22 | 235 | 20 (8.51%) | 25 (10.64%) | 24 (10.21%) | 25 (10.64%) |
| Dec 23–27 | 226 | 25 (11.06%) | 27 (11.95%) | 16 (7.08%) | 24 (10.62%) |
| Total | 461 | 45 (9.76%) | 52 (11.28%) | 40 (8.68%) | 49 (10.63%) |

The decomposition shows gains in both ticket groups, with a larger backup-three gain in the later five-day segment. It does not establish that the candidate's main/backup allocation is optimal; this is a diagnostic split of the ordered six-ticket list.

## Temporal stability
Using Dec 18–22 versus Dec 23–27 as a descriptive split:
- Early: baseline 44 hits, candidate 50 (+6); ROI 51.74% vs 50.13%.
- Late: baseline 41 hits, candidate 51 (+10); ROI 62.38% vs 64.09%.

The hit-rate improvement appears in both segments, while return effects differ. This split is descriptive, not a separately pre-registered holdout.

## Decision
**HOLD — continue research-only shadow; do not adopt in live predictions.**

Why:
1. The hit-rate gain is meaningful in this holdout and appears in both temporal segments.
2. Return is essentially unchanged and both policies remain deeply below break-even.
3. The candidate gives up one of only two ¥10,000+ hits; the gain is concentrated in lower-payout outcomes.
4. Only 10 holdout date clusters are available, so uncertainty around ROI is substantial.

## Next test
Do not simply adopt the six-ticket candidate. Test a constrained hybrid that preserves at least the baseline's high-payout-oriented backup diversity while allowing role-specific reordering among the remaining slots. Freeze that rule on training dates, then evaluate prospectively on new dates with paired hit rate, ROI, high-payout hit count, and main/backup split reported together.
