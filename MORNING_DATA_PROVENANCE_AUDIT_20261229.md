# Morning Data Integrity & Branch Safety Audit — 2026-12-29

Research-only audit. Scope: `research/multi-team-pilot`, Draft PR #44. No main changes, no production logic changes, no merge, no force-push.

## Public data availability checked 2026-12-29

- Official BOAT RACE download page remains accessible and lists racer half-year records (including 2027 first half and 2026 both halves), race-result downloads, and program downloads: https://boatrace.jp/owpc/pc/extra/data/download.html
- Official site home shows the 2026-12-29 race schedule across the 24 venues: https://boatrace.jp/
- Official data download is a documented source for historical term records/results/programs. This run did not download or parse an LZH archive.
- A community API may be convenient for daily JSON, but it is not the official BOAT RACE API. Do not treat its historical preview values as point-in-time pre-race snapshots without independent timestamped capture.

## Fresh GitHub audit

- PR #44 is still open, Draft, and unmerged.
- PR #44 head SHA at inspection: `e3f27a95331482f665e5693732ebfbf4cdc9bf44`.
- PR base SHA: `5a4e62641046a0430738b78db16a66baba15a91a`.
- Current comparison `main...research/multi-team-pilot`: status `diverged`, research branch 913 commits ahead and 3,364 behind (comparison reports 913 commits total on the head side).
- Current main head observed in repository commit listing: `333028683a60a093ff6e3992ad18aae1ad4a5495`, committed 2026-12-28 23:47:49 UTC.
- This divergence is a substantial review and provenance risk. Do not merge PR #44 or rebase/reset/force-push it as part of routine data preparation. First establish the intended merge base and inspect the exact file-level diff with the owner.

## Actions provenance

- Latest repository Actions listing contains active runs on `main` (including Near Deadline Snapshot Capture and Strict Course ST Forward Shadow) at commit `3330286...`. These are not evidence of research-branch validation.
- A Fixed Axis Pair Prospective Lock success was also observed on `main` at `300fd581...`; do not add it to research-branch sample counts.
- The prior failed Research Forward Data Capture run #52020135648 remains documented as a persistence failure after capture/ranking checks. A separate successful storage migration check does not prove that failed capture payload was pushed.
- The Actions listing request returned the latest repository-wide runs, not a branch-filtered page; this audit therefore does not claim an exhaustive list of research-branch runs.

## Concrete quality/provenance finding

The key integrity issue is now stronger than a simple PR-head mismatch: the research branch is materially divergent from main (913 ahead / 3,364 behind), while the PR remains open and Draft. Any green Actions run must be tied to the exact research branch SHA before its output is admitted to a research cohort. Main runs are explicitly excluded.

## Prediction experiment status carried forward

- `term_ability_change`: last recorded holdout ends 2026-12-14. Do not tune against it again. A new untouched post-2026-12-14 cohort is required; this audit did not generate a new term-growth result.
- Non-lane-1 axis: retain the previously recorded negative complete-day result; no new result was computed in this audit.
- Fixed-axis prospective lock: previous reconciled count was 62 settled races / 2 dates against a 300-race / 15-date target. No main-branch run was added to this count.

## Not performed

- No Actions workflow was dispatched or rerun.
- No LZH archive downloaded or parsed.
- No new hit-rate, ROI, or probability-calibration calculation.
- No replay video opened.
- No main or production file changed; no merge, rebase, reset, or force-push performed.

## Next steps

1. Safely resolve branch/PR provenance with an explicit owner-approved plan; do not rewrite this divergent branch automatically.
2. Inspect the failed capture workflow implementation and design an isolated clean-worktree persistence fix on a separate research-only path, with exact pushed-SHA verification.
3. Build a fresh post-2026-12-14 term-growth holdout and preserve point-in-time feature provenance.
4. Continue non-lane-1 and fixed-axis cohorts only from research-branch runs tied to the exact branch SHA.
