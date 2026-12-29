# Morning Data / Provenance Audit — 2026-12-30

Research-only audit of `research/multi-team-pilot` and Draft PR #44.
No workflow dispatch, no merge, no rebase/reset/force-push, and no changes to `main`.

## Fresh public-source check (2026-12-30)

- Official BOAT RACE download page is accessible and lists racer half-year records (2027 first half and 2026 onward), race-result downloads, and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- The successor community API documents the race key as `(date, stadium_number, race_number)`, entrant key with `entry_number`, and explicitly warns that `course_number` can differ from `entry_number`.
- The same schema distinguishes pre-race preview data (roughly 30–7 minutes before deadline) from results (roughly 8–30 minutes after deadline). Historical preview files are refreshed later and may not equal the values visible at the original cutoff. Do not use refreshed historical preview values as point-in-time features without a captured timestamped source.
- The old Results API is marked deprecated; prefer the successor API for new integrations. It remains unofficial and its data rights are not covered by the source-code MIT license. Verify important outcomes against official BOAT RACE records.

## Fresh GitHub comparison

Compared `main...research/multi-team-pilot` on 2026-12-30:

- Status: `diverged`
- Research branch ahead: 1,075 commits
- Research branch behind: 3,812 commits
- Merge base: `5a4e62641046a0430738b78db16a66baba15a91a`
- Current main head reported by compare: `dcf0080cdd6d27fc99f3af486756be88ab94680b`

This is materially more divergent than the 2026-12-29 audit (913 ahead / 3,364 behind). Do not merge or automatically rewrite the branch. Resolve the intended merge base and review scope with the owner first.

## Newly confirmed PR scope discrepancy

PR #44 description says the pilot leaves production prediction code unchanged. However, the current comparison lists `main.py` as modified on the research branch (108 changed lines: 80 additions, 28 deletions). The branch's `main.py` contains research-oriented ranking/provenance additions and imports research modules.

This does not mean `main` itself was changed; it means the PR diff includes changes to the production entry-point file. Therefore the PR description is too broad / potentially misleading until the exact diff is reviewed. Keep PR #44 Draft and do not merge. This audit did not modify the PR description or code.

## Persistence workflow inspection

Inspected `.github/workflows/research-forward-collector.yml` on the research branch.

- It checks out `research/multi-team-pilot`, imports same-day official snapshot partitions from `main`, runs `main.py`, validates 24-candidate ranking shape, then stages only named prediction/result/import-audit data paths.
- Its push loop performs fetch + rebase against the research branch and retries up to three times.
- The prior report's persistence failure is consistent with a rebase encountering a dirty worktree after generated files were modified. The workflow currently has no explicit stash/clean isolated worktree step before rebasing.
- Do not rerun this workflow until the dirty-worktree handling is fixed and tested in an isolated research-only branch. Never use force-push.

## Data-quality and experiment implications

- Race-level deduplication must use `(date, stadium_number, race_number)`; entrant-level deduplication must include `entry_number`.
- Use racer registration number, not name, as the racer identity.
- Do not equate lane/entry number with actual course number; pre-entry changes occur.
- Exclude cancelled/postponed races with null result placements; handle false starts, late starts, dead heats, refunds, and null payout amounts explicitly.
- For `term_ability_change`, the prior holdout ends 2026-12-14 and must remain untouched. Build a fresh post-2026-12-14 cohort from features demonstrably available before each prediction cutoff.
- Non-lane-1 axis remains on its previously recorded negative result; no new performance claim was computed here.
- Fixed-axis prospective cohort remains at its last reconciled 62 settled races / 2 dates; no main-branch run was added.

## Not performed

- No Actions workflow was dispatched or rerun.
- No official LZH archive was downloaded or parsed.
- No new hit-rate, ROI, or probability-calibration result was calculated.
- No replay video was opened.
- No changes to main or production logic; no merge, rebase, reset, or force-push.

## Next steps

1. Owner-review the PR #44 file-level diff, especially `main.py`, and decide whether research-only changes should be moved behind a separate research entry point.
2. Repair dirty-worktree persistence handling on a separate research-only path; verify the exact pushed SHA and rerun only after the fix is isolated.
3. Prepare a fresh post-2026-12-14 term-growth holdout with point-in-time feature provenance.
4. Continue non-lane-1 and fixed-axis cohorts only from research-branch runs tied to exact branch SHAs.
