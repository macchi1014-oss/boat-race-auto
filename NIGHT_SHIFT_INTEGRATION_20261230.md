# Night Shift Integration — 2026-12-30

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research branch: `research/multi-team-pilot`; Draft PR #44.
- No changes to `main`, no merge, no force-push, and no production deployment.
- This report distinguishes main-branch production history from the research-branch replay history. Both are simulated portfolio records, not evidence of actual wagers.

## Current GitHub state
- PR #44 remains Open / Draft / unmerged; GitHub reports `mergeable=false`.
- Current PR head after research-only maintenance: `c73bba01a294c443ce824605e256901a1d672f64`.
- Base SHA: `5a4e62641046a0430738b78db16a66baba15a91a`.
- Current compare: diverged, research ahead 1,257 commits / behind 3,975; PR reports 466 changed files.
- The PR diff includes `main.py`, `data/race_results.csv`, and `data/statistics.csv`. The PR description's blanket claim that production prediction code is unchanged is therefore too broad. Keep Draft and do not merge.

## Race-result reconciliation
Fetched `data/race_results.csv` independently from main and research branch.
- Both contain 5,826 rows, 5,826 unique `(date, stadium_number, race_number)` keys, dates 2026-11-24 through 2026-12-30.
- All 5,826 winning combinations and payout amounts match between branches; no missing race keys.
- Prediction outcomes differ: main-hit flags differ on 54 rows, backup-hit flags on 27 rows, and total-return values on 55 rows. This is a prediction-selection difference, not an official result/payout disagreement.
- 2026-12-30 has 192 settled rows in each file. Both record 57 combined-hit races, but main total returns ¥91,000 and research returns ¥80,890. Latest settlement timestamps: main 21:05:29; research 21:16:52 JST.

### Main branch aggregate (recomputed from result rows; matches main statistics.csv)
- 5,826 races; main 845 hits (14.50%); backup 430 (7.38%); combined OR-hit 1,275 (21.88%).
- Stake ¥3,495,600; return ¥2,521,570; net -¥974,030; ROI 72.14%.
- Chronological max drawdown ¥1,092,820, ordering by `settled_at` and using date/stadium/race as deterministic tie-break.
- Largest single-race return ¥91,110; top 3 returns total ¥146,020 (3.61% / 5.79% of total returns).
- Positive net days: 5/37; positive-net venues: 2/24.

### Research branch aggregate (recomputed from its result rows)
- 5,826 races; main 877 hits (15.05%); backup 423 (7.26%); combined OR-hit 1,300 (22.31%).
- Stake ¥3,495,600; return ¥2,517,330; net -¥978,270; ROI 72.01%.
- Chronological max drawdown ¥1,097,060 using the same ordering/tie-break.
- Largest single-race return ¥91,110; top 3 returns total ¥146,020 (3.62% / 5.80% of total returns).
- Positive net days: 5/37; positive-net venues: 1/24.

Interpretation: the research replay has 25 more combined hits, but ¥4,240 less return, ¥4,240 worse net, and ¥4,240 worse max DD than main on the same official outcome/payout cohort. Both portfolios remain substantially loss-making and have weak day/venue breadth. No model is promoted.

## Statistics synchronization defect found and repaired on research branch
Before repair, research `data/statistics.csv` reported only 4,255 races, while research `data/race_results.csv` contained 5,826.
- `main.py` calls `create_statistics(results)`; the function calculates 300-yen main and backup stakes per race, sums their respective returns, and uses main-hit OR backup-hit for total hits.
- The Research Forward Data Capture workflow ran `python main.py` successfully but its final `git add` list omitted `data/statistics.csv`. This explains why the results file advanced while the summary CSV remained stale.
- Fixed the research workflow staging list to include `data/statistics.csv` (commit `f0e5882f8ec74b8fcdb75b15b4651a4e648deca0`; workflow blob `642a7e7e23b7d667c841371d2704f8f11436561b`).
- Rebuilt research `data/statistics.csv` from the 5,826 result rows (commit `c73bba01a294c443ce824605e256901a1d672f64`):
  - Main: 5,826 / 877 / 15.05%; stake ¥1,747,800; return ¥1,286,090; net -¥461,710; ROI 73.58%.
  - Backup: 5,826 / 423 / 7.26%; stake ¥1,747,800; return ¥1,231,240; net -¥516,560; ROI 70.45%.
  - Total: 5,826 / 1,300 / 22.31%; stake ¥3,495,600; return ¥2,517,330; net -¥978,270; ROI 72.01%.
- Re-fetched the updated file and confirmed it now matches the research result rows. The new workflow staging behavior still needs confirmation from a subsequent successful collector run.

