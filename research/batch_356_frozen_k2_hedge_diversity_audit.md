# Batch 356 — Frozen k=2 ticket-set axis and hedge-diversity audit

## Scope
Descriptive inspection of the 216 immutable Batch 352 ticket sets. No outcome labels or payouts were used.

## Structural integrity
- Races: 216
- Main tickets: exactly 3 per race (216/216)
- Frozen k=2 backup tickets: exactly 3 per race (216/216)
- Six unique tickets per race: 216/216

## Top-1 axis coverage
- PL main tickets include the predicted top-1 lane as first position in every race: 216/216.
- Frozen k=2 backup tickets include the top-1 lane as first position in 41/216 races (19.0%).
- Thus the backup set is not simply a duplicate of the main axis; it more often opens on an alternative lane.

## First-lane distribution across ticket slots
Main (648 ticket slots):
- Lane 1: 432 (66.7%)
- Lane 2: 75 (11.6%)
- Lane 3: 69 (10.6%)
- Lane 4: 30 (4.6%)
- Lane 5: 21 (3.2%)
- Lane 6: 21 (3.2%)

Backup (648 ticket slots):
- Lane 1: 86 (13.3%)
- Lane 2: 156 (24.1%)
- Lane 3: 133 (20.5%)
- Lane 4: 110 (17.0%)
- Lane 5: 85 (13.1%)
- Lane 6: 78 (12.0%)

The backup first-lane distribution is materially more spread across lanes than the main distribution. This is consistent with the intended hedge role of the backup tickets. It is not evidence that backup tickets improve hit rate or ROI; outcome comparison is still required.

## Outcome gate
The latest repository results file remains unchanged from the previous check and has no Dec 29 settled rows. No hit rate, payout, ROI, or net-profit claim is made.

## Decision
Preserve the frozen six-ticket sets. When Dec 29 results arrive, evaluate main-only, backup-only, and combined 3+3 outcomes, with particular attention to whether backup hits occur when the PL top-1 axis misses. Research branch only; no production changes.
