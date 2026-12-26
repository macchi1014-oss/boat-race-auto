# Night Shift Integration — 2026-12-26

## Scope and safety
- Repository: macchi1014-oss/boat-race-auto
- Research ref: research/multi-team-pilot; PR #44 remains open and draft according to the current PR search result.
- No main changes, no production scorer changes, no merge, cherry-pick, deployment, or video viewing performed.
- Public web search for this exact repository/workflow produced no indexed current run results. GitHub connector was used for repository files, PR metadata, and branch comparison.

## Fresh same-run findings

### Fixed-axis conditional second/third pairs (main shadow JSON, 2026-12-26)
Frozen policy: baseline main axis plus six conditional ordered second/third pairs; six tickets x ¥100.
- 186 paired settled races across 7 dates; target 300 races / 15 dates; lock incomplete.
- Candidate: 36 hits (19.355%); stake ¥111,600; return ¥127,700; net +¥16,100; ROI 114.427%.
- Contemporaneous baseline: 38 hits (20.430%); same stake; return ¥65,910; net -¥45,690; ROI 59.059%.
- Paired net delta +¥61,790; hit-rate delta -1.075 percentage points.
- Candidate-only hits 21; baseline-only 23; both 15; neither 127.
- Largest candidate-only payout ¥38,700.
- Candidate return capped at ¥10,000 per race: ¥87,980; capped ROI 78.835%; capped net -¥23,620. Baseline capped return ¥65,910; ROI 59.059%.
- Daily candidate returns (Dec 20–26): ¥8,150; ¥41,840; ¥19,700; ¥14,950; ¥17,370; ¥21,130; ¥4,560. Candidate outperformed baseline on 5 of 7 dates.
- Chronological maximum drawdown, longest losing streak, top-1/top-3 payout shares, and venue dispersion are absent. Do not infer.
- Decision: HOLD, frozen unchanged. Positive uncapped ROI is payout-sensitive, capped result is loss-making, hit rate is lower, and risk/venue metrics are missing.

### Course-ST shrinkage (main shadow JSON, last run 2026-12-26 23:18:09)
- 1,028 paired races; six tickets x ¥100; stake ¥616,800 per policy.
- Baseline: 162 hits (15.76%); return ¥383,420; net -¥233,380; ROI 62.16%.
- Shrunk course-ST: 180 hits (17.51%); return ¥471,110; net -¥145,690; ROI 76.38%.
- Recent-form-only: 164 hits (15.95%); return ¥364,900; net -¥251,900; ROI 59.16%.
- Combined: 172 hits (16.73%); return ¥416,810; net -¥199,990; ROI 67.58%.
- Course-ST improves baseline by 1.75 pp hit rate and 14.22 pp ROI, but remains materially loss-making. The recent-form combination is inferior to course-ST alone.
- Max drawdown, payout concentration, and daily/venue dispersion absent.
- Decision: HOLD course-ST alone for research; REJECT current combined setting; no production adoption.

### Morning data-integrity audit (research branch, dated 2026-12-26)
- Term-growth race file: 1,714 rows, 20 dates (Nov 25–Dec 14), zero duplicate race keys, zero missing core ranking fields, no invalid eligible-boat counts. The later holdout remains 842 races over Dec 9–14; no extension beyond Dec 14.
- Non-lane-1 audit: 1,684 rows, zero duplicate keys; generated_at precedes closed_at in every row; frozen trigger condition has zero mismatches. Primary complete-day cohort 1,572 rows; partial Dec 18–21 tail 112 excluded.
- Fixed-axis lock CSV: 1,240 candidate-pair rows correspond to only 62 race events over Dec 20–21; 20 ranks per race, contiguous, zero duplicate conditional tickets. Denominator is 62, not 1,240.
- This research-branch snapshot is older than main's 186-race fixed-axis result. Keep provenance separate.

