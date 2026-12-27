# Batch 318 — Frozen backup-3 prospective contrast coverage audit

## Scope

Read-only audit of `main:data/role_backup3_forward_shadow.csv` and `main:data/role_backup3_forward_summary.json`. No candidate tickets were regenerated, no outcomes were used, and no production file was changed.

## Capture and settlement status

- Captured rows: 180.
- Unique race keys: 180 (one row per race).
- Frozen version: `role_backup3_v1_frozen_2026-12-27`.
- Frozen role weights: `0.5|0.5|1.0`.
- One common generated timestamp: 2026-12-28 00:33:22 JST.
- Every row is at least three hours before its listed close time.
- The current summary still reports 0 common paired settled races and 0 evaluated races for baseline, role-specific, and hybrid.
- Therefore no hit-rate, ROI, payout, or performance conclusion is available.

## How often does the backup-3 candidate actually change the ticket set?

The frozen candidate rule is role-specific top five plus baseline backup slot three; if that backup ticket already appears in the role-specific top five, use the role-specific sixth ticket instead.

| Contrast condition | Races |
|---|---:|
| Reserved baseline backup-3 ticket already in role-specific top five | 43 |
| Reserved ticket equals role-specific sixth ticket | 20 |
| Hybrid ticket set differs from pure role-specific six | 117 |
| Hybrid ticket set is identical to pure role-specific six | 63 |
| Total | 180 |

Thus the intended backup substitution creates a distinct six-ticket portfolio in 117/180 races (65.0%). In the remaining 63/180 races (35.0%), the hybrid and pure role-specific portfolio are identical; those races cannot distinguish the two policies on hit/miss or payout.

This is an important analysis denominator: any paired comparison of hybrid vs pure role-specific should report the 117 changed-ticket races separately from the 63 identical-ticket races. The all-race paired comparison remains valid for overall portfolio performance, but the unchanged rows dilute the estimate of the incremental backup-slot effect.

## Interpretation and next gates

1. Keep the frozen candidate unchanged; do not tune the reserved slot using this cohort.
2. When results settle, report three views: all common paired races, the 117 changed-ticket races, and the 63 identical-ticket races.
3. For changed-ticket races, report hybrid-only hits, role-only hits, both, neither, return delta, payout concentration, and daily breakdown.
4. Keep baseline and pure role-specific as controls; use the same settled race keys for all policies.
5. Separate early captures from genuinely near-deadline captures. This Dec28 cohort was generated around 00:33 JST and is not a near-deadline cohort.
6. Do not infer positive expected value from the 461-race retrospective reserve-backup-3 result; that candidate was selected after comparing three reserve slots on that same retrospective period.

## Decision

**HOLD — prospective evidence pending.** The candidate has a measurable ticket-set contrast in 65.0% of captured races, but zero settled evaluations. No production prediction logic, weights, tickets, stake, or schedule changed.
