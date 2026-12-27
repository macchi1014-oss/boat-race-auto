# Batch 298 — Evaluation artifact integrity audit

Date: 2026-12-28

## Purpose
Resolve the discrepancy between the role-specific walk-forward report and its machine-readable artifacts before using its headline metrics in any model decision. Research only. No production files, prediction logic, staking, or live picks are changed.

## Files checked
- `research/batch_293_role_specific_walkforward_and_hybrid_audit.md`
- `data/second_gen_role_specific_walkforward.json`
- `data/second_gen_role_specific_walkforward.csv`
- `data/second_gen_role_specific_shadow_evaluation.json`
- `data/backup_blend_live_shadow_evaluation.json`
- `data/second_third_ordering_evaluation.json`

## Integrity findings

### Role-specific walk-forward: report and artifacts do not match
The Batch 293 Markdown report states:
- 1,876 out-of-sample races across 30 dates;
- baseline 352 hits (18.76%), ROI 58.74%;
- role-specific 414 hits (22.07%), ROI 65.85%;
- hybrid 362 hits (19.30%), ROI 61.85%.

The currently committed JSON artifact instead records:
- 2,071 paired races across 27 dates;
- 24 out-of-sample folds and 1,603 out-of-sample races;
- baseline 301 hits (18.78%), ROI 58.52%;
- date-wise role-specific 352 hits (21.96%), ROI 66.13%.

The CSV artifact also contains 24 fold rows, matching the JSON's 24-fold count, not the Markdown's 30 dates. The report and the JSON/CSV therefore describe different data snapshots or revisions. The 1,876-race headline must not be treated as the current reproducible result.

### Latest separate holdout evaluator
The current role-specific holdout evaluator records 464 races across nine holdout dates:
- role-specific: 107 hits (23.06%), ROI 65.24%;
- baseline: 85 hits (18.32%), ROI 49.91%.

This is a separate holdout evaluation, not the same metric set as the expanding-window walk-forward. It supports a hit-rate improvement in this sample but does not establish profitability.

### Backup blend and ordering gates
- Backup blend live shadow: 462 evaluated races; current selection 32.47% hit rate and gross ROI 75.53%; baseline backup slot 1 31.39% and gross ROI 84.53%. Refunds are not accounted for.
- Second/third ordering evaluator remains `wait_for_more_settled_dates_no_adoption`; it must not be represented as an adopted improvement.

## Decision
**HOLD — no candidate is eligible for production adoption.**

1. Treat the Batch 293 1,876-race headline as unreconciled and exclude it from decision-making until its exact source snapshot is recovered and regenerated.
2. Use the committed JSON/CSV pair as the reproducible walk-forward artifact for now: 1,603 out-of-sample races, 24 dates, 21.96% hit rate, 66.13% ROI. Its ROI is still below break-even.
3. Keep role-specific six-ticket and legacy-backup hybrid as separate research candidates. Do not blend or retune them using the same holdout.
4. Continue append-only prospective capture and require at least 20 untouched new race dates, identical race keys, and refund-adjusted returns before an adoption review.
5. Keep the current production 3-main + 3-backup logic unchanged.

## Next required integrity gate
For every future evaluation, publish one run ID, source commit SHA, input file hashes, paired race count, date count, fold count, and the JSON/CSV/Markdown output hashes together. The summary report must be generated from the exact JSON/CSV artifacts committed in the same run. Reject a report if its headline totals do not reproduce from those artifacts.