### Afternoon opposition audit (research branch, dated 2026-12-26)
- Backup blend: 231 settled paired races over only Dec 24–25; six tickets, gross stake ¥138,600; refunds excluded.
- Current selected backup: 77 hits (33.33%), gross return ¥101,550, gross ROI 73.27%, net -¥37,050.
- Baseline backup slot 1: 74 hits (32.03%), gross return ¥120,750, gross ROI 87.12%, net -¥17,850.
- Current selection max hit payout ¥5,820; ¥10,000 cap does not change its return. Slot 1 cap return ¥99,880.
- Chronological gross-only max DD on this 231-row subset: selected ¥37,140; slot 1 ¥42,760; slot 2 ¥49,670; slot 3 ¥68,050. Refunds excluded.
- Daily direction reverses: selected ROI 71.18% vs slot 1 66.39% on Dec 24; selected 75.27% vs slot 1 106.98% on Dec 25. Two dates are insufficient.
- Provenance: 3,456 source probability rows, 307 exact-input replay rows (8.88%), zero parity failures, 134 fallback/other; 3,015 lack exact snapshots. The 231 settled evaluation rows are narrower still.
- Decision: no backup blend adoption; selected policy has a small hit-rate lead but lower gross return and remains loss-making. Require more prospective dates, refunds, venue-stratified uncertainty, and missingness audit.

## PR / branch safety
- Current PR search: PR #44 "Add parallel research team pilot (research-only)" is open and draft; updated 2026-12-26T06:24:54Z. No merge reported.
- Current compare main...research/multi-team-pilot: diverged, research branch 463 commits ahead and 2,262 behind; merge base 5a4e62641046a0430738b78db16a66baba15a91a.
- Compare includes changes to main.py (+72/-27) and trifecta_live_model.py (+48/-8), plus 114 changed paths in the prior PR audit (the current compare response lists the changed-path set but this count may differ as refs move).
- This directly conflicts with PR description's statement that production prediction code is unchanged. Do not merge PR #44 as-is. Inspect exact current PR head and isolate research-only commits before any review.
- The research branch's own fixed-axis JSON is still 62 races / 2 dates; its course-ST JSON is 574 races, last run Dec 22. Main shadow JSONs are 186 and 1,028 respectively. Do not combine them.

## Actions / workflow
- Workflow definition exists; four specialist jobs, isolated artifacts, summary artifact, and schedule cron 15 20 * * * (05:15 JST) are configured.
- This run did not establish a successful schedule-triggered execution on the current branch head. Exact current head SHA and its run list were not returned by the available GitHub search action; public web search returned no indexed run result. A workflow file and schedule declaration are not proof of execution.
- Specialist jobs are deterministic Python analyses, not autonomous LLM agents.

## Decisions
- HOLD: fixed-axis conditional pairs, 186/300 races and 7/15 dates; capped ROI 78.84%, lower hit rate, risk metrics missing.
- HOLD: shrunk course-ST, 1,028 paired races, ROI 76.38%, still loss-making and risk/venue metrics absent.
- REJECT: course-ST + recent-form combination.
- REJECT: current selected backup blend; only 231 paired races, gross-only, lower return than baseline slot 1, unstable across two dates.
- HOLD / unproven: term-growth composite, entry-course probability and other rank-only diagnostics; no ticket-level positive ROI proof.
- NO PRODUCTION ADOPTION.

## Next tasks
1. Keep fixed-axis policy frozen until 300 paired races / 15 dates; do not tune.
2. Recompute chronological equity, max DD, longest losing streak, top-1/top-3 payout concentration, ¥10,000 cap sensitivity, daily and venue tables for fixed-axis and course-ST from exact paired race keys.
3. Extend term-growth holdout beyond Dec 14 using only date-effective prior information; preserve date-cluster uncertainty.
4. Keep the non-lane-1 switch rule frozen; exclude partial days from primary comparisons.
5. For backup blend, resolve 3,015 missing exact-input provenance rows, reconcile refunds, and extend prospective dates before further claims.
6. Verify a schedule-triggered four-team run on the exact branch head, four successful jobs, five artifacts, and matching per-team input SHA.
7. Resolve PR #44's divergence only through a separately reviewed reconciliation. Do not merge its current broad diff.
8. Continue official-source work only through authorized public sources; do not bypass HTTP 403.

## Non-actions
- No main or production code changed.
- No PR state change or merge.
- No video opened or analyzed.
