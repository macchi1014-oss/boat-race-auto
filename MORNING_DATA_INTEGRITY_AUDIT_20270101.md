# Morning Data Integrity & Forward-Capture Audit — 2027-01-01

Research-only audit of `research/multi-team-pilot` and Draft PR #44.
No workflow dispatch, merge, rebase, reset, force-push, or production/main change was performed.

## Fresh public-source check (2027-01-01)

- Official BOAT RACE download page was reachable on 2027-01-01. It lists racer half-year records including 2027 first half and 2026 onward, nationwide race-result downloads, and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- The official daily race page was reachable for 2027-01-01 and showed race schedules and venue status; the official payout page also showed the current day's schedule before settlements. These are current operational pages, not a substitute for downloadable historical archives.
- No LZH archive was downloaded or parsed in this audit. No replay video was opened.

## Fresh PR and branch evidence

- PR #44 is open, Draft, and not merged. PR head SHA reported by GitHub: `c973c9e0e18fd20cc26be55fc8e2c23209096609`.
- PR description explicitly says the pilot is deterministic Python research, not autonomous LLM agents, and claims production prediction code/live scoring/stakes/main remain unchanged.
- PR changed-file listing currently returns 598 paths and includes `main.py`. This does not mean `main` itself was changed, but the PR description needs a precise file-level qualification before review/merge.
- The PR head SHA differs from the SHA on the most recent collector run checked below. Do not treat a run on another SHA as proof for the PR head.

## Concrete collector quality audit

Inspected workflow `.github/workflows/research-forward-collector.yml` at the research branch. It imports same-day official snapshot partitions from `main`, checks freshness/coverage, runs research-branch capture, validates 24 ranked candidates per captured race, and validates the required paired prediction/result columns.

The workflow includes the explicit cleanup step:
`git stash push --include-untracked -m "research collector ephemeral outputs"`
after committing allowlisted outputs and before fetching/rebasing/pushing. This corrects the stale 2026-12-30 audit claim that no stash handling existed.

Inspected two actual Actions runs and their job logs:

- Successful Research Forward Data Capture: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52774138988
  - Job `capture` succeeded.
  - Ranking validation succeeded.
  - Commit step created commit `baa4db4`, stashed remaining generated files, fetched the research branch, reported it up to date, and pushed `baa4db4` to `research/multi-team-pilot`.
  - This proves the stash/rebase/push sequence worked for that run.
- Failed Research Forward Data Capture: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52773674850
  - Commit step failed before the later workflow revision was applied.
  - Log shows `cannot rebase: You have unstaged changes`.
  - The failure predates the successful run above; do not describe the current workflow as wholly untested.

No collector run was found tied to the PR head SHA `c973c9e0...`; the successful run above is a different SHA. Do not add its records to a PR-head-specific validation cohort without verifying commit ancestry and data lineage.

## Data-quality and experiment rules retained

For non-lane-1 axis comparison and `term_ability_change`:
- Race key: (date, stadium_number, race_number).
- Entrant key: race key plus entry_number.
- Racer identity: registration number, not display name.
- Keep entry_number distinct from actual course_number.
- Use only features demonstrably available by the frozen prediction cutoff; historical refreshed preview values without original capture timestamp/payload are not point-in-time evidence.
- Explicitly handle cancelled/postponed races, false starts, late starts, dead heats, refunds, and null payouts.
- Preserve the prior `term_ability_change` holdout through 2026-12-14 untouched. Freeze any post-2026-12-14 cohort separately before looking at its outcomes.
- Non-lane-1 prior negative findings remain unchanged; no new hit-rate, ROI, or calibration result was computed here.

## Not performed

- No workflow was dispatched or rerun.
- No official LZH archive was downloaded or parsed.
- No new hit-rate, ROI, or probability-calibration result was calculated.
- No video was viewed.
- No changes to main or production prediction logic; no PR merge or history rewrite.

## Next steps

1. Verify the current research branch SHA and compare it with PR #44 head before counting any Actions output as PR-head evidence.
2. Continue using the verified collector cleanup path; retain exact run SHA, generated-data commit SHA, and capture timestamps in the provenance ledger.
3. Prepare a separately frozen post-2026-12-14 `term_ability_change` cohort with cutoff-time provenance and no post-cutoff leakage.
4. Continue non-lane-1 axis evaluation only on complete, deduplicated race keys and exact-SHA research runs.
5. Keep PR #44 Draft until the 598-file scope, especially `main.py`, is reconciled with the stated research-only scope.
