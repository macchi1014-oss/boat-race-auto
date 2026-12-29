# Night Shift Integration — 2026-12-29

## Scope / safety
- Repository: macchi1014-oss/boat-race-auto
- Research ref: research/multi-team-pilot; Draft PR #44.
- This run changed no main ref, no production prediction code, no live selection policy, no stakes, and did not merge, rebase, reset, or force-push PR #44.
- Official public BOAT RACE results/payout page for 2026-12-29 was checked. It listed 18-venue payout coverage; an official Gamagori 3R result page showed 5-3-2 / ¥17,120. Public result availability is not proof that the repository ingested those settlements.
- No replay video was opened or analyzed.

## Current main-branch performance artifacts (fetched 2026-12-29)
### data/statistics.csv
Blob SHA 1493d7b50638e9b4da8b5dca348203c9306fa515; 5,634 races:
- Main: 801 hits / 14.22%; stake ¥1,690,200; return ¥1,215,680; net -¥474,520; ROI 71.93%.
- Backup: 417 hits / 7.40%; same stake; return ¥1,214,890; net -¥475,310; ROI 71.88%.
- Total: 1,218 hits / 21.62%; stake ¥3,380,400; return ¥2,430,570; net -¥949,830; ROI 71.90%.
- This CSV has no maximum DD, losing streak, payout concentration, or venue/day decomposition. Those metrics are missing, not zero.

### data/fixed_axis_pair_forward_evaluation.json
Blob SHA 6ae88f4ac0ed0612145ed16aca4cbf2b99c30a4a; prospective frozen cohort:
- Candidate: 272 paired settled races / 10 dates; 59 hits / 21.691%; stake ¥163,200; return ¥187,240; net +¥24,040; ROI 114.73%.
- Contemporaneous baseline: 58 hits / 21.324%; same stake; return ¥97,140; net -¥66,060; ROI 59.522%.
- Paired deltas: hit rate +0.367 percentage points, ROI +55.208 points, net +¥90,100.
- Candidate-only hits 34; baseline-only hits 33; both 25; neither 180.
- Largest candidate-only payout ¥38,700. Candidate return capped at ¥10,000/race: ¥147,520, equivalent to 90.39% ROI and -¥15,680 net. Baseline capped return ¥97,140.
- Daily candidate returns exceeded baseline on several dates, but this is only 10 dates. No maximum DD, longest losing streak, top-3 payout share, or venue breakdown is present.
- Target remains 300 races / 15 dates; lock_complete=false. This is simulated shadow evaluation, not actual wagering. Do not tune during the lock.
- Decision: HOLD. The uncapped profit is payout-sensitive and the capped result is loss-making; sample target is incomplete.

### data/course_st_trend_combo_forward_v2.json
Blob SHA d953a50c924230393b02c84916e0d48006ae13ad; 1,366 paired settled races:
- Baseline: 231 hits / 16.91%; stake ¥819,600; return ¥507,430; net -¥312,170; ROI 61.91%.
- Shrunk course-ST: 244 hits / 17.86%; same stake; return ¥582,830; net -¥236,770; ROI 71.11%.
- Recent-form only: 230 hits / 16.84%; return ¥476,510; net -¥343,090; ROI 58.14%.
- Combined: 236 hits / 17.28%; return ¥524,260; net -¥295,340; ROI 63.97%.
- Course-ST improves baseline by 0.95 points hit rate and 9.20 points ROI but remains materially loss-making. Recent-form combination is worse than course-ST alone.
- Max DD, venue/day stability, payout top-1/top-3 concentration are absent. Decision: HOLD course-ST alone for research; REJECT current combined setting.

## Research-branch provenance (fetched separately)
- research/multi-team-pilot/data/fixed_axis_pair_forward_evaluation.json blob b8c62c7084957c6bb66b07615e1f0489d80cdeef remains 62 races / 2 dates, candidate 11 hits, ¥37,200 stake, ¥49,990 return, +¥12,790, ROI 134.382%; baseline 13 hits, same stake, ¥25,280 return, -¥11,920, ROI 67.957%. Candidate's ¥38,700 top payout removed under ¥10,000 cap leaves ¥21,290 versus baseline ¥25,280. Lock incomplete.
- research/multi-team-pilot/data/course_st_trend_combo_forward_v2.json blob ce832a4a91ece7d7ad9228c97ede6378751f112c remains 574 races; baseline ROI 60.74%, shrunk course-ST 93.94%, recent form 62.36%, combined 78.46%; last run timestamp 2026-12-22 07:02:58; no new shadow predictions in that artifact.
- These branch artifacts are stale relative to main prospective artifacts. Do not label main data as research-branch execution or merge provenance.

## Morning / afternoon audit integration
### Morning: MORNING_DATA_PROVENANCE_AUDIT_20261229.md
- Reported PR #44 head e3f27a95331482f665e5693732ebfbf4cdc9bf44; base 5a4e62641046a0430738b78db16a66baba15a91a.
- At that audit time, branch comparison was 913 ahead / 3,364 behind.
- Official historical term/race/program downloads are available from the official download page; no archive was downloaded or parsed in that audit.
- Term-ability holdout still ends 2026-12-14; no new untouched post-Dec-14 holdout was generated.
- A prior Research Forward Data Capture persistence failure remained unresolved; successful storage migration checks do not prove the failed capture was persisted.

