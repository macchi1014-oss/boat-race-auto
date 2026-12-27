# Night Shift Integration — 2026-12-27

## Scope / safety
- Repository: macchi1014-oss/boat-race-auto
- Research branch: research/multi-team-pilot; PR #44.
- No main edits, production logic edits, merge, cherry-pick, deployment, or video viewing performed.
- Current GitHub PR search: #44 open, Draft, updated 2026-12-27T14:06:25Z. It remains unmerged.
- Branch compare main...research/multi-team-pilot: diverged, research branch 650 commits ahead and 2,679 behind; merge base 5a4e62641046a0430738b78db16a66baba15a91a. Compare lists 212 changed files, including main.py (+80/-28), data/predictions.csv and data/race_results.csv. This contradicts the PR body claim that production code and live scoring remain unchanged. Whole-branch merge is unsafe.
- A second compare against the head SHA recorded in the Dec 27 afternoon audit (e6b1afac67013ab633f61c01de6f978b471da828) returned 594 ahead / 2,679 behind and 212 changed files, including main.py (+80/-28), trifecta_live_model.py, predictions and race results. The morning audit recorded a different PR head SHA (d7a9803b1c8ff7b2813dc51ce7099487dfc6e69a); the two same-day audit records disagree on PR head. Re-fetch the PR head before any future review.
- PR #44 must remain Draft/unmerged. Do not merge as-is. Rebuild a clean research-only branch from current main and prove production files are unchanged before proposing a smaller PR.

## Fresh main-branch shadow data (not research-branch data)
These current main JSONs are reported separately and must not be mixed with older research-branch snapshots.

### Fixed-axis conditional second/third pairs
- 219 settled paired races, 8 dates, six tickets x ¥100.
- Candidate: 40 hits (18.265%); stake ¥131,400; return ¥141,500; net +¥10,100; ROI 107.686%.
- Contemporaneous baseline: 44 hits (20.091%); same stake; return ¥74,650; net -¥56,750; ROI 56.811%.
- Paired net delta +¥66,850; hit-rate delta -1.826 percentage points.
- Largest candidate-only payout ¥38,700.
- Candidate ¥10,000-per-race capped return ¥101,780; capped ROI 77.46%; capped net -¥29,620. Baseline capped return ¥74,650; ROI 56.81%.
- Candidate out-returned baseline on 5/8 dates (Dec 21, 22, 23, 24, 25); lost on Dec 20, 26, 27.
- 219/300 races and 8/15 dates; lock incomplete. Max DD, longest losing streak, payout top-3 share and venue breakdown are absent.
- Decision: HOLD, frozen unchanged. Uncapped ROI is positive but payout-cap sensitivity is loss-making, hit rate is lower, and required risk/venue metrics are missing.

### Course-ST shrinkage
- 1,137 paired settled races; six tickets x ¥100.
- Baseline: 187 hits (16.45%); stake ¥682,200; return ¥429,240; net -¥252,960; ROI 62.92%.
- Shrunk course-ST: 203 hits (17.85%); same stake; return ¥510,340; net -¥171,860; ROI 74.81%.
- Recent-form-only: 186 hits (16.36%); return ¥395,320; net -¥286,880; ROI 57.95%.
- Combined: 193 hits (16.97%); return ¥448,130; net -¥234,070; ROI 65.69%.
- Course-ST improves baseline by 1.40 pp hit rate and 11.89 pp ROI, but remains loss-making. Recent-form combination is materially worse than course-ST alone.
- Max DD, longest losing streak, payout concentration, daily/venue dispersion are absent in summary.
- Decision: HOLD course-ST alone for research; REJECT current combined setting; no production adoption.

### Main production statistics snapshot
- data/statistics.csv currently reports 5,238 races.
- Main: 738 hits / 14.09%; stake ¥1,571,400; return ¥1,153,740; net -¥417,660; ROI 73.42%.
- Backup: 387 hits / 7.39%; stake ¥1,571,400; return ¥1,123,030; net -¥448,370; ROI 71.47%.
- Total: 1,125 hits / 21.48%; stake ¥3,142,800; return ¥2,276,770; net -¥866,030; ROI 72.44%.
- This is a main-branch aggregate, not a candidate shadow result. It must not be conflated with forward research comparisons.

