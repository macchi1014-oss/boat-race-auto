# Morning Continuation Audit — 2026-12-28

Research-only. Scope: `research/multi-team-pilot` and Draft PR #44. No main changes, no production changes, no merge.

## Work performed

1. Rechecked the current official BOAT RACE data-download page and current successor API schema on 2026-12-28.
2. Rechecked PR #44 metadata, the latest research-branch Actions runs, and the failed capture run's job-step record.
3. Audited the operational failure against the committed 2026-12-27 report and corrected the next-step interpretation below.

## Current public-data availability (checked 2026-12-28)

- Official BOAT RACE download page still lists half-year racer term records (2027 first half, 2026 both halves and earlier), race-result downloads, and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- The successor community API documents entry lists, preview, and results for all 24 venues, daily JSON from 2025 onward and archive access for 2020 onward: https://github.com/boatraceopenapi/api
- Schema explicitly warns that historical preview values are the final retrieved values, not necessarily the exact values visible before the race; results are only available after the race. Therefore historical preview cannot be treated as a true point-in-time snapshot without a separately captured timestamped record.
- The legacy results-only API remains deprecated: https://boatraceopenapi.github.io/results/

No official archive was downloaded or parsed in this run.

## Actions / storage audit

- Research Forward Data Capture run #52020135648 (2026-12-26 22:45:39 UTC / 2026-12-27 JST) is confirmed failed.
- Its job steps confirm snapshot import, freshness/coverage validation, prediction capture, and full-ranking validation all succeeded. Only step 9, `Commit research capture data only`, failed.
- The prior report's diagnosis is consistent with the job-level result: dirty working-tree state interfered with the safe rebase/push retry. This is a persistence failure, not a prediction/ranking validation failure.
- A later Snapshot Storage Migration Checks run #52187362137 (2026-12-27 23:21:06 UTC) succeeded. This is a separate workflow and does not prove that the failed capture files were pushed.
- Latest repository Actions listing also showed Fixed Axis Pair Prospective Lock run #52190830782 succeeded on 2026-12-27 23:52:10 UTC, but it ran on `main`; it must not be counted as a new research-branch lock sample without checking its artifact/output provenance.

**Operational decision:** do not rerun or force-push the failed capture blindly. First change the collector to write generated outputs in an isolated clean worktree (or stage only explicit output paths), fetch/rebase there, commit, push normally, then verify the exact pushed SHA and expected file paths via the remote branch. A post-push verification step is required.

## PR / branch safety

- PR #44 is open and unmerged; its description identifies the pilot as deterministic Python research jobs, not autonomous LLM agents.
- PR #44's head SHA at inspection: `9936bc8a89f678e6ae53b0aa2cba4a4cb0304da1`.
- Recent workflow runs associated with the PR include run SHAs `3de484872f2f064869a77c483d5e2d6f6ef461d9` and `1a13c58d5facb6780a0adff9177de6caeeeb21ca`, which differ from the PR metadata head. Treat this as a ref/PR synchronization discrepancy to reconcile before review; do not infer that a green workflow validates the current PR head.
- No merge, branch rewrite, force-push, or production change was performed.

## Prediction-data status carried forward

- Term-growth forward cohort remains bounded at 2026-12-14 in the committed validation; do not tune the course-growth weight on that holdout. Need a separately dated post-Dec-14 cohort with a new untouched holdout.
- Non-lane-1 switch remains negative on its complete-day paired cohort (Dec 8–17); partial tail days remain excluded.
- Fixed-axis pair prospective lock remains only 62 settled races / 2 dates in the last reconciled evaluation, below the 300-race / 15-date target. Preserve the frozen policy and inspect the latest artifact before updating the count.

## Not performed

- No new Actions run was dispatched.
- No new model evaluation or return calculation was generated.
- No official LZH archive was downloaded.
- No replay video was opened.
- No production logic or main-branch file was changed.

## Next actions

1. Fix and test the capture persistence path using a clean worktree and post-push SHA verification.
2. Reconcile PR #44 head SHA with the actual research branch ref and verify the exact diff before any review/merge decision.
3. Extend term-growth evaluation only with a fresh dated post-Dec-14 cohort and a new untouched holdout.
4. Inspect the latest fixed-axis lock artifact from the research branch; do not count a main-branch run as research-branch evidence.
