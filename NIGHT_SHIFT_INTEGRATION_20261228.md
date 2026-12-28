# Night Shift Integration — 2026-12-28

## Scope and safety
- Repository: macchi1014-oss/boat-race-auto
- Research ref: research/multi-team-pilot; Draft PR #44.
- No main edits, production changes, merge, force-push, cherry-pick, deployment, or video viewing performed.
- PR #44 is open, Draft, unmerged. Live PR metadata fetched 2026-12-28; reported head SHA: d9efad5fb8d2ab979966372025f8985ec533db44. PR updated_at: 2026-12-28T12:53:21Z.
- Current compare main...research/multi-team-pilot: diverged, research side 839 commits ahead and 3,197 behind; merge base 5a4e62641046a0430738b78db16a66baba15a91a. Compare includes changes to main.py, trifecta_live_model.py, data/predictions.csv and data/race_results.csv. Do not merge this branch wholesale.
- The latest fetched PR head SHA differs from SHAs recorded in earlier same-day audit notes (9936bc8..., 246bf0c..., and earlier 20261227 notes d7a9803... / e6b1afa...). Treat those older run/audit associations as stale or inconsistent. Re-fetch live PR metadata before any review action.

## Current data: keep branch provenance separate

### Research-branch artifacts actually fetched
- data/fixed_axis_pair_forward_evaluation.json SHA b8c62c7084957c6bb66b07615e1f0489d80cdeef:
  - 62 settled paired races / 2 dates; candidate 11 hits (17.742%), stake ¥37,200, return ¥49,990, net +¥12,790, ROI 134.382%.
  - Baseline 13 hits (20.968%), same stake, return ¥25,280, net -¥11,920, ROI 67.957%.
  - Largest candidate-only payout ¥38,700. Candidate return capped at ¥10,000/race is ¥21,290 vs baseline ¥25,280.
  - Target 300 races / 15 dates; lock_complete=false. Not deployable.
- data/course_st_trend_combo_forward_v2.json SHA ce832a4a91ece7d7ad9228c97ede6378751f112c:
  - 574 paired settled races; baseline 81 hits / 14.11%, stake ¥344,400, return ¥209,200, net -¥135,200, ROI 60.74%.
  - Shrunk course-ST 94 hits / 16.38%, same stake, return ¥323,540, net -¥20,860, ROI 93.94%.
  - Recent-form-only ROI 62.36%; combined ROI 78.46%.
  - Last run timestamp 2026-12-22 07:02:58. No new shadow predictions in that artifact.
- These research-ref artifacts are stale relative to the newer main-branch shadow artifacts below. Do not present them as current main results.

### Main-branch snapshots fetched separately (not research-branch evidence)
- data/fixed_axis_pair_forward_evaluation.json SHA c8f0947f139266e61ab0fb1efa94b47f543d3f90:
  - 245 settled paired races / 9 dates; candidate 52 hits (21.224%), stake ¥147,000, return ¥168,040, net +¥21,040, ROI 114.313%.
  - Contemporaneous baseline 53 hits (21.633%), same stake, return ¥87,540, net -¥59,460, ROI 59.551%.
  - Paired net delta +¥80,500; hit-rate delta -0.409 pp.
  - Largest candidate-only payout ¥38,700; ¥10,000/race capped candidate return ¥128,320 (capped ROI 87.29%, net -¥18,680); baseline capped return ¥87,540.
  - Daily candidate returns exceed baseline on 7/9 dates; lose on Dec 20 and 26. 245/300 races and 9/15 dates; lock incomplete. Max DD, longest losing streak, top-3 payout share and venue breakdown absent. Decision HOLD, frozen unchanged.
- data/course_st_trend_combo_forward_v2.json SHA a84208556dee19beb85aebe070740ba565d6cc8c:
  - 1,239 paired settled races; baseline 208 hits / 16.79%, stake ¥743,400, return ¥455,720, net -¥287,680, ROI 61.30%.
  - Shrunk course-ST 223 hits / 18.00%, same stake, return ¥539,050, net -¥204,350, ROI 72.51%.
  - Recent-form-only ROI 56.42%; combined ROI 64.14%.
  - Course-ST alone improves baseline by 1.21 pp hit rate and 11.21 pp ROI but remains loss-making. HOLD for research; reject current combined setting.
- data/statistics.csv SHA a6aa690070cc6a8c20a1e0287d15455b5f9ee05c, main branch:
  - 5,418 races. Main: 766 hits / 14.14%, stake ¥1,625,400, return ¥1,182,990, net -¥442,410, ROI 72.78%.
  - Backup: 402 hits / 7.42%, same stake, return ¥1,172,280, net -¥453,120, ROI 72.12%.
  - Total: 1,168 hits / 21.56%, total stake ¥3,250,800, return ¥2,355,270, net -¥895,530, ROI 72.45%.
