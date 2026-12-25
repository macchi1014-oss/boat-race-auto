# Batch 213 — Deterministic PL-main / legacy-backup hybrid policy

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: research-only candidate construction and fixed-stake scoring helper.
No production prediction code, live ticket selection, model parameters, or schedules were changed.

## Batch 212 CI verification

The three workflows for commit `ac4a5307bdec7ec20eafaa8e7f55b48b434bcbda` completed successfully:
- Research Candidate Ranking Tests: 4 tests passed, including the CSV + JSONL full-ranking round-trip.
- Prediction Logic Tests: 23 tests passed.
- Snapshot Storage Migration Checks: 6 tests passed; dry-run only and no files changed.

## Strategy definition added

Policy version: `pl_main_legacy_backup_dedup_v1`

1. Keep the probability model's three main tickets unchanged.
2. Identify the legacy model's main axis from the first row of its full ordered 24-candidate ranking.
3. Traverse that legacy ranking in its original order.
4. Exclude candidates using the legacy main axis, because legacy backup tickets historically use a different first-place axis.
5. Exclude any exact combination already present in the probability main set.
6. Select the first three remaining candidates as backup.

This creates exactly six distinct combinations. The evaluator charges one 100-yen stake per distinct ticket and counts at most one trifecta payout per race. This removes the duplicated-stake accounting ambiguity seen in earlier hybrid replays.

Research-only files:
- `research/hybrid_candidate_policy.py`
- `tests/test_hybrid_candidate_policy.py`

Five unit tests cover duplicate replacement/order, six-ticket uniqueness, one-payout accounting, miss loss, and invalid input rejection.

## CI status for Batch 213

Commit updating the research workflow to run both ranking and hybrid-policy tests:
`73bcef78411fbfd162663945c000cc723c01c4a8`

- Research Candidate Ranking Tests: run `51862201003`
- Snapshot Storage Migration Checks: run `51862200988`

At the last status check, both were still `in_progress` during checkout. The hybrid-policy tests are therefore committed but **not yet CI-verified**. Do not call them passing until logs show completion.

## Evaluation status and decision

No historical performance result is claimed. The historical four-day paired cohort does not contain the newly captured full-24 rankings needed for an unbiased replay, and no new forward cohort has been generated on this research branch.

**Policy definition: frozen for prospective shadow evaluation. Performance: untested. Adoption: HOLD.**

The next valid performance step is to capture real future rows with full ranking metadata, then compare this policy against PL-main + PL-backup under the same race cohort, fixed six-ticket stake, and one-payout accounting. Do not tune the policy against the already-used Dec 18–21 holdout.
