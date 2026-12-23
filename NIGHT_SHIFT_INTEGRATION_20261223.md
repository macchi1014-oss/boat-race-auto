# Night Shift Integration — 2026-12-23

## Scope and safeguards
- Target: `research/multi-team-pilot`, draft PR #44.
- Production `main` and live prediction logic were not modified.
- No merge, cherry-pick, or deployment was performed.
- Branch HEAD at inspection: `3d3312d05327a0da5a8966e54efc732b0c6336e4` (2026-12-23T06:48:15Z).
- PR #44 remains open, draft, unmerged; head `3d3312d...`, base `main` at `5a4e626...`. GitHub reports mergeable=false.

## Actions / reproducibility
- Latest branch-head PR checks at 2026-12-23T06:48Z: Snapshot Storage Migration Checks, Entry Lane Shadow Tests, and Research Official Beforeinfo Tests all completed successfully.
- Research Team Parallel Pilot workflow is active. Its observed executions in the branch run history were push-triggered on Dec 22; no scheduled run was found for the current branch head. Schedule-only lookup for the current head returned zero runs. Therefore the daily 05:15 JST pilot execution is not yet verified.
- The workflow is deterministic Python matrix analysis, not four autonomous LLM agents; team outputs are isolated artifacts and do not automatically reach consensus or promote a model.

## Newer main-branch shadow observations (not merged into research branch)
These files were read from `main` only as comparison evidence. The branch was not advanced to main's newer HEAD.
1. `data/fixed_axis_pair_forward_evaluation.json` (main commit `671dbc4c...`): locked prospective paired sample now 118 races / 4 dates, target 300 / 15 dates, lock incomplete. Candidate: 22 hits (18.644%), stake ¥70,800, return ¥84,640, net +¥13,840, ROI 119.548%. Contemporaneous baseline: 27 hits (22.881%), same stake, return ¥43,020, net -¥27,780, ROI 60.763%. Candidate has lower hit rate by 4.237 pp; 17 baseline-only hits vs 12 candidate-only hits. Largest candidate-only payout ¥38,700. Candidate return capped at ¥10,000 per race is ¥49,500 (ROI 69.92%, net -¥21,300), still below break-even and payout-sensitive. Only four dates; max drawdown and venue breakdown are not present in this summary. Decision: continue frozen shadow only; no adoption.
2. `data/course_st_trend_combo_forward_v2.json` (main commit `34d64d9e...`): 755 settled paired races. Baseline 113 hits / 14.97%, stake ¥453,000, return ¥277,580, net -¥175,420, ROI 61.28%. Shrunk course-ST 126 hits / 16.69%, return ¥378,970, net -¥74,030, ROI 83.66%. Recent-form-only 114 hits / 15.10%, ROI 62.24%. Combined course-ST + recent form 119 hits / 15.76%, ROI 71.68%, net -¥128,300. All variants remain unprofitable. The combined model is inferior to course-ST alone on this sample. The summary does not include max DD or venue-level dispersion; do not promote.
3. `data/official_trifecta_odds_capture_diagnostics.json` (main HEAD `1873498b...`, captured 2026-12-23 23:17:57 JST): attempted=0, saved=0, eligible_races=0, errors=[]; no new usable odds snapshots. Existing JSONL records identify `legacy_flat_permutation_v0` as mapping_verified=false and explicitly exclude them from combination-level analysis. Odds-based value/market-edge analysis remains blocked until the official DOM-to-combination mapping is verified and fresh captures exist.

## Existing research-branch evidence and reconciliations
- `data/second_gen_risk_audit.json`: paired 2,071 races / 27 dates, fixed ¥600 per race. Baseline 390 hits (18.83%), stake ¥1,242,600, return ¥929,770, net -¥312,830, ROI 74.82%, max DD ¥412,690, 32 consecutive misses, 5 positive days; top-1 return share 9.80%, top-3 15.65%. Second generation 405 hits (19.56%), same stake, return ¥826,580, net -¥416,020, ROI 66.52%, max DD ¥421,320, 32 consecutive misses, 3 positive days; top-1 return share 3.51%, top-3 10.09%. Both lose; second generation's hit-rate lift does not offset worse ROI, net, DD and positive-day count. Keep second generation rejected.
- `data/racer_term_feature_audit.json`: current branch snapshot covers 3,049 complete races (not the 4,141 count in an older report). `term_ability_change` top-1 20.50%, top-3 57.13%, but this is retrospective single-feature association, not ticket ROI or incremental lift. The branch's `data/racer_term_growth_forward_validation.json` has a 842-race test; adding course top-2 change to ability-only reduced top-1 by 1.10 pp and top-3 by 0.90 pp, with confidence intervals spanning zero. Keep ability-only as a candidate for a prospective ticket-level test; reject the tested composite as an established improvement.
- `data/second_gen_race_flow_summary.json` and cross-analysis are descriptive only; raw technique codes remain unmapped and cannot be treated as individual racer action labels.
- `ENTRY_COURSE_CHANGE_SHADOW_VALIDATION_20261223.md`: binary entry-change probability improved Brier/logloss on 4,608 observations over five holdout dates, but does not predict destination course or demonstrate trifecta ROI. `JOINT_RACER_ENTRY_COURSE_SHADOW_20261223.md` reports a six-class prior-date-only model with small overall gains; changed-boat subset still has weak top-1 destination accuracy. Keep research-only pending longer venue-stratified prospective validation.
- Official-beforeinfo ablation: `CORRECTION_ABLATION_COUNTS_RECONCILE_20261222.md` supersedes the erroneous count-mismatch note. Current branch JSON reports 315 unique / 314 settled, while the newer main correction describes 344 / 343. This is a branch-vs-main revision/data-version difference, not proof of a same-revision CSV/JSON mismatch. Recompute only after freezing a single revision and same inputs. The causal interpretation remains limited: course_number is not a predictor feature in current scorer; exhibition-only remains below break-even and payout-concentrated.

