# Night Shift Integration — 2026-12-25

## Scope and safety
- Target: `research/multi-team-pilot`, draft PR #44.
- Observed PR: open, draft, unmerged; head `e980f57872d7fedf48a78bab47302a89fdfc4d36`; base main SHA `5a4e62641046a0430738b78db16a66baba15a91a`.
- No main changes, production logic changes, cherry-pick, merge, or deployment performed.
- This report records read-only comparison of the current main shadow JSONs against older research-branch artifacts.

## Latest prospective fixed-axis result from main (2026-12-25 23:49 JST)
Frozen policy: baseline main axis + six conditional ordered 2nd/3rd pairs; six tickets x ¥100 per settled race.
- Candidate: 171 paired races / 6 dates; 33 hits (19.30%); stake ¥102,600; return ¥123,140; net +¥20,540; ROI 120.02%.
- Baseline: 35 hits (20.47%); same stake; return ¥53,020; net -¥49,580; ROI 51.68%.
- Paired net advantage +¥70,120; candidate hit-rate delta -1.17 pp.
- Candidate-only hits 19; baseline-only 21; both 14; neither 117.
- Largest candidate-only payout ¥38,700. Candidate return capped at ¥10,000 per race: ¥83,420; capped ROI 81.27%, net -¥19,180. Baseline capped return ¥53,020; ROI 51.68%, net -¥49,580.
- Candidate daily returns (Dec 20–25): ¥8,150; ¥41,840; ¥19,700; ¥14,950; ¥17,370; ¥21,130. Baseline: ¥16,880; ¥8,400; ¥8,430; ¥9,310; ¥3,840; ¥6,160. Candidate beats baseline on 5 of 6 dates, but date-level sample remains small.
- Forward lock target 300 races / 15 dates; current 171 / 6, incomplete. JSON does not supply chronological per-race equity, max drawdown, longest losing streak, payout top-1/top-3 shares, or venue dispersion. Do not infer these.
- Decision: HOLD, unchanged frozen policy. Raw ROI is positive but capped ROI below break-even and hit rate lower. No tuning or deployment.

## Latest course-ST result from main (2026-12-25 23:49 JST)
Same settled sample, shadow-only, six tickets x ¥100:
- 942 paired races. Baseline: 149 hits (15.82%), stake ¥565,200, return ¥331,970, net -¥233,230, ROI 58.73%.
- Shrunk course-ST: 163 hits (17.30%), same stake, return ¥426,890, net -¥138,310, ROI 75.53%.
- Recent-form-only: 152 hits (16.14%), return ¥330,610, net -¥234,590, ROI 58.49%.
- Combined: 156 hits (16.56%), return ¥375,330, net -¥189,870, ROI 66.41%.
- Course-ST improves baseline by 1.48 pp hit rate and 16.80 pp ROI but remains loss-making. Recent form degrades course-ST. Maximum DD, payout concentration, date/venue dispersion are not included in this JSON.
- Decision: course-ST HOLD for prospective research; current combined setting REJECT; no production adoption.

## Morning and afternoon independent audits (research branch)
- Morning `MORNING_CLUSTERED_UNCERTAINTY_AUDIT_20261225.md`: 1,714 CSV rows; 842 eligible holdout rows over six dates; zero duplicate keys. Date-cluster bootstrap (20,000 replicates) for composite minus ability-only: top-1 -1.38 pp [−4.19,+1.03], top-2 +1.37 pp [−1.25,+4.45], top-3 -0.79 pp [−3.93,+2.08]. All intervals include zero. 22 venue cells have only 12–56 races; no venue-specific weights justified. This is ranking association, not ticket ROI.
- Afternoon `AFTERNOON_OPPOSITION_AUDIT_20261225.md`: frozen runner-up axis swap underperforms current axis on 1,572 races (16.48% vs 16.67% hit rate; ROI 62.88% vs 63.27%; max DD ¥354,880 vs ¥351,160); REJECT. Three-axis policy is a separate diagnostic, still loss-making at 70.20% ROI; retain research-only. Backup blends k=1/2/3 are all loss-making on 1,034 retrospective races, gross-only with refunds excluded; no adoption. Exact-input parity for second/third ordering covers only 180 rows while 3,015 rows are excluded for missing exact inputs and 105 fallback/other; do not generalize.
- These audits agree that ability+course composite is unproven and that isolated high ROI or hit-rate improvements are insufficient.

## Explicit version mismatch
- Research branch fixed-axis JSON remains 62 races / 2 dates, while main is 171 / 6. Research branch course-ST JSON remains 574 races (last run 2026-12-22), while main is 942. Do not combine these snapshots or describe them as one continuous cohort without same-commit, same-input regeneration.
- Current research branch HEAD is e980f57872d7fedf48a78bab47302a89fdfc4d36. The PR head check on that exact SHA completed successfully at 2026-12-25T14:32:53Z. This is a generic checks run, not evidence that the scheduled four-team workflow ran.
- PR #44's afternoon audit reports 294 commits ahead, 1,749 behind main, and 114 changed files. This is a substantial divergence. Do not merge PR #44 as-is; require a separately reviewed reconciliation or narrowly scoped PRs.

## Pilot workflow / execution
- Workflow file exists and defines four isolated specialist jobs, a summary artifact, push/manual triggers, and schedule cron `15 20 * * *` (05:15 JST).
- This run verified workflow definition but did not establish a successful schedule-triggered execution on the current branch HEAD. Push-trigger success or generic PR checks must not be substituted for scheduled-run proof.
- The workflow is deterministic Python specialist analysis, not multiple autonomous LLM agents. Each team checks out the same `github.sha`; failed team means incomplete, not negative evidence.

## Decisions
- HOLD: fixed-axis conditional pairs (171/300 races, 6/15 dates); raw positive but capped ROI 81.27%, lower hit rate, risk-distribution and venue metrics absent.
- HOLD: shrunk course-ST (942 paired races; ROI 75.53%, still loss-making; DD and venue/payout distribution absent).
- REJECT: current course-ST + recent-form combination.
- REJECT: frozen runner-up axis swap and current backup-blend candidates per afternoon audit.
- HOLD / unproven: term-growth composite, three-axis walk-forward, entry-course probability; ranking or retrospective diagnostics are not ticket-level ROI evidence.
- BLOCKED: official odds edge until exact 120-combination mapping and fresh capture provenance are established.
- NO PRODUCTION ADOPTION.

## Next tasks
1. Keep fixed-axis policy unchanged until 300 paired races and 15 dates; no tuning.
2. Recompute from one frozen commit and exact paired race keys; emit chronological equity, max DD, longest losing streak, payout top-1/top-3 concentration, ¥10,000 cap sensitivity, daily and venue tables.
3. Produce equivalent full risk report for course-ST; compare same race keys and include refunds/returns policy explicitly.
4. Keep research/main snapshot provenance separate; regenerate branch artifacts only in an explicitly versioned research run, not by copying main outputs.
5. Verify a schedule-triggered pilot run on the exact branch head, four jobs, five artifacts, and per-team input SHA.
6. Resolve PR divergence only through a separate reviewed process; do not merge this 114-file, 294-ahead/1,749-behind draft as-is.
7. Continue official odds/preview work only through public authorized sources; no bypass of 403. No video viewed in this run.

## Non-actions
- No main or production code changed.
- No PR merge, cherry-pick, or deployment.
- No race video viewed.
