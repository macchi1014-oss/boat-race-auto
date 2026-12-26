# Morning Data and Workflow Audit — 2026-12-27

Research-only. Scope: `research/multi-team-pilot`, PR #44. No production adoption, no merge, and no main-branch edits.

## Work performed

1. Rechecked the current official BOAT RACE download page and current public data API documentation.
2. Re-read the committed term-growth forward validation, its generating script, term lookup helper, non-lane-1 paired audit, and fixed-axis lock/evaluation.
3. Inspected recent GitHub Actions runs and decoded the failed Research Forward Data Capture job log.
4. Checked the four-job research-team pilot workflow definition and current PR metadata.

## Public data availability

The official BOAT RACE download page, checked 2026-12-27, still lists half-year racer term records (including 2027 first half and 2026 both halves), race-result downloads, and program downloads:
https://www.boatrace.jp/owpc/pc/extra/data/download.html

The current successor Boatrace Open API documents a daily JSON endpoint for entry lists, before-race information, and results, with roughly 10-minute updates for current-day data and archive access from 2020 onward:
https://github.com/boatraceopenapi/api

This is a community-maintained, unofficial API; its README explicitly disclaims affiliation and guarantees of completeness/correctness. The older results-only API is deprecated:
https://github.com/BoatraceOpenAPI/results

No official LZH archive or replay video was downloaded/opened in this run.

## Term ability data and holdout status

The current branch contains:
- `data/racer_term_development/official_racer_term_changes.csv` (7,600,099 bytes)
- `data/racer_term_development/official_racer_term_panel.csv` (10,780,487 bytes)
- `racer_term_features.py`
- `racer_term_growth_forward_validation.py`
- `data/racer_term_growth_forward_validation.csv`
- `data/racer_term_growth_forward_validation.json`

The CSV header confirms the change table has racer identity, from/to term, starts, `enough_samples`, grade and ability deltas, plus separate course 1–6 top-2/top-3/ST deltas. The helper applies a conservative effective date (前期 Jan 1; 後期 Jul 1), filters to `enough_samples`, and shrinks small-sample changes using the lesser of the two term start counts.

The committed forward validation contains 1,714 eligible race rows from 2026-11-25 through 2026-12-14. Its untouched later holdout is only six dates / 842 races (Dec 9–14); it does not extend beyond Dec 14. The selected train-only course weight (0.75) still reduced test top-1 by 0.65 pp and top-3 by 1.52 pp versus ability-only; top-2 rose 1.42 pp, with all reported race-level bootstrap intervals spanning zero. The date-clustered audit already recorded on Dec 25 likewise found no conclusive lift. Keep course-growth composite research-only; do not tune against the six-date test set.

## Non-lane-1 and fixed-axis datasets

- Non-lane-1 switch audit: 1,684 rows, with the complete-day primary cohort still Dec 8–17 (1,572 rows); Dec 18–21 remain partial tails. Existing paired result remains negative; frozen runner-up switch is not adopted.
- Fixed-axis pair lock: 1,240 rows represent 62 races (20 ordered second/third candidates per race), not 1,240 independent races. The lock remains far short of its 300-race / 15-date target. The prior payout-cap sensitivity erased the candidate's apparent ROI lead. Keep frozen and research-only.

## Actions audit — important operational defect

The latest Research Forward Data Capture run inspected was #52020135648, started 2026-12-26 22:45:39 UTC (2026-12-27 JST), conclusion `failure`. The capture validation itself passed: 192 same-day prediction rows had valid 24-combination rankings. The job committed two files, then failed in its safe-push retry step because `git rebase origin/research/multi-team-pilot` reported unstaged changes. The run therefore did not finish persisting the complete capture set. A later run #52020407116 (22:48:08 UTC) of Snapshot Storage Migration Checks succeeded, but this does not repair the failed capture push.

Recommended workflow fix before relying on this capture path: isolate generated changes in a clean worktree or explicitly stash/restore the remaining working-tree changes around each fetch/rebase attempt; add a post-push verification that the intended commit is present on the remote branch. Do not simply force-push.

The four-specialist pilot workflow definition has `max-parallel: 4` and four matrix jobs (racer/form, race-flow, axis reliability, risk/robustness). The workflow definition is present; this run did not find a recent execution of that exact pilot in the latest 100 branch runs inspected, so four-job execution is not claimed as completed today.

## PR / branch safety

PR #44 is open, Draft, and unmerged. The PR metadata reports head SHA `d7a9803b1c8ff7b2813dc51ce7099487dfc6e69a`, while recent branch Actions runs reference newer SHAs. Branch comparison reports divergence from main (539 commits ahead and 2,393 behind at query time). Treat the PR's review state and branch history as requiring reconciliation before any merge; no merge or main change was made.

## Not performed

- No new Actions run was dispatched.
- No new term-growth evaluation was generated; the current input/holdout remains bounded at Dec 14.
- No official raw archive was downloaded or parsed.
- No replay video was opened.
- No production logic was changed.

## Next actions

1. Fix the capture workflow's dirty-worktree/rebase failure safely, then verify the pushed SHA and row counts.
2. Extend term-feature evaluation only after a clean, dated post-Dec-14 source cohort is available; preserve a new untouched holdout and date-block uncertainty.
3. Continue non-lane-1 full-date paired checks and fixed-axis lock without tuning.
4. Reconcile PR #44 head/base divergence and verify its head matches the intended research branch before review; do not merge without explicit authorization.
