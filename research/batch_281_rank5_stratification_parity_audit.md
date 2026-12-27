# Batch 281: rank-5 subgroup analysis parity gate

Date: 2026-12-27
Scope: research-only audit of a possible rank-5-lane subgroup breakdown. No production changes.

## Question
Before interpreting the Batch 280 rank-5 candidate by the lane number of the fifth-ranked boat, verify that the locally reconstructed baseline portfolio is sufficiently reproducible against the stored prediction tickets.

## Audit
- Re-read current `main` data files: `data/predictions.csv` and `data/race_results.csv`.
- Reimplemented the documented Batch 280 score aggregation and ordered-triple ranking from `evaluation_details[*].points`.
- Compared the reconstructed six-ticket portfolio against the stored `main_candidates + backup_candidates` on 4,236 predictions dated 2026-12-01 onward with `generated_at < closed_at`.
- Exact six-ticket parity was only 1,240/4,236 (29.27%). Example mismatches showed that the first three main tickets often agreed while backup ordering/selection differed, but other rows also differed beyond a simple one-slot ordering issue.
- A preliminary subgroup table by fifth-ranked lane was calculated from this reconstruction, but it is **not decision-grade** because the reconstruction has not passed a suitable parity gate. It is deliberately not reported as evidence for or against any lane-specific rule.

## Interpretation
The Batch 280 retrospective comparison is a separately reconstructed candidate portfolio experiment, not a faithful replay of the currently stored live six-ticket portfolio. The subgroup extension cannot be treated as a clean paired comparison with production tickets until the baseline implementation is reconciled with the exact Batch 280 implementation and its intended comparator.

## Decision
- **HOLD** all lane-specific conclusions and any rule tuning.
- Do not change the frozen rank-5 candidate rule or production logic.
- Next useful step: recover or formalize the exact Batch 280 baseline/candidate construction in a reproducible script, then test it against the saved Batch 280 aggregate counts before extending subgroup analysis. If that reproduces the report, retain the distinction between that research baseline and the live stored tickets.
