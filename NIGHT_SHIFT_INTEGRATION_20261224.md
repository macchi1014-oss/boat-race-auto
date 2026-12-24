# Night Shift Integration — 2026-12-24

## Scope and safety
- Research target: `research/multi-team-pilot`, draft PR #44.
- PR #44 is open and draft (observed updated_at 2026-12-24T14:37:56Z); no merge was performed.
- No changes to `main`, live prediction code, scoring, or stakes.
- This report records read-only comparisons from current `main` diagnostics separately from older research-branch artifacts. No branch synchronization was performed.

## Current paired prospective results read from main (2026-12-24 23:33 JST)
### Fixed-axis / conditional ordered 2nd-3rd pairs
- Frozen policy: six tickets x ¥100 per settled race; forward start 2026-12-20; outcomes used only for evaluation.
- Candidate: 141 paired races / 5 dates; 27 hits (19.149%); stake ¥84,600; return ¥102,010; net +¥17,410; ROI 120.579%.
- Contemporaneous baseline: 30 hits (21.277%); same stake ¥84,600; return ¥46,860; net -¥37,740; ROI 55.39%.
- Candidate hit-rate delta -2.128 pp; ROI delta +65.189 pp; paired net delta +¥55,150.
- 16 candidate-only hits, 19 baseline-only, 11 both, 95 neither. Largest candidate-only payout ¥38,700.
- Candidate return capped at ¥10,000 per race: ¥66,870 (ROI 79.0%, net -¥17,730); baseline cap unchanged at ¥46,860 (ROI 55.39%, net -¥37,740).
- Daily candidate returns: Dec 20 ¥8,150; Dec 21 ¥41,840; Dec 22 ¥19,700; Dec 23 ¥14,950; Dec 24 ¥17,370. Baseline daily returns: ¥16,880; ¥8,400; ¥8,430; ¥9,310; ¥3,840 respectively.
- Lock is incomplete: target 300 races / 15 dates. Max drawdown and venue-level dispersion are absent from this JSON; do not infer them.
- Decision: HOLD, continue frozen. Raw ROI is positive but capped ROI is below break-even and candidate hit rate is lower. No tuning or deployment before lock completion and full risk report.

### Course-ST shrink and recent form
- Latest main shadow JSON at 2026-12-24 23:32:52 JST: 854 paired settled races, 855 shadow predictions; no new predictions in this run.
- Baseline: 131 hits (15.34%); stake ¥512,400; return ¥303,430; net -¥208,970; ROI 59.22%.
- Shrunk course-ST: 146 hits (17.10%); same stake; return ¥405,190; net -¥107,210; ROI 79.08%.
- Recent-form-only: 134 hits (15.69%); return ¥307,710; net -¥204,690; ROI 60.05%.
- Combined course-ST + recent form: 138 hits (16.16%); return ¥353,020; net -¥159,380; ROI 68.90%.
- Course-ST improves the paired baseline but remains loss-making. Combining recent form degrades course-ST. Maximum drawdown, payout concentration, date/venue dispersion are not supplied in this summary.
- Decision: course-ST shrink HOLD for prospective research; combined variant reject at current settings; no production adoption.

## Older branch artifact vs current main — explicit version mismatch
- The research branch's `data/fixed_axis_pair_forward_evaluation.json` remains an older snapshot: 62 races / 2 dates (candidate +¥12,790; ROI 134.382%; baseline -¥11,920; ROI 67.957%). It is not the current 141-race / 5-date main result. Do not merge these samples or present them as one continuous report.
- The research branch's `data/course_st_trend_combo_forward_v2.json` remains at 574 paired races, last_run_at 2026-12-22 07:02:58. Current main is 854 paired races. Treat as separate revisions until same commit and inputs are frozen and regenerated.
- Research branch `data/second_gen_risk_audit.json` confirms the earlier 2,071-race / 27-date rejection: baseline ROI 74.82%, net -¥312,830, max DD ¥412,690, 5 positive days; second-gen ROI 66.52%, net -¥416,020, max DD ¥421,320, 3 positive days. Second-gen hit rate is higher (19.56% vs 18.83%) but risk-adjusted outcomes are worse. Reject.
- Research branch `data/racer_term_growth_forward_validation.json`: 842-race test of ability-only vs ability+course top-2 change shows mixed rank metrics and confidence intervals spanning zero; this is ranking association, not ticket-level ROI. Keep composite unproven.

## Capture / operations diagnostics from main at 2026-12-24 23:33 JST
- Official trifecta odds: attempted=0, saved=0, eligible=0, errors=0. No new usable odds captures; this is no eligible sample, not successful odds ingestion.
- Official beforeinfo: 14 venues / 168 races inspected; 0 within the 120-minute capture window; new records=0. No current eligible capture at diagnostic time.
- Boatcast preview: HTTP 403 from holding-list source; skipped due to recent source error; new records=0. Capture remains blocked.
- Main race snapshot schedule audit: first 100 runs of `boat_race_auto` contain 87 manual dispatches and 13 schedule events. Latest schedule event was 2026-12-24T10:09:17Z; schedule-only max gap 433.73 minutes. The near-deadline workflow's first 100 runs include 10 schedule events, latest 2026-12-24T07:18:26Z, schedule-only max gap 380.32 minutes. All-run cadence appears near 15 minutes largely because of manual dispatch/workflow_run events; this does not establish reliable schedule cadence.
- These diagnostics are from `main` and were not copied into the research branch's data.
- Public BOAT RACE official site exposed 2026-12-24 results and payout pages during this run. No race video was viewed.

## Decisions
- REJECT: second-generation model; current evidence is lower ROI, worse net, larger DD, fewer positive days despite a small hit-rate gain.
- HOLD: fixed-axis conditional pairs (141/300 races, 5/15 dates; raw positive but payout-sensitive, capped ROI below 100%, lower hit rate; max DD and venue data missing).
- HOLD: course-ST shrink (ROI 79.08%, still loss-making; risk distribution and venue breakdown missing).
- REJECT current combined course-ST + recent-form setting (inferior to course-ST alone).
- HOLD / unproven: term ability feature and entry-course probability; ranking/probability metrics do not prove ticket-level return.
- BLOCKED: official odds edge analysis (no eligible captures and legacy mapping not verified).
- BLOCKED: Boatcast preview capture (HTTP 403).
- NO PRODUCTION ADOPTION.

## Next tasks
1. Keep fixed-axis candidate locked unchanged through 300 paired races and 15 dates; no tuning.
2. Recompute both fixed-axis and course-ST reports from identical frozen commits and source rows; produce daily and venue tables, cumulative equity, max DD, longest losing streak, top-1/top-3 payout shares, and ¥10,000 payout-cap sensitivity.
3. Reconcile research-branch 62-race / 574-race snapshots against current main 141-race / 854-race outputs only by explicitly recording commit and input provenance; do not combine.
4. Continue course-ST shrink against same-race baseline; test whether its lift persists by venue/date and under payout caps.
5. Restore official odds capture only after verifying official DOM-to-combination mapping and collecting fresh snapshots with 120 combinations per race.
6. Investigate Boatcast 403 source/list failure without bypassing access controls; retain official public sources as fallback.
7. Verify scheduled Research Team Parallel Pilot execution separately from push/manual success; confirm four jobs, five artifacts, and exact branch-head SHA.
8. Do not view or claim to view video unless a public, authorized playable source is actually accessible.

## Explicit non-actions
- No main branch changes.
- No PR merge, cherry-pick, or deployment.
- No production prediction logic or stake changes.
- No video viewed.
