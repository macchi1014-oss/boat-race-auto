# Batch 229: One-slot backup blend hit-transition and payout-dependence audit

## Purpose
Re-audit the Batch 228 one-slot backup blend against the complete six-ticket policy. Determine whether the apparent ROI improvement represents broader coverage or dependence on isolated large payouts.

## Data and method
- Source: `data/backup_blend_live_shadow_evaluation.csv` on `research/multi-team-pilot`.
- 334 settled races, 2026-12-24 through 2026-12-26.
- Current policy: 3 fixed main tickets + 3 selected backup tickets.
- Alternative: retain the same 3 main tickets; place the first `k1_backup` candidate into the first backup slot if it is not already in the main; fill remaining backup slots from `selected_backup` in order, excluding duplicates.
- Compare the union of all six tickets, one winning payout maximum per race, 600 yen stake per race.
- Payout-cap stress test caps each winning payout at 5,000 yen. This is a robustness diagnostic, not a proposed staking rule.

## Results

| Policy | Hits | Hit rate | Gross ROI | Net result |
|---|---:|---:|---:|---:|
| Current six tickets | 110/334 | 32.93% | 76.14% | -¥47,810 |
| One-slot blend | 107/334 | 32.04% | 87.63% | -¥24,790 |

Paired hit transitions:
- Both hit: 105 races
- Current only: 5 races
- Alternative only: 2 races
- Neither: 222 races

The alternative therefore loses three net hits. Its gross ROI improves because the two alternative-only hits include a ¥30,870 payout. The other alternative-only hit paid ¥2,080. Current-only hits paid ¥4,760, ¥570, ¥1,930, ¥1,030, and ¥1,640.

## Payout-dependence stress
With each race's winning payout capped at ¥5,000:
- Current: 75.38% ROI
- One-slot blend: 73.96% ROI

The ROI advantage disappears and reverses under this cap. This is strong evidence that the uncapped gain is concentrated in an isolated large payout rather than a broad improvement in ordinary-return coverage.

## Decision
**HOLD — do not adopt.**
The one-slot blend reduces the observed net loss in this three-day sample but lowers hit rate by 0.90 percentage points and fails the ¥5,000 payout-cap robustness check. The 334 races are a short, recent sample, not independent forward validation. No production files or workflows were changed.

## Next research direction
Do not continue tuning this exact one-slot swap around the same three-day sample. The next useful test should evaluate structural coverage using only pre-race candidate information: whether backup tickets add new first-two-order patterns beyond the fixed main and existing backups, and whether such coverage improves chronological holdout hit rate and capped ROI. Freeze the rule before evaluating the holdout; do not select rules using payout outcomes.
