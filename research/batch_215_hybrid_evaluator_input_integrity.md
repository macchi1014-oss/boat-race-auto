# Batch 215 — Hybrid evaluator input-integrity hardening

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: research-only evaluator hardening. No production logic, scheduler, or main-branch files changed.

## Why this batch

A second code review found that the initial forward evaluator could silently overwrite duplicate race keys while building lookup maps, and accepted any 24-row ranking even if its schema was unknown or combinations were duplicated. Those conditions could create misleading paired statistics.

## Changes

Updated `research/hybrid_forward_evaluator.py` to:

- Reject duplicate date/venue/race keys in any of the three input datasets instead of silently keeping the last row.
- Require `candidate_ranking_schema_version=legacy_rank_points_full24_v1`.
- Validate that the legacy ranking contains exactly 24 object rows, 24 unique valid trifectas, and ranks 1 through 24.
- Validate PL ticket syntax and lane uniqueness before scoring.
- Continue to score both portfolios at six ¥100 slots per race, with at most one payout per race.

Added tests for duplicate ranking combinations, duplicate race keys, and unknown ranking schema. Existing paired-join and fixed-stake tests remain.

## CI

The two workflows triggered by the evaluator hardening commit are:
- Research Candidate Ranking Tests: `51865546274`
- Snapshot Storage Migration Checks: `51865546272`

At report creation both were still in progress during checkout. Test success is not yet confirmed.

## Data compatibility check

Current saved file schemas were inspected:
- `data/predictions_probability_shadow.csv` contains PL `main_candidates` and `backup_candidates`.
- `data/predictions.csv` is the intended source for the legacy full-ranking fields on the research branch.
- `data/race_results.csv` contains `winning_combination` and `payout_yen`.

Thus the evaluator should be invoked with the probability shadow CSV, the research-branch predictions CSV as the legacy-ranking source, and the settled results CSV. Existing historical prediction rows do not have the new full-ranking metadata; the evaluator intentionally skips those rows. The scheduled workflow still checks out `main`, so new rankings are not being captured on schedule yet.

## Performance and decision

No historical replay or new hit-rate/ROI result is claimed. The latest stored full-ranking cohort remains unavailable for a prospective comparison.

**Decision: evaluator safeguards added; CI pending; performance untested; adoption HOLD.**
