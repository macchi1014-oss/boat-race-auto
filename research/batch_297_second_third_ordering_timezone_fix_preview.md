# Batch 297: Second/Third Ordering — Timezone Gate Repair and Three-Date Preview

Date: 2026-12-28  
Branch: `research/multi-team-pilot`  
Status: research-only; no production prediction or ticket-selection changes.

## Root cause found

The exact-input replay contained 477 rows with full main/backup/axis/probability parity. The evaluation gate compared `race_snapshot_captured_at` and `closed_at` as raw strings. The former is ISO-8601 with a `T` and timezone offset (for example `2026-12-25T08:45:56+09:00`); the latter is a naive JST timestamp with a space (for example `2026-12-25 08:51:00`). Lexicographic comparison incorrectly treated the snapshot as later than close, rejecting every row.

Fixed `second_third_ordering_evaluation.py` to parse both timestamps, interpret naive values as JST, normalize to UTC, and compare actual instants. Fix commit: `b122d6331bdb2a329ea7fba624661ab3dc1f5080`.

## Eligibility after correcting the timestamp comparison

- Exact-input replay rows: 477
- Main, backup, axis, top-1 probability, six-ticket probability, and course-count parity: 477/477
- Valid 120-way probability distributions: 477/477
- Snapshot lag within 0–300 seconds: 477/477
- Snapshot strictly before close after timezone normalization: 477/477
- Joined to settled results: 462
- Settled dates: 2026-12-25, 2026-12-26, 2026-12-27 (3 dates)

The formal evaluator requires at least 5 settled dates. Therefore the figures below are a descriptive early preview only, not the registered final validation or a basis for adoption.

## Frozen comparison

The live first-place axis and exact three main tickets were held unchanged. Only the three backup tickets were reranked among tickets whose first lane differs from the frozen axis.

- Baseline: `P(a-b-c)`
- Primary registered candidate: `P(a-b-c) + 0.25 × P(a-c-b)`
- Sensitivity only: lambda 0.10 and 0.50
- Six unique tickets and ¥600 assumed stake per settled race in every arm.

## Descriptive results (462 paired races, 3 dates)

| Backup ranking | Six-ticket hits | Hit rate | Main hits | Backup hits | Return | Gross ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline λ=0 | 157 | 33.98% | 113 | 44 | ¥232,140 | 83.74% | -¥45,060 |
| λ=0.10 (sensitivity) | 157 | 33.98% | 113 | 44 | ¥227,980 | 82.24% | -¥49,220 |
| λ=0.25 (registered primary) | 159 | 34.42% | 113 | 46 | ¥239,700 | 86.47% | -¥37,500 |
| λ=0.50 (sensitivity) | 160 | 34.63% | 113 | 47 | ¥241,240 | 87.03% | -¥35,960 |

Paired hit discordance against baseline:
- λ=0.10: 2 candidate-only, 2 baseline-only.
- λ=0.25: 4 candidate-only, 2 baseline-only.
- λ=0.50: 6 candidate-only, 3 baseline-only.

The main tickets were unchanged and produced 113 hits in every arm. The observed difference comes entirely from backup ranking. The primary λ=0.25 adds two net hits (+0.43 percentage points) and ¥7,560 gross return versus baseline, but still loses ¥37,500 overall. The sensitivity λ=0.50 adds three net hits (+0.65 pp) and ¥9,100 gross return, but it is not the registered primary and must not be selected based on this preview.

## Date stability

| Date | Races | Baseline hits / ROI | λ=0.25 hits / ROI | λ=0.50 hits / ROI |
|---|---:|---:|---:|---:|
| 2026-12-25 | 148 | 54 / 91.86% | 54 / 87.17% | 53 / 82.47% |
| 2026-12-26 | 122 | 41 / 82.90% | 40 / 80.51% | 42 / 88.32% |
| 2026-12-27 | 192 | 62 / 78.03% | 65 / 89.72% | 65 / 89.72% |

The primary's aggregate gain is driven by the final date: it was flat on Dec25 and down one hit on Dec26, then up three hits on Dec27. The return improvement is also concentrated on Dec27. This is not yet evidence of stable performance.

## Decision

**Continue the frozen forward shadow; do not adopt.** The timezone bug is repaired. Keep λ=0.25 as the sole primary comparison and retain λ=0.10/0.50 as descriptive sensitivity arms only. Wait until at least five settled dates are available, then use the evaluator's date-cluster uncertainty and chronological split. Do not tune the coefficient on these three dates.

All values are gross simulation figures; no refund adjustment is included. No production files, weights, predictions, or staking rules were changed.
