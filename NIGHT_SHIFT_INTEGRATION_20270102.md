# Night Shift Integration — 2027-01-02

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research branch: `research/multi-team-pilot`; PR #44 remains Draft / unmerged.
- Only the research-branch `data/statistics.csv` and this report were written.
- No main write, production prediction change, PR mutation, merge, workflow dispatch, or video viewing.
- All amounts are hypothetical shadow accounting, not actual wagers.

## 1. Fresh official-source check (2027-01-02)
- Official BOAT RACE payout page for 2027-01-02 reports a 17-venue schedule; some events are cancelled or delayed and the page showed a mixture of settled and not-yet-populated rows at lookup time.
- Official race index: https://www.boatrace.jp/owpc/pc/race/index?hd=20270102
- Official payout page: https://www.boatrace.jp/owpc/pc/race/pay?hd=20270102
- The repository results CSV contains 181 rows dated 2027-01-02. These rows were not individually re-matched against the official payout page in this run; no claim of row-level official verification is made.
- No replay video was opened.

## 2. Results/statistics synchronization — repair performed
Fetched both branches directly:
- `data/race_results.csv`: main and research blob SHA both `d2e2139405d1019970ec50d44c9bda5e402758be`.
- 6,366 data rows; 181 rows dated 2027-01-02.
- `data/statistics.csv` was stale on research at 6,185 races (blob SHA `90d30e54019644274c9641871f09d7ec83ce278c)); main had 6,366 races (blob SHA `f95798fc129b71fb3b45c01e3bcec1ba11a64810`).
- Copied the exact current main statistics content to research only. Update commit: `9dc06951e00d072480673b1d80fe7ec7bba3d93f`.
- Re-fetched research statistics; blob SHA now matches main exactly: `f95798fc129b71fb3b45c01e3bcec1ba11a64810`.
- No independent recomputation of all row-level payouts was performed in this run; the repair synchronizes the published aggregate with main rather than independently validating every outcome.

### Current aggregate (same published statistics content on main and research)
| Metric | Main picks | Backup picks | Total |
|---|---:|---:|---:|
| Races | 6,366 | 6,366 | 6,366 |
| Hits | 952 | 487 | 1,439 OR-hits |
| Hit rate | 14.95% | 7.65% | 22.60% |
| Stake | ¥1,909,800 | ¥1,909,800 | ¥3,819,600 |
| Return | ¥1,362,760 | ¥1,383,080 | ¥2,745,840 |
| Net | -¥547,040 | -¥526,720 | -¥1,073,760 |
| ROI | 71.36% | 72.42% | 71.89% |

The published statistics file does not contain payout distribution, max drawdown, losing streak, or date/venue stability. Those measures are not inferred from the aggregate file.

## 3. Fixed-axis forward evaluation (main-side latest; research copy stale)
Source: `data/fixed_axis_pair_forward_evaluation.json` on main, blob SHA `cd65e174861ce5eadb37c25aa3fc1c6b9f6d49a3`.
- 381 paired settled races, 14 dates; lock target is 300 races AND 15 dates; `lock_complete=false`.
- Candidate: 90 hits / 23.622%; stake ¥228,600; return ¥238,710; net +¥10,110; ROI 104.42%.
- Contemporaneous baseline: 93 hits / 24.409%; same stake; return ¥157,870; net -¥70,730; ROI 69.06%.
- Paired delta: hit rate -0.787 percentage points; ROI +35.364 points; net +¥80,840.
- Candidate-only largest payout: ¥38,700.
- Candidate return capped at ¥10,000/race: ¥198,300; ROI 86.75%; net -¥30,300.
- Candidate has fewer hits than baseline and loses money under the cap sensitivity. Top-3 payout concentration, max DD, and venue-level metrics are absent.
- Research copy remains stale; do not describe this main-side shadow result as an independently stored research-branch result.
- Decision: HOLD; no promotion.

## 4. Course-ST forward evaluation (main-side latest; research copy stale)
Source: `data/course_st_trend_combo_forward_v2.json` on main, blob SHA `d94ea635bf35ce1d26ff8f03bc5ca20f645348a2`; last run 2027-01-02 19:59:03.
- 1,517 paired settled races; six tickets x ¥100.
- Baseline: 263 hits / 17.34%; stake ¥910,200; return ¥598,770; net -¥311,430; ROI 65.78%.
- Shrunk course-ST: 275 hits / 18.13%; same stake; return ¥647,910; net -¥262,290; ROI 71.18%.
- Recent form: 261 hits / 17.21%; return ¥572,430; net -¥337,770; ROI 62.89%.
- Combined: 267 hits / 17.60%; return ¥588,230; net -¥321,970; ROI 64.63%.
- Course-ST adds 12 hits and 5.40 ROI points versus baseline but remains ¥262,290 loss-making. The current combined model is worse than course-ST alone.
- Date/venue breakdown, max DD, losing streak, and payout concentration are absent from this JSON.
- Research copy remains stale at 574 races, last run 2026-12-22 07:02:58.
- Decision: HOLD course-ST alone in shadow; reject the current recent-form combination for promotion.

## 5. Afternoon independent opposition audit (2027-01-02)
Source: `AFTERNOON_OPPOSITION_AUDIT_20270102.md` on research branch.
- 1,116 unique races, 9 dates (2026-12-24 to 2027-01-01), 24 venues; duplicates 0.
- Current backup selection: 343/1,116 hits (30.735%); stake ¥669,600; return ¥484,790; net -¥184,810; gross ROI 72.400%; chronological max DD ¥188,080.
- Baseline backup slot 1: 324/1,116 hits (29.032%); same stake; return ¥513,840; net -¥155,760; gross ROI 76.738%; max DD ¥182,150.
- Current selection gains 19 hits (+1.703 pp) but returns ¥29,050 less and has ¥5,930 worse max DD.
- ¥10,000 cap: current ROI 72.251%, baseline 70.012%; remove each policy's own largest winning payout: current 70.757%, baseline 71.698%. Tail treatment reverses ordering; neither policy is profitable.
- Daily gross-return wins: current 4, baseline 4, tie 1. Venue wins: current 14, baseline 6, tie 4; venue sample sizes vary 13–65, descriptive only.
- All 1,116 capture timestamps precede settlement; minimum lead 3.82 minutes. This does not prove every feature was available as-of capture; official snapshot hashes and per-feature provenance remain necessary.
- Decision: SHADOW ONLY; no robust profitability advantage.

## 6. New paired-capture timing correction (PR #55)
GitHub PR search found new Draft PR #55, “Enforce as-of official snapshots for paired capture”.
- It requires the latest official beforeinfo snapshot captured at or before paired prediction time; missing or future-dated snapshots are held.
- Window revised from 12–20 minutes to 1–13 minutes before deadline based on observed official snapshot availability on Jan 2.
- Dedicated regression suite: 9/9 passed.
- Latest paired-capture workflow completed import audit, capture, validation, and commit/no-op handling.
- However, the latest real-data attempt wrote 0 new paired rows: 193 outside the window, 9 already captured, 2 without a valid as-of snapshot. The old window had 0 new eligible rows from 14 official snapshot rows.
- This is a meaningful timestamp-integrity correction, not a prediction-performance improvement. The revised window still needs to produce forward samples.
- PR #55 says recurring capture is not enabled: workflow is manually dispatchable and reacts to research branch changes, but no recurring schedule is active.

## 7. PR #44 and Actions
- PR #44 remains Open / Draft / unmerged according to fresh GitHub PR search.
- Fresh compare `main...research/multi-team-pilot`: diverged, research ahead 2,012 / behind 4,735; 300 changed files; merge base `5a4e62641046a0430738b78db16a66baba15a91a`.
- The PR description still claims four specialist analyses. Keep the PR unmerged; its divergence and scope/validation questions remain unresolved.
- Push-trigger lookup for this run's statistics-sync commit `9dc06951e00d072480673b1d80fe7ec7bba3d93f`: no runs returned. Schedule-trigger lookup: no runs returned.
- This does not establish the current PR HEAD's Actions status. No latest-head SHA was available from the connected PR search result in this run.
- PR #55's body reports its paired-capture workflow completed successfully, but added zero paired rows. PR #54 separately addresses preserving capture outputs during rebase; it remains Draft/unmerged.

## 8. Missing morning evidence / limitations
- The expected file `MORNING_DATA_INTEGRITY_AUDIT_20270102.md` was not found at that path (404). No substitute morning findings are invented.
- Non-lane-1 paired six-ticket outputs remain absent according to the afternoon audit.
- Chronological term-ability holdout after 2026-12-14 remains absent; no new holdout score.
- No fresh maximum drawdown or venue/date stability was computed for the overall 6,366-race aggregate.
- No video was viewed.

## 9. Next tasks
1. Resolve research statistics sync recurrence: verify the next collector run commits result CSV and statistics CSV together; the current manual sync is verified but the automation is not.
2. Keep fixed-axis candidate frozen until both 300 races and 15 dates are satisfied; then add max DD, payout concentration, and date/venue stability before any decision.
3. Extend course-ST single-model shadow with chronological max DD, losing streak, cap/trim sensitivity, and date/venue breakdown.
4. Continue the revised 1–13 minute as-of paired capture until it yields real eligible pairs; retain missing/future-snapshot exclusions.
5. Enable no schedule or alter production behavior without explicit authorization; any recurring capture design remains research-only.
6. Locate the actual morning audit filename and obtain the missing morning integrity findings.
7. Generate non-lane-1 paired portfolio and post-2026-12-14 term-ability holdout outputs with point-in-time provenance.
8. Keep PR #44 Draft/unmerged; resolve divergence and scope before any merge consideration.

## Final decision
- No production adoption.
- Fixed-axis: HOLD (381 races / 14 dates; ROI 104.42% raw, but 86.75% under ¥10,000 cap; lock incomplete; fewer hits than baseline).
- Course-ST single: HOLD (1,517 races, ROI 71.18%, still loss-making).
- Recent-form combination: REJECT for promotion (64.63% ROI vs 71.18% course-ST alone).
- Backup current selection: SHADOW ONLY (more hits, lower gross ROI and worse max DD than baseline; tail sensitivity reverses policy ordering).
- Paired-capture timing correction: technically validated 9/9 regression tests, but zero new eligible paired rows; no predictive lift claimed.
- Non-lane-1 axis swap and term-ability holdout: no new score; required artifacts absent.
- PR #44: do not merge.