## Decision ledger
- **Reject:** second-generation model for deployment; current evidence shows lower ROI, greater loss and drawdown despite slightly higher hit rate.
- **Hold:** fixed-axis/conditional-pair challenger (118/300 races, 4/15 dates; positive raw net but hit rate lower, payout sensitivity, incomplete lock); course-ST shrink candidate (ROI improved to 83.66% but still loss); term ability change (ranking association only); racer-entry course probability (probability-score improvement only).
- **Reject for causal interpretation:** old exhibition/course ablation as proof that course is irrelevant or that exhibition causes ROI lift. Keep corrected same-input experiment as descriptive shadow only.
- **Blocked:** official odds/market-edge evaluation until valid mapping and fresh captures.
- **No production adoption.**

## Next tasks (ordered)
1. Keep fixed-axis six-ticket policy frozen; continue to 300 paired settled races and 15 dates. Add date/venue tables, cumulative equity, max drawdown, longest losing streak, payout top-1/top-3 shares, and capped-payout sensitivity to every report. Do not tune during lock.
2. Reconcile fixed-axis outputs from one exact commit and source CSV; independently recompute stake, hits, returns and daily sums. Preserve missing max-DD/venue metrics as missing, not inferred.
3. Run the research-only four-arm official-beforeinfo experiment from identical reconstructed inputs and same saved snapshot on one frozen revision; ensure course-only actually changes a research scorer before claiming a course effect.
4. Continue term_ability_change alone in a paired chronological shadow against the same baseline; report exact trifecta ticket metrics, not just rank accuracy.
5. Continue destination-course prediction with strict prior-date cutoff, venue × registered-entry calibration, and a frozen six-ticket portfolio overlay; include actual course-change subset metrics.
6. Verify the scheduled four-team pilot trigger on its next scheduled opportunity; confirm all four jobs, expected outputs, and artifact upload. A push-triggered success does not prove schedule reliability.
7. Repair and verify official odds mapping against the official page's DOM structure before storing any combination-level odds; then capture new odds snapshots and verify 120 combinations per race.
8. Do not view or claim to view race video unless a public, authorized playable source is actually accessible.

## Explicit non-actions
- No production/main code changes.
- No PR merge, no cherry-pick from main, no change to live scoring or stakes.
- No race video viewed in this run.


## Final live-data and cadence check at 2026-12-23 23:18 JST (main)
A last refresh after the initial integration found:
- `data/race_snapshot_capture_diagnostics.json`: first 100 runs show 79 manual dispatches and 21 schedule events for `boat_race_auto`; the maximum any-run gap is 15.23 minutes, but the maximum schedule-only gap is 71.65 minutes. The apparent ~15-minute cadence is largely manual dispatch and must not be presented as a reliable scheduled cadence.
- `data/official_beforeinfo_capture_diagnostics.json`: 14 venues / 168 races with valid deadlines, but 0 races currently inside the 120-minute capture window; attempted=0 and new_records=0. Historical probe succeeded (HTTP 200), so source access is possible, but there was no current eligible capture at this timestamp.
- `data/boatcast_preview_capture_diagnostics.json`: holding-list request returned HTTP 403; capture was skipped due to recent source error. Boatcast preview capture remains blocked at this run.
- `data/official_trifecta_odds_capture_diagnostics.json`: attempted=0, saved=0, eligible=0, errors=0. This is no eligible sample, not a successful fresh odds capture.
- Latest main commit at inspection: `43f2bec02a0e499be1c6b02253a3fe3adfe695b2` (automated diagnostics only). The research branch was not synchronized to it.

These observations supersede any implication that all capture pipelines are currently producing fresh data. Near-deadline capture quality and scheduled cadence remain unresolved.