## Actions evidence
For the then-current PR head `5cf4e2c0c693ff958d27f6de9daadcb81c8d21e5`, commit-scoped push runs included five completed successes:
- Research Forward Data Capture
- Prediction Logic Tests
- Research Candidate Ranking Tests
- Official course feature control audit
- Snapshot Storage Migration Checks

Research Forward Data Capture job steps all succeeded, including official snapshot import, freshness/coverage validation, running research-branch prediction and settlement capture, full-ranking validation, and committing research capture data only.

After the later statistics repair commit `c73bba0...`, Snapshot Storage Migration Checks run `52773816687` was still in progress at the final check; no conclusion is claimed for it. No successful Actions run has yet been confirmed for the newly updated collector workflow staging fix.

## Morning / afternoon independent audit integration
- Morning provenance audit (2026-12-30) confirms the forward collector runs `main.py` but stages only named files; it also warns about historical preview refreshes, lane/course distinction, refunds, and point-in-time feature provenance.
- Afternoon audit (2026-12-30) independently evaluated 727 backup-shadow rows:
  - Current selection: 214/727 hits (29.44%), stake ¥436,200, return ¥296,320, net -¥139,880, ROI 67.93%, max DD ¥139,970.
  - Baseline backup slot 1: 205/727 (28.20%), same stake, return ¥314,970, net -¥121,230, ROI 72.21%, max DD ¥121,320.
  - Current selection gains 9 hits but returns ¥18,650 less and has ¥18,650 worse max DD. Both are loss-making. Keep current selection in shadow.
- Term-ability audit is retrospective association only (3,049 races); required post-2026-12-14 chronological multivariate holdout outputs were absent. No forward validation claim.
- Non-lane-1 paired portfolio output was absent; no new comparison claim.
- The specialist workflow defines five matrix teams but max-parallel is four; PR text claiming four analyses is stale. It is not five simultaneous jobs.

## Official public result boundary
The official BOAT RACE payout page for 2026-12-30 lists 16-venue results. Repository records were compared only by exact race key; no replay video was opened or analyzed. Official result availability does not by itself establish when a feature snapshot was captured.

## Decisions
- Main production portfolio: negative ROI; no adoption/change.
- Research replay vs main: more hits but lower returns and slightly worse drawdown; HOLD for investigation, not promotion.
- Backup blend: HOLD in shadow; do not promote current selection.
- Term-ability change: HOLD pending chronological untouched holdout.
- Non-lane-1 axis: no new result; prior rejection remains provisional.
- PR #44: keep Draft / unmerged; no merge or production changes.

## Next tasks
1. Check completion of Actions run `52773816687` and any run caused by the latest research commits.
2. Confirm the next successful Research Forward Data Capture run stages and persists both `race_results.csv` and `statistics.csv` at the same commit.
3. Keep a hash/timestamp manifest for paired main-vs-research datasets; retain exact race-key and result/payout equality checks.
4. Add explicit refunds/voids handling and point-in-time feature provenance before treating gross shadow ROI as final.
5. Add race-ordered drawdown, longest losing streak, payout top-1/top-3 sensitivity, daily and venue breakdown to candidate evaluations.
6. Generate a genuinely untouched post-2026-12-14 term-ability holdout.
7. Review PR #44's production-entry/model-file diffs and isolate research instrumentation before any review-ready transition.

No main-branch file, production selection rule, stake setting, or PR merge state was changed.


## Post-integration workflow repair and latest status
- The first collector run after adding `data/statistics.csv` to the staging allowlist (run `52773674850`, head `f0e5882...`) completed import, prediction/settlement capture, and ranking validation successfully. Its commit step failed during safe rebase with the explicit error: `cannot rebase: You have unstaged changes`. The local commit had already included the updated statistics file, confirming the staging fix worked; the push did not complete.
- Updated the research-only collector workflow again (commit `f41f61b782c481d36ac4e21cf2250ddb7df0c438`) to stash remaining ephemeral tracked/untracked workspace outputs after the allowlisted data commit and before fetching/rebasing. No force-push is used.
- A new Research Forward Data Capture run `52774138988` was created for head `f41f61b...`; it was still pending at the final check. Snapshot Storage Migration Checks run `52774138946` was in progress. Neither has a final conclusion yet.
- Current compare after these research-only commits: diverged, 1,259 ahead / 3,976 behind; merge base remains `5a4e62641046a0430738b78db16a66baba15a91a`. PR #44 remains Draft, open, unmerged, and `mergeable=false`; current head is `f41f61b...`.
- The corrected research statistics CSV remains present and internally matches the 5,826 research result rows. The next collector run must confirm that the new stash-before-rebase logic completes a push and that both result and statistics files are persisted at the same remote commit.
