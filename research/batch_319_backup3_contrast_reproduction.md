# Batch 319 — backup-3 contrast denominator independent reproduction

## Scope
Independent read-only recomputation of the frozen Dec28 backup-3 candidate contrast from `main:data/role_backup3_forward_shadow.csv`. No ticket generation, result joins, tuning, or production changes.

## Immutable input
- File: `data/role_backup3_forward_shadow.csv`
- Blob SHA: `21aa7cc933db45bc0db92ea42efbda26c1bf35d9`
- Rows: 180
- Frozen version: `role_backup3_v1_frozen_2026-12-27`
- Frozen weights: `0.5|0.5|1.0`
- Generated timestamp: `2026-12-28 00:33:22`

## Independently reproduced ticket-set contrast
For each row, compare the six unique tickets in `role_tickets` and `hybrid_tickets` as unordered sets:

| Measure | Recomputed |
|---|---:|
| Total races | 180 |
| Identical six-ticket sets | 63 |
| Changed six-ticket sets | 117 |
| Reserved backup-3 already in role-specific top five | 43 |
| Reserved backup-3 equals role-specific sixth ticket | 20 |
| Hybrid-only ticket substitutions | 117 |
| Role-only tickets removed | 117 |

This exactly reproduces Batch318's 117/180 (65.0%) changed and 63/180 (35.0%) unchanged split. Every changed row is a one-for-one ticket substitution: one ticket added and one removed. The 63 unchanged rows have no incremental ticket-level contrast.

## Capture freshness correction
Using each row's `closed_at` and common `generated_at` timestamp:
- Earliest close: 481.6333333333333 minutes after capture.
- Median close: 800.6333333333333 minutes after capture.
- Latest close: 1211.6333333333334 minutes after capture.
- All 180 rows were captured more than 60 minutes before close; none belong to the 60–20m, 20–5m, or final-under-5m cohorts.

This is an early cohort, not a near-deadline test. It should not be pooled with late-capture evaluations.

## Performance status
The frozen summary file still reports zero common paired settled races and zero evaluations for baseline, role-specific, and hybrid. Consequently this batch makes no hit-rate, ROI, payout, or profitability claim.

## Decision
**HOLD — comparison denominator verified, performance pending.** Keep the candidate frozen. Once the same race keys have settled results, compare baseline, role-specific, and hybrid on all common races, then separately on the 117 changed-ticket races and 63 unchanged-ticket races. Report hybrid-only hits, role-only hits, both, neither, return delta, payout concentration, and date-level stability. No production logic, weights, tickets, staking, or schedule changed.
