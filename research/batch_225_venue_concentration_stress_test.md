# Batch 225 — Venue concentration stress test for preserve-main / refresh-backup

Date: 2026-12-27 (JST)
Source: main branch `data/official_beforeinfo_12_20_shadow_history.csv`; 15–20 minutes to deadline; paired 199-race cohort.
Research-only. No production code changed.

## Purpose

Batch224 found a near-100% pooled ROI (100.56%) for retaining baseline main tickets and refreshing only backup tickets. This batch checks whether that result is spread across venues or carried by a small number of venue samples.

## Overall replay

- Baseline six: 21.11% hit rate, 57.46% ROI, -¥50,790.
- Baseline main + refreshed backup: 21.61% hit rate, 100.56% ROI, +¥670.
- Hybrid hits: 43 total; 21 were covered by retained baseline main tickets and 22 by refreshed backup tickets.

## Venue spread

Among venues with at least 10 races:

| Venue | n | Baseline hit | Hybrid hit | Baseline ROI | Hybrid ROI |
|---|---:|---:|---:|---:|---:|
| 6 | 11 | 27.27% | 18.18% | 43.33% | 594.70% |
| 8 | 10 | 10.00% | 10.00% | 22.00% | 22.00% |
| 9 | 14 | 14.29% | 0.00% | 38.21% | 0.00% |
| 11 | 15 | 13.33% | 20.00% | 28.44% | 38.00% |
| 13 | 18 | 27.78% | 38.89% | 93.33% | 125.83% |
| 15 | 11 | 9.09% | 9.09% | 49.39% | 49.39% |
| 16 | 14 | 35.71% | 35.71% | 100.24% | 78.33% |
| 17 | 10 | 20.00% | 20.00% | 107.50% | 107.50% |
| 19 | 13 | 23.08% | 15.38% | 24.87% | 11.03% |
| 21 | 14 | 28.57% | 35.71% | 100.95% | 110.83% |
| 23 | 15 | 20.00% | 13.33% | 20.67% | 15.11% |

The apparent return improvement is not broadly consistent. Venue 6 alone contributes +¥32,650 hybrid profit across 11 races, while several other venues deteriorate or remain unchanged.

## Leave-three-venues-out stress test

Excluding venues 6, 18, and 20 (20 races total):

- Remaining n=179.
- Baseline hit 21.23%, ROI 57.37%.
- Hybrid hit 20.67%, ROI 54.50%.
- Hybrid profit: -¥48,870.

The hybrid's pooled ROI advantage disappears and its hit rate falls slightly. This indicates the Batch224 positive pooled result depends heavily on a small venue cluster / payout tail, rather than a robust broad-based edge.

## Decision

**HOLD — evidence of a structural candidate, not evidence of a stable profit edge.**

The encouraging part remains that refreshed backups supplied 22 of 43 hits in the 15–20 minute subset while the baseline main set was preserved. But venue concentration is severe: removing three small venue cohorts erases the ROI lift.

Next test should be a forward-only shadow evaluation with venue-stratified reporting and a pre-registered rule that prevents a few high-payout races or venues from dominating the conclusion. Do not apply venue-specific weights from this small sample; the per-venue counts are too small. Require repeated independent forward blocks before considering production.

No actual betting is represented. No profitability claim is made.
