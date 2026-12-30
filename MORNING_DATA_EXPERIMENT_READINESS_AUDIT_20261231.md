# Morning Data / Experiment Readiness Audit — 2026-12-31

Research-only audit of `research/multi-team-pilot` and Draft PR #44.
No workflow dispatch, merge, rebase, reset, force-push, or changes to `main` were performed.

## Fresh public-source check (2026-12-31)

- Official BOAT RACE download page remains available and lists racer half-year records (2027 first half and 2026 onward), nationwide race-result downloads, and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official announcement dated 2026-11-23 confirms upload of 2027 first-half racer records: https://www.boatrace.jp/owpc/pc/site/news/2026/11/52576/
- The official site states that live/replay availability is supplied by each venue and may be unavailable or have an unknown destination; no replay video was opened in this audit.
- A community DB documents that its source files are the official downloads and distinguishes race results, program tables, and half-year racer records. This is a secondary index, not a substitute for official verification: https://boatrace-db.jp/about/data/

## Fresh GitHub state

PR #44 remains open and Draft, titled "Add parallel research team pilot (research-only)". Its description says production prediction code, live scoring, stakes, and main remain unchanged, and clarifies that the pilot is deterministic Python research rather than autonomous LLM agents.

Fresh comparison `main...research/multi-team-pilot`:
- Status: diverged
- Research branch ahead: 1,302 commits
- Research branch behind: 4,062 commits
- Merge base: `5a4e62641046a0430738b78db16a66baba15a91a`
- Changed files include `main.py` (85 additions, 29 deletions), `official_beforeinfo_ablation.py` (82 additions, 23 deletions), and `probability_calibration_forward_validation.py` (95 additions, 52 deletions).

This confirms that the PR's broad "production prediction code unchanged" statement needs file-level qualification: main.py is in the PR diff. It does not mean the main branch itself was changed. Keep the PR Draft; do not merge or rewrite history.

## Correction to the 2026-12-30 audit

The current `.github/workflows/research-forward-collector.yml` on the research branch DOES contain an explicit stash step after committing the allowlisted outputs and before the rebase:
`git stash push --include-untracked -m "research collector ephemeral outputs"`.

Therefore, the 2026-12-30 statement that the workflow had no explicit stash/clean handling is stale for the current file content. The workflow still needs an actual successful run tied to the current branch SHA to prove the persistence path works. This audit did not dispatch or rerun it, and the current Actions outcome was not independently confirmed in this run.

## Data-quality / experiment preparation

For both non-lane-1 axis work and `term_ability_change`, retain these invariants:
- Race key: (date, stadium_number, race_number).
- Entrant key: race key plus entry_number.
- Racer identity: registration number, not display name.
- Keep entry_number distinct from actual course_number; entry changes must not be conflated with course.
- Build point-in-time features only from records demonstrably available by the prediction cutoff. Refreshed historical preview values are not valid cutoff snapshots unless their original capture timestamp and payload are preserved.
- Handle cancelled/postponed races, false starts, late starts, dead heats, refunds, and null payouts explicitly rather than silently coercing them.
- Preserve the prior `term_ability_change` holdout through 2026-12-14 untouched; any new post-2026-12-14 cohort must be separately identified and frozen before evaluation.
- Non-lane-1 prior negative findings remain unchanged; no new hit-rate/ROI result was computed in this audit.

## Not performed

- No Actions workflow was dispatched or rerun; no current run result was asserted.
- No official LZH archive was downloaded or parsed.
- No new hit-rate, ROI, or calibration result was calculated.
- No replay video was opened.
- No changes to main or production logic; no merge, rebase, reset, or force-push.

## Next steps

1. Review PR #44 file-level changes, especially `main.py`, and reconcile the PR description with the actual diff.
2. Verify a collector run from the current research branch SHA; confirm the stash/rebase/push sequence and persisted commit SHA before counting new prospective data.
3. Prepare a separate, frozen post-2026-12-14 `term_ability_change` cohort with cutoff-time provenance.
4. Continue non-lane-1 axis evaluation only on complete, deduplicated race keys and research-branch runs tied to exact SHAs.
