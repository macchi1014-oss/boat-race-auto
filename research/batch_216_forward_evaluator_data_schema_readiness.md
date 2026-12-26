# Batch 216 — Forward evaluator data-schema readiness audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: read-only audit of actual tracked CSV headers and Batch215 CI. No production or main-branch changes.

## CI verification

Rechecked the two Batch215 workflows:
- Research Candidate Ranking Tests run `51865546274`: completed, conclusion `success`; compile and candidate ranking/hybrid policy test steps passed.
- Snapshot Storage Migration Checks run `51865546272`: completed, conclusion `success`; compile, migration dry-run/reader scan, and snapshot helper test steps passed.

## Schema contract verification

Inspected the research-branch implementation:
- `main.py` declares `candidate_ranking_schema_version`, `candidate_lane_scores_json`, and `candidate_ranking_json` in `PREDICTION_FIELDS`.
- `predict_race` emits schema `legacy_rank_points_full24_v1` and a 24-row ordered JSON ranking with `rank`, `combination`, `score`, and `first_lane`.
- The prediction row writer carries these values into the CSV row, and race snapshot persistence copies the same three fields into the nested prediction object.
- The emitted schema/version and row shape match Batch215 evaluator validation and Batch213 hybrid policy expectations.

## Actual tracked-data finding — blocking

The currently tracked `data/predictions.csv` header does **not** contain any of the three candidate-ranking columns. Its header ends at `course_known_count`. Therefore the currently stored legacy prediction rows do not contain the full ranking payload required by Batch215.

The currently tracked `data/predictions_probability_shadow.csv` does contain `main_candidates` and `backup_candidates`, which satisfy the PL ticket inputs.
The currently tracked `data/race_results.csv` contains `winning_combination` and `payout_yen`, which satisfy the settled-result inputs.

Consequently, the three-file evaluator can join historical race keys, but legacy rows from the current tracked CSV fail the required ranking-schema check and are skipped. There is no valid full-ranking forward cohort in these tracked files yet. The earlier Batch215 report's statement that the research-branch predictions CSV was already the intended usable source was too optimistic: the code is ready to write the fields, but the checked-in CSV has not yet been regenerated with them.

## Operational dependency

The research-branch code can persist the ranking fields on its next execution. However, the active scheduled workflow still checks out `main`; the research branch is not receiving scheduled executions. Making it run on schedule would require a narrowly scoped main-branch workflow wrapper or another approved execution path. No such main-branch change was made.

## Decision

- Batch215 code-integrity CI: PASS.
- Ranking producer/evaluator schema contract: MATCH.
- Current tracked CSV readiness: BLOCKED — legacy ranking columns absent.
- New prospective performance evidence: NONE.
- Deployment/adoption: HOLD; production prediction logic remains unchanged.

Next valid experiment requires a research-branch execution that writes fresh prediction rows with the full 24-ranking fields, followed by their settled outcomes. Until then, rerunning the evaluator on the existing tracked CSVs cannot produce a meaningful hybrid comparison.