- No maximum drawdown, longest losing streak, top-1/top-3 payout concentration or venue-level distribution was present in these summary JSON/CSV snapshots. Mark those metrics missing, not zero.

## Morning / afternoon audit integration
- Morning continuation audit confirms Dec 26 Research Forward Data Capture run #52020135648 failed only at commit/push persistence; import, freshness/coverage validation, capture and full-ranking validation succeeded. Snapshot Storage Migration Checks run #52187362137 succeeded separately and does not prove the failed capture was persisted.
- Morning audit noted Fixed Axis Pair Prospective Lock run #52190830782 succeeded on main. It must not be counted as research-branch execution without artifact provenance.
- Afternoon opposition audit re-evaluated 462 backup-blend settled rows (Dec 24–27), gross-only and refunds excluded:
  - Current selected: 150 hits / 32.47%, stake ¥277,200, return ¥209,370, net -¥67,830, ROI 75.53%, max DD ¥69,250; profitable 0/4 dates and 4/21 venues.
  - Baseline slot 1: 145 hits / 31.39%, same stake, return ¥234,310, net -¥42,890, ROI 84.53%, max DD ¥44,310; profitable 1/4 dates and 6/21 venues.
  - Current blend gains five hits but returns ¥24,940 less and has ¥24,940 worse max DD. All options below 100%; refunds absent. REJECT current selected blend.
- Frozen non-lane-1 runner-up switch trigger-only subset (159 races): current 32 hits / 20.13%, return ¥93,100, stake ¥95,400, net -¥2,300, ROI 97.59%, max DD ¥22,740; switch 29 hits / 18.24%, return ¥89,380, net -¥6,020, ROI 93.69%, max DD ¥28,970. REJECT switch.
- Term multivariate output data/term_ability_change_forward_validation.json is absent at research ref (404); no fresh term-model performance claim.

## Actions verification
- Queried exact current PR head d9efad5... for both schedule and push workflow events; both returned no matching runs.
- This does not establish that all workflows are disabled. It means no run was returned for the exact live PR head/event pair at lookup time.
- The research-team-parallel-pilot workflow exists and defines four isolated specialist jobs plus a summary artifact. Definition is not proof of execution.
- Schedule is configured as cron 20:15 UTC daily (05:15 JST next calendar day). At lookup time, no run for current PR head was returned. Do not claim four-team completion.
- Official BOAT RACE public site search on 2026-12-28 listed the day's payout information for 15 venues; individual official results pages were available (e.g. Omura 11R). This is public context only; it does not prove repository settlement ingestion. Do not mix unsettled races into metrics.
- No official archive download or video viewing was performed.

## Decisions
- HOLD: fixed-axis conditional pairs. Main shadow artifact 245/300 races, 9/15 dates; ROI 114.31% but capped ROI 87.29%, slightly lower hit rate, payout concentration and missing risk/venue metrics. No deployment.
- HOLD: shrunk course-ST alone. Main artifact 1,239 races, ROI 72.51%, improved versus baseline but still materially loss-making.
- REJECT: current course-ST + recent-form combination (64.14% ROI).
- REJECT: current selected backup blend (75.53% gross ROI, lower return and worse DD than slot 1).
- REJECT: frozen non-lane-1 runner-up switch.
- HOLD / unproven: term-growth model until missing post-Dec-14 holdout is regenerated.
- NO PRODUCTION ADOPTION. Main production aggregate remains 72.45% ROI and -¥895,530 net.

## Next tasks
1. Keep fixed-axis policy frozen until 300 settled paired races / 15 dates. Current main snapshot is 245/300 and 9/15; do not tune or backfill with retrospective dates.
2. Add chronological equity, max drawdown, longest losing streak, top-1/top-3 payout share, ¥10,000 cap sensitivity, and daily/venue tables to both fixed-axis and course-ST outputs.
3. Reconcile research-branch shadow artifacts with main-branch prospective artifacts through a documented source-SHA import, without merging broad main changes into the research branch or mislabeling provenance.
4. Repair Research Forward Data Capture persistence in an isolated clean worktree, stage only explicit generated output paths, push normally, then verify remote SHA and expected files. Never force-push.
5. Re-fetch PR #44 and branch refs immediately before review. Current PR head d9efad5... differs from earlier audit SHAs; whole-branch compare is 839 ahead / 3,197 behind and includes production entry-point changes. Do not merge PR #44 as-is.
6. Create a clean research-only branch from current main only after an explicit file allowlist and prove production files are unchanged before any replacement PR.
7. Regenerate the missing term multivariate holdout from a new post-Dec-14 cohort with a new untouched date-block holdout.
8. Confirm schedule-triggered pilot execution on the exact current branch head and verify four specialist artifacts plus the summary artifact.
9. Keep official settlement ingestion separate from official public result availability; no Dec28 model evaluation without exact race-key joins and valid prediction snapshots.
10. No video-analysis claim unless a public, authorized replay was actually opened and inspected.
