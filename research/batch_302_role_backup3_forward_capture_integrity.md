# Batch 302 — Frozen role-backup-3 forward capture integrity check

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only capture audit. No production predictions, ticket selection, weights, or staking changed.

## Frozen candidate
- Version: `role_backup3_v1_frozen_2026-12-27`
- Role weights: `0.5|0.5|1.0`
- Portfolio: role-specific top five plus baseline backup slot three; if duplicated, use role-specific sixth.
- Compared portfolios remain separate from the current production six-ticket portfolio.

## Main-branch capture audit
Source files:
- `data/role_backup3_forward_shadow.csv`
- `data/race_results.csv`
- `data/role_backup3_forward_summary.json`

Direct CSV checks:
- 180 capture rows and 180 unique race keys; no duplicate keys.
- All 180 rows use the same frozen version and weights.
- All 180 role-specific candidate sets contain six unique tickets.
- All 180 hybrid candidate sets contain six unique tickets.
- All 180 rows are dated 2026-12-28.
- Generated-at timestamp in the newest rows: 2026-12-28 00:33:22 JST.
- 0 of 180 race keys currently match a settled result row.
- The summary correctly reports zero paired settled races and zero evaluated races for baseline, role-specific, and hybrid.

## Performance status
No new hit-rate, ROI, or profit estimate can be calculated yet. The 180 records are predictions awaiting settlement, not 180 evaluated races. Do not interpret capture volume as model improvement.

## Decision
**HOLD — continue the frozen forward test without tuning or adoption.**

Keep baseline, role-specific, and hybrid candidates unchanged until the same race keys settle. Report the paired sample only after result joins are available. Keep the existing minimum 20 untouched settled dates and refund-adjusted ROI gate for any production adoption review.

## Next checks
1. Reconcile the same 180 race keys against settled results on the next evaluation refresh.
2. Publish captured / settled / pending / rejected / duplicate counts explicitly.
3. Compare hit rate, gross and refund-adjusted ROI, daily consistency, and payout concentration.
4. Do not change production logic or the frozen candidate while this holdout is running.