## Morning / afternoon audit integration
- Morning data/workflow audit: term-development panel is available, but the frozen term-growth holdout still ends Dec 14 (842 races Dec 9–14); no fresh post-Dec-14 holdout output. Course-growth composite remains unproven.
- Morning audit reports Research Forward Data Capture run #52020135648 failed after validation because safe-push retry hit a dirty worktree during git rebase. Validation had 192 same-day prediction rows with valid 24-combination rankings; incomplete persistence is not a completed capture.
- Snapshot Storage Migration Checks run #52020407116 succeeded later, but it does not repair the failed capture push.
- Afternoon audit independently recomputed 1,572 paired races (Dec 8–17) for the frozen non-lane-1 switch: current 262 hits / 16.67%, return ¥596,770, stake ¥943,200, net -¥346,430, ROI 63.27%, max DD ¥351,160, 1/10 positive days, 0/22 positive venues. Frozen runner-up switch: 259 hits / 16.48%, return ¥593,050, net -¥350,150, ROI 62.88%, max DD ¥354,880, 1/10 positive days, 0/22 positive venues. Reject this specific switch.
- Afternoon backup audit: 334 settled paired races over Dec 24–26, gross-only (refunds excluded). Current selected: 110 hits / 32.93%, stake ¥200,400, return ¥152,590, net -¥47,810, ROI 76.14%, max DD ¥48,960. Baseline slot 1: 105 hits / 31.44%, same stake, return ¥168,130, net -¥32,270, ROI 83.90%, max DD ¥44,240. Current selection has +5 hits but ¥15,540 less return and ¥4,720 worse DD; daily direction reverses and neither is profitable. No adoption.
- Probability replay provenance remains weak: only 307/3,456 rows exact-input replay (8.88%); 3,015 rows lack exact snapshots. No broad claim from the selected subset.
- Term multivariate holdout output is missing at current research ref; no new independent performance claim.

## Actions verification
- Fetched scheduled and push runs by exact SHA for both PR head SHAs recorded in Dec 27 audit notes (d7a9803... and e6b1afa...): no runs returned. Combined status for e6b1afa... returned no statuses.
- Fetched schedule runs for current main commit 52f9226...: none. This does not prove there were no runs on other SHAs, but it does not establish a successful scheduled pilot execution on the reviewed PR head.
- Workflow file exists and defines four deterministic specialist jobs plus a summary artifact. Definition is not proof of execution; no four-team run is claimed complete for this review.
- The Dec 27 morning audit records a failed capture push and a separate successful snapshot migration check. Keep these as distinct workflow outcomes.

## Decisions
- HOLD: fixed-axis conditional pairs; 219/300 races, 8/15 dates; uncapped ROI 107.69%, but capped ROI 77.46%, hit rate below baseline, payout concentration and drawdown/venue metrics missing.
- HOLD: shrunk course-ST; 1,137 races, ROI 74.81%, improved versus baseline but still materially loss-making.
- REJECT: current course-ST + recent-form combination.
- REJECT: current selected backup blend versus baseline slot 1 on the 334-row gross-only cohort.
- REJECT: frozen non-lane-1 runner-up switch in its 1,572-race paired cohort.
- HOLD / unproven: term-growth and multivariate term models until missing post-Dec-14 holdout output is regenerated with a frozen untouched cohort.
- NO PRODUCTION ADOPTION.

## Next tasks
1. Keep fixed-axis policy frozen until 300 settled paired races / 15 dates; no tuning or retrospective condition selection.
2. Add chronological equity, max drawdown, longest losing streak, top-1/top-3 payout share, ¥10,000 cap sensitivity, and daily/venue tables to both fixed-axis and course-ST outputs.
3. Repair Research Forward Data Capture's dirty-worktree/rebase failure using isolated clean worktree or safe stash/restore, then verify intended commit SHA and all expected files on remote; never force-push.
4. Resolve the two inconsistent PR head SHAs and re-fetch actual PR head/base. Do not merge the divergent PR.
5. Create a clean research-only branch from current main; cherry-pick only audited research files if appropriate, and demonstrate no production-file changes before creating a replacement draft PR.
6. Regenerate missing term multivariate holdout output only after defining a clean post-Dec-14 source cohort and preserving a new untouched date-block holdout.
7. Audit the 3,015 missing exact-input probability snapshots and report eligible/excluded counts before interpreting backup blend comparisons.
8. Confirm schedule-triggered pilot execution on the exact current branch head and verify all four specialist artifacts plus summary.
9. Do not claim video analysis; no replay video was opened in this run.
