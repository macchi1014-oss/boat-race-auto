# Batch 208 — Hybrid duplicate replacement replay and forward-data check

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: research-only replay. No production files or prediction rules changed.

## Forward-data availability

The latest settled rows in `data/results_probability_shadow.csv` are dated **2026-12-21**. The latest saved probability-shadow predictions are dated **2026-12-22**. Therefore there is no newly settled forward cohort after the Dec 18–21 period in the current repository snapshot. Batch 207's four-day limitation remains unresolved.

## Candidate reconstruction method

The legacy rank model builds its ordered trifecta candidates from the top four boats, producing 24 ordered combinations. The stored `evaluation_details` contains the per-lane weighted points needed to reconstruct the rank scores. For each paired race with stored legacy backup candidates:

1. Reconstruct legacy lane scores by summing the already-weighted metric points.
2. Rebuild the 24 ordered combinations and apply the original tie-break order (score descending, then each lane number ascending).
3. Confirm that the reconstructed first three legacy backup tickets exactly match the stored `baseline_backup_candidates`.
4. Form the hybrid as the three PL main tickets plus the first three legacy backup tickets that do not duplicate a PL main ticket.

This is a conservative replay: rows are retained only when the reconstructed first three legacy backup tickets exactly match the saved list.

## Coverage and replay result

- Paired rows with legacy baseline backup candidates available: **554**.
- Exact reconstruction matches: **230**.
- Exact matches with PL stored `course_known_count = 6`: **184**.
- The 184-race exact-replay subset is not the full 446-race cohort used in Batch 206; do not compare its aggregate ROI directly with Batch 206.

On those 184 rows, fixed nominal six-ticket accounting (¥600/race):

| Strategy | Hits | Hit rate | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|
| PL main + stored legacy backup | 51 | 27.72% | ¥65,370 | 59.21% | -¥45,030 |
| PL main + next non-duplicate legacy backup choices | 51 | 27.72% | ¥65,370 | 59.21% | -¥45,030 |

The original hybrid contained **70 duplicate ticket slots across 53 of 184 races**. The replacement rule changed the ticket set in those 53 races and removed the cross-list duplicates, but it produced **zero newly captured winning combinations and zero lost hits** in this replay. Thus it improves ticket distinctness, not measured hit rate or return.

Daily sample sizes and results:

| Date | Races | Duplicate slots removed | Hits | Return | ROI |
|---|---:|---:|---:|---:|---:|
| Dec 18 | 35 | 12 | 8 | ¥17,350 | 82.62% |
| Dec 19 | 43 | 20 | 12 | ¥15,830 | 61.36% |
| Dec 20 | 62 | 26 | 13 | ¥13,000 | 34.95% |
| Dec 21 | 44 | 12 | 18 | ¥19,190 | 72.69% |

## Data-quality finding

Only 230 of 554 paired rows could be reconstructed exactly from the currently stored `evaluation_details` and verified against the saved legacy backup list. This is a material audit-coverage limitation. The current persisted fields are not sufficient to reproduce the full candidate-generation path for every paired row in this extract. Before using replacement candidates as evidence, research capture should persist the full ordered legacy candidate ranking (or a deterministic score vector plus candidate-generation version) at prediction time.

## Decision

**HOLD — no model adoption.**

- The simple next-ranked non-duplicate replacement rule removes duplicate slots but did not improve hits or ROI in the exact-replay subset.
- The subset is restricted and not a fresh forward test; it cannot establish profitability or stability.
- Do not deploy this replacement rule based on these results.
- Next useful research step: add research-only candidate-rank capture and preserve enough row-level inputs to replay every candidate exactly; then evaluate replacement policies on a new chronological forward cohort.
- Production branch and live selection remain unchanged.
