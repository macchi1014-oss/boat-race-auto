# Afternoon independent opposition audit — 2026-12-30

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref inspected: `research/multi-team-pilot`
- PR #44: Open, Draft, unmerged; base `main`; head `research/multi-team-pilot`; head SHA `bfbdbb838474d6e4e25262f549bea9305f773d59`; GitHub reports `mergeable=false`.
- PR metadata currently reports 1,177 commits and 418 changed files. Do not interpret this as a clean or small research-only diff.
- No branch update, PR mutation, merge, main write, or production deployment was performed in this audit.

## 1. Backup selection: independent recomputation of latest frozen settled cohort
Source: `data/backup_blend_live_shadow_evaluation.csv` (727 rows) and matching `data/backup_blend_live_shadow_evaluation.json`.
Rows were parsed and ordered by `closed_at` for cumulative drawdown. Each policy stakes ¥600 per race. A hit returns the listed trifecta payout; otherwise return is zero.

| Policy | Hits | Hit rate | Gross return | Gross ROI | Net | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| Current selected | 214/727 | 29.44% | ¥296,320 | 67.93% | -¥139,880 | ¥139,970 |
| Baseline backup slot 1 | 205/727 | 28.20% | ¥314,970 | 72.21% | -¥121,230 | ¥121,320 |

Coverage is 2026-12-24 through 2026-12-29 (six dates). Current selection adds 9 hits (+1.24 percentage points) but returns ¥18,650 less and has ¥18,650 worse chronological maximum drawdown. Neither policy is profitable overall. Current selected is below break-even on all six dates; baseline slot 1 is above break-even on only 2026-12-25. The daily results are mixed rather than stable evidence of superiority.

### High-payout sensitivity
- Largest current-selected payout: ¥11,000.
- Largest baseline-slot-1 payout: ¥30,870.
- Capping each race return at ¥10,000 gives current-selected ¥295,320 / 67.70% ROI and baseline slot 1 ¥293,680 / 67.33% ROI.
- Removing each policy's single largest winning payout gives current-selected 65.41% ROI and baseline slot 1 65.13% ROI.

Interpretation: the pooled baseline advantage is highly concentrated in its ¥30,870 maximum payout. Under a ¥10,000 cap or removal of each policy's largest payout, current-selected is marginally ahead. However, both are deeply negative and the cap sensitivity is small (¥1,640 return difference). This is not evidence to promote the current policy. Keep the selection policy in shadow pending a longer, pre-registered prospective cohort and refund-adjusted settlement.

Refund limitation: the JSON explicitly reports `refunds_accounted=false`; the available race-results schema has no returned-lane field. These are gross shadow figures, not refund-adjusted final ROI.

## 2. Non-lane-1 axis current-vs-runner-up comparison
The current branch contains `data/first_axis_reliability_audit.csv`, but the expected paired portfolio output `data/first_axis_swap_portfolio.json` and daily comparison file were not found at the inspected ref. Therefore a new paired six-ticket comparison, chronological max-DD calculation, and date/venue stability audit could not be reproduced on this run. Prior rejection remains provisional; no new result is claimed.

## 3. term_ability_change
`data/racer_term_feature_audit.json` is present and reports 3,049 complete six-boat races / 17,618 boats. Its `term_ability_change` association summary reports top-1 20.50%, top-2 39.52%, top-3 57.13%, mean finish 3.36, and mean Spearman 0.0624. The file explicitly describes this as a retrospective association audit, not causal proof.

The required chronological multivariate holdout outputs (`data/racer_term_multivariate_shadow.json` and `data/racer_term_multivariate_shadow_holdout.csv`) were not found at the inspected ref. Thus this run did not establish post-training-window holdout performance for `term_ability_change`. Do not treat the 3,049-race association summary as the requested holdout validation.

## 4. PR #44 and parallel workflow audit
- The PR description says four specialist analyses and claims production prediction code is unchanged.
- The workflow file `.github/workflows/research-team-parallel-pilot.yml` actually defines five matrix entries: racer/form, race-flow, first-axis reliability, risk/robustness, and racer top-three residual. PR description is stale.
- The PR diff touches `main.py` and `trifecta_live_model.py`. The visible `main.py` patch adds audit payloads and extracts the existing ranking routine; the visible patch does not show a change to the six-ticket selection rule. The `trifecta_live_model.py` patch refactors inference to accept frozen vectors and adds fingerprints/probability diagnostics. These are still changes to production entry/model files, so the statement “production prediction code unchanged” is too broad. This audit did not run a full semantic equivalence test against main.
- The workflow is marked active in GitHub metadata and its file defines schedule, push, and manual-dispatch triggers. However, commit-scoped workflow-run queries for PR head SHA `bfbdbb8...` returned zero runs for schedule, push, and workflow_dispatch. This only establishes that no matching run was returned for that exact head SHA; it does not prove that the workflow has never run on another commit.
- Workflow matrix max-parallel is 4 although five teams are defined. One team will wait for a slot; this is not five simultaneous workers.

Decision: keep PR #44 Draft and do not merge. Before any review-ready transition, update the PR description to match the five matrix entries, clarify that `main.py` and `trifecta_live_model.py` are touched for audit/inference instrumentation, and produce a clean main-relative diff review. Do not change production policy as part of this audit.

## 5. Official race-day boundary
The official BOAT RACE page for 2026-12-30 showed 16 venues and partial result entries at the time checked. The settled research CSV ends 2026-12-29. No partial 2026-12-30 results were mixed into the historical cohort.

## Final decision
- Backup blend: keep current selection in shadow; hit-rate gain is real in this cohort, but ROI and chronological drawdown are worse before sensitivity caps, and both policies remain far below break-even.
- Non-lane-1 axis swap: no new paired six-ticket result reproduced; prior decision remains provisional.
- term_ability_change: retrospective association only; chronological holdout output missing.
- PR #44: Draft / unmerged / mergeable=false; no merge or main changes.
