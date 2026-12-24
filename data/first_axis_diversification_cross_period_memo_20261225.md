# First-axis diversification: cross-period decision memo (2026-12-25)

Research-only synthesis. No production logic changed.

## Evidence brought together

### A. Historical paired diversification audit (2,071 races)

The fixed three-distinct-axis backup variant changed:
- six-ticket hits: 390/2,071 (18.83%) -> 408/2,071 (19.70%), +18 hits / +0.87 percentage points
- ROI: 74.82% -> 75.96%, +1.14 points
- high-payout hits (>= ¥10,000): 15 -> 12
- high-payout return: ¥309,310 -> ¥252,460

This is a hit-frequency gain, not a high-payout recovery gain.

### B. Chronological forward validation (test 1,285 races)

With the policy selected on the earlier training period:
- baseline: 240 hits (18.68%), ROI 57.43%
- one-axis variant: 288 hits (22.41%), ROI 65.89%
- two-axis variant: 286 hits (22.26%), ROI 67.58%
- three-axis variant: 258 hits (20.08%), ROI 64.25%

All variants remained loss-making. The training-period policy selection chose baseline, so no axis-diversification variant passed the predeclared train-only selection rule for adoption.

### C. New 2026-12-24 live shadow high-payout audit (113 races)

- 24 outcomes paid at least ¥10,000.
- Exact hits among those 24: 0 for current, k=1, k=2, and k=3 backup blends.
- Winning first-place lane appeared as a ticket axis in 8/24 current sets and 9/24 main + baseline-backup sets.

This is one day only and should not be treated as a stable rate. It does, however, show that simply replacing backup ordering did not solve the missed high-payout outcomes.

## Decision

Do not adopt axis diversification or any backup blend yet. The evidence points to two distinct objectives that should not be conflated:

1. Hit-rate support: broader axis coverage can recover some additional ordinary hits.
2. High-payout recovery: broader axis coverage has not shown reliable improvement and has sometimes reduced high-payout returns.

## Next test specification

On future untouched dates, compare under the same six-ticket budget:
- current six tickets (control);
- one additional non-primary axis ticket replacing the lowest-ranked backup;
- two additional non-primary axis tickets replacing the two lowest-ranked backups.

Freeze candidate generation before results, keep the three main tickets unchanged, and log exact tickets, first-axis coverage, exact hits, >=¥10,000 recall, gross payout, refunds, ROI, and daily drawdown. Evaluate by paired race and by date. Do not choose a rule until the untouched forward sample is large enough; keep the production model unchanged meanwhile.

## Source files

- `data/second_gen_ticket_diversification.json`
- `data/second_gen_ticket_axis_forward_validation.json`
- `data/second_gen_axis_miss_profile.json`
- `data/backup_blend_high_payout_miss_audit_20261224.md`