### Afternoon: AFTERNOON_OPPOSITION_AUDIT_20261229.md
- Reported PR #44 head f3fd8d8102a08d37b131419f413e89ef9f540ebd; base same; open, Draft, unmerged, mergeable=false.
- At that audit time, branch comparison was 991 ahead / 3,534 behind; paginated PR file list had 345 paths including 14 workflows.
- Independent backup blend recomputation: 574 settled rows, five dates, six tickets / ¥600 per race, gross before refunds:
  - Current selected: 177 hits / 30.84%; return ¥240,470; net -¥103,930; ROI 69.82%; max DD ¥104,020.
  - Baseline slot 1: 172 hits / 29.97%; return ¥270,340; net -¥74,060; ROI 78.50%; max DD ¥74,150.
  - Current selection gains five hits but returns ¥29,870 less and has ¥29,870 worse max DD. Profitable dates: 0/5 current vs 1/5 baseline; profitable venues: 4/23 vs 5/23.
  - Current max payout ¥8,050; baseline max ¥30,870. A ¥10,000 per-race cap leaves current ROI 69.82% vs baseline 72.31%; removing baseline's top ¥30,870 payout leaves baseline ROI 69.52%. Report uncapped and concentration-sensitive views together.
  - Refunds excluded; do not call these final refund-adjusted settlements.
- Exact-input PL/k=2 cohort: 3,372 total rows, only 588 exact feature captures (17.44%); 372 settled. Frozen inference replay matched 372/372 joined rows. Retrospective 372-race results: PL 3+3 113 hits / 30.38%, stake ¥223,200, return ¥152,010, ROI 68.10%; k=2 115 hits / 30.91%, same stake, return ¥171,170, ROI 76.69%; stored baseline 68 hits / 18.28%, return ¥153,960, ROI 68.98%. All below break-even and exact-input subset is selected/non-representative; keep retrospective only.
- Non-lane-1 switch: no new challenger run; prior rejection unchanged.
- Term multivariate output missing at research ref; no new performance claim.
- PR diff includes main.py, trifecta_live_model.py, backup_blend_live_shadow.py and workflow files. Instrumentation/replay additions were observed, but production entry-point/model files are touched. Blanket claim that production prediction code is unchanged is too broad. Do not merge PR #44 as-is.

## Current live repository compare / PR discrepancies
- GitHub compare main...research/multi-team-pilot during this run: status diverged; research side 1,030 commits ahead and 3,693 behind; merge base 5a4e62641046a0430738b78db16a66baba15a91a.
- Compare file sample includes data/race_results.csv (+1,379) and main.py (+80/-28).
- Paginated PR #44 file list contains 345 paths, including main.py, trifecta_live_model.py, data/race_results.csv, and 14 workflow files.
- Morning and afternoon audit notes record different PR head SHAs (e3f27a9... vs f3fd8d8...). Exact-head workflow lookups for both SHAs returned no schedule or push runs. Do not claim an Actions success for either.
- A separate pair-capture runner validation on commit 338cf96fc1482ef2e4f5bd008dfa43f8c2cece18 succeeded: Prediction Logic Tests run 52418831240 (60 tests) and Snapshot Storage Migration Checks run 52418831226. This validates runner tests only, not a live capture. Batch 374 says first scheduled execution and first real-data persisted pair remain unverified.
- The live PR metadata search confirms #44 remains open, Draft, updated 2026-12-29 12:41 UTC. This run did not obtain a single authoritative PR head SHA via the PR metadata connector; the two audit SHAs conflict, so head-specific CI provenance remains unresolved.

## main.py implementation cross-check
- Current main.py uses five ranked metrics: national win rate, local win rate, motor top-2 rate, average start timing, and exhibition time.
- A metric is ignored unless all six boats have a value; fewer than three usable metrics rejects the race.
- It ranks the top four boats, generates ordered trifecta permutations, takes three main tickets from the highest first-axis and three backup tickets from a different first-axis.
- It settles predictions against results, calculates main/backup/total statistics, and writes data/statistics.csv.
- The main statistics CSV fetched in this run is internally arithmetically consistent: main + backup stake = total stake; returns and profit add to total; ROI = return/stake. This confirms aggregation consistency, not independent correctness of every upstream official result.
- No source code was changed.

## Decisions
- HOLD: fixed-axis + conditional second/third pairs (272/300 races, 10/15 dates); cap ROI 90.39%, top payout ¥38,700, risk/venue metrics missing.
- HOLD: shrunk course-ST alone (1,366 races, 71.11% ROI; still -¥236,770).
- REJECT: current course-ST + recent-form combination (63.97% ROI).
- REJECT: current selected backup blend versus baseline slot 1 (fewer returns, worse max DD despite +5 hits).
- HOLD / retrospective only: exact-input k=2 blend; 17.44% exact-input coverage and all policies below 100% ROI.
- HOLD / unverified: term-ability model pending untouched post-Dec-14 holdout.
- NO PRODUCTION ADOPTION. Current main aggregate: 5,634 races, 71.90% ROI, -¥949,830.

## Next tasks
1. Keep fixed-axis policy frozen until 300 settled paired races / 15 dates. Current main artifact 272/300 and 10/15; do not backfill with retrospective dates or tune during lock.
2. Add chronological equity, maximum drawdown, longest losing streak, top-1/top-3 payout shares, ¥10,000 cap sensitivity, and daily/venue tables to fixed-axis and course-ST outputs.
3. Reconcile research-branch shadow artifacts with main prospective artifacts only through an explicitly documented source-SHA import; preserve provenance and do not merge broad main changes into the research branch.
4. Resolve PR #44 HEAD SHA mismatch and inspect exact current diff; do not merge the 345-file divergent branch.
5. Confirm pair-capture schedule execution and first actual pre-deadline JSONL persisted to the research branch; current CI success is unit-test evidence only.
6. Regenerate term-ability holdout using a fresh post-2026-12-14 cohort with a new untouched date-block holdout.
7. For Dec 29 official results, require exact date/venue/race key joins and valid pre-deadline predictions before adding any settled outcomes to research metrics.
8. Keep video analysis unclaimed unless an authorized public replay is actually opened and inspected.
