# Batch 358 — Dec 29 k=2 backup per-race probability delta audit

## Scope
Compared the three frozen k=2 backup tickets with the three stored baseline backup tickets in each of 216 Dec 29 races, using the exact stored 120-way PL probability payload. This is a model-internal diagnostic, not an outcome test.

## Per-race probability-mass delta (k=2 minus baseline backup)
- k=2 higher: 145/216 races (67.1%)
- baseline higher: 48/216 (22.2%)
- tie: 23/216 (10.6%)
- Mean delta: +1.257 percentage points
- Median delta: +1.112 percentage points
- 10th percentile: -0.868 percentage points
- 90th percentile: +3.931 percentage points
- Range: -6.765 to +9.791 percentage points

## Probability rank comparison
Mean individual ticket rank within all 120 combinations:
- k=2 backup tickets: 14.96
- baseline backup tickets: 19.30

By sum of three ticket ranks, k=2 backup had the lower (better) sum in 144/216 races. This agrees with the mass comparison but is not an independent performance metric.

## Interpretation
The aggregate +1.257pp improvement is not uniformly distributed: k=2 loses to baseline in 48 races and ties in 23. A cohort-average advantage does not imply that k=2 is preferable in every race. This supports retaining the fixed frozen candidate for prospective evaluation rather than introducing a per-race adaptive switch based on the same model probabilities.

## Outcome gate
Dec 29 settled results remain 0 in the repository; latest result date is 2026-12-28. Realized hit rate, payout, ROI, and net remain unavailable.

## Decision
No ticket changes. Evaluate the frozen k=2 and baseline alternatives against settled outcomes using the precommitted tickets. Research branch only; no production changes.
