# Batch 214 — Paired forward hybrid evaluator

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: research-only evaluation harness. No production prediction, ticket selection, model parameters, scheduler, or main-branch files changed.

## Purpose

Batch 213 froze `pl_main_legacy_backup_dedup_v1`. This batch adds a reusable paired evaluator so the policy can be compared against the current probability portfolio on exactly the same settled races once full legacy rankings are captured prospectively.

## Evaluator inputs

`research/hybrid_forward_evaluator.py` accepts three CSV files:

1. Probability shadow predictions with `main_candidates`, `backup_candidates`, and optionally `course_known_count`.
2. Legacy predictions with `candidate_ranking_json` containing the full ordered 24-candidate ranking.
3. Settled results with `winning_combination` and `payout_yen`.

Rows are joined by date, venue number, and race number. Candidates are constructed only from prediction files; result fields are read only after the join for scoring.

## Fixed comparison

- Strategy A: PL main 3 + PL backup 3.
- Strategy B: PL main 3 + legacy full-ranking deduplicated backup 3, using the frozen Batch213 policy.
- Both charge exactly six slots × ¥100 = ¥600 per race.
- A race can pay at most one trifecta payout. Duplicate slots do not multiply the payout.
- Reports include hit rate, ROI, profit, and separate complete-course / partial-course / unknown-course strata, plus row-level audit details.
- Invalid or incomplete rows are skipped with reason counts rather than silently coerced.

## Tests and CI

Added `tests/test_hybrid_forward_evaluator.py` for:
- paired join and fixed six-slot accounting;
- one-payout scoring for the hybrid strategy;
- exclusion of unmatched races.

Research workflow now runs the evaluator tests with the existing ranking and policy tests.

Commits:
- evaluator: `fbfa216f3a7c6fd3e711f1336441ebc4b5a369ab`
- tests: `1d30f592faa9fad4f47bf908b45d74aa3ed9ef15`
- workflow: `51d98ade4fbe39202b2fa1f600f23b21adf14e03`

CI runs:
- Research Candidate Ranking Tests: `51865210866`
- Snapshot Storage Migration Checks: `51865210863`

At report creation, both jobs had started but remained in progress during checkout. Do not treat the evaluator tests as passed until the run results complete successfully.

## Performance status and limitation

No strategy performance is claimed in this batch. The latest stored settled results are still dated 2026-12-21, and the active scheduled workflow checks out `main`, not this research branch. Therefore the new full-ranking fields are not yet being populated by scheduled production collection. The evaluator is ready for a future cohort, but cannot create one itself.

Do not reuse the Dec 18–21 holdout as a new validation cohort. Do not change main workflow or production logic without explicit approval.

**Decision: evaluator implementation added; CI pending; performance untested; adoption HOLD.**
