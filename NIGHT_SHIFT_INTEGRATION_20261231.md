# Night Shift Integration — 2026-12-31

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research branch: `research/multi-team-pilot`; Draft PR #44.
- No changes to `main`, no production logic change, no PR merge, no workflow dispatch, no video viewing.
- Results below are hypothetical/simulated portfolio accounting, not actual wagers.

## Fresh official-source check
- Official BOAT RACE payout page for 2026-12-31 is populated and currently lists results across 12 venues: https://www.boatrace.jp/owsp/sp/race/pay?hd=20261231
- The official race index shows the 2026-12-31 schedule and status: https://www.boatrace.jp/owpc/pc/race/index?hd=20261231
- Repository results were not individually re-matched against all 215 rows for 2026-12-31 during this integration. Official page availability is not treated as proof of complete row-level ingestion.
- No replay video was opened.

## 1. Race-results and statistics reconciliation
Fetched `data/race_results.csv` from both `main` and `research/multi-team-pilot`.
- Both files have the same blob SHA: `2e3e2bb98eb9e3fe07e7305bdeddb6c0fb20db47`.
- 6,041 data rows; 6,041 unique `(date, stadium_number, race_number)` keys; zero duplicate keys; zero invalid numeric rows in the fields used for the summary.
- Coverage: 2026-11-24 through 2026-12-31; 38 dates; 24 venues.
- 2026-12-31 contributes 215 rows. This is a repository count, not an independently completed official reconciliation.
- Important interpretation: the result CSV is currently byte-identical on main and research. It is a synchronized common outcome/selection-history file, not an independent research replay dataset.

Before repair, research `data/statistics.csv` was stale at 5,826 races. The main statistics file already matched all 6,041 result rows. Independently recomputed research statistics from the shared result CSV and updated ONLY the research branch statistics file.
- Update commit: `4a78933342c0b311efe6aab94ded7d32e18e764c`.
- Re-fetched the research statistics file; it now matches the recomputation and main statistics blob SHA `d1f19c3a56523df7dd6a48ccabb156efcb90907d`.
- No result rows, prediction logic, main-branch files, or PR merge state were changed by this repair.

### Reconciled aggregate (same result file on both branches)
| Metric | Main | Backup | Total |
|---|---:|---:|---:|
| Races | 6,041 | 6,041 | 6,041 |
| Hits | 893 | 458 | 1,351 OR-hit |
| Hit rate | 14.78% | 7.58% | 22.36% |
| Stake | ¥1,812,300 | ¥1,812,300 | ¥3,624,600 |
| Return | ¥1,310,740 | ¥1,315,550 | ¥2,626,290 |
| Net | -¥501,560 | -¥496,750 | -¥998,310 |
| ROI | 72.32% | 72.59% | 72.46% |

Risk and stability, combined portfolio:
- Chronological maximum drawdown: ¥1,121,310 (settled_at order; date/stadium/race deterministic tie-break).
- Longest losing streak: 34 races.
- Largest single-race return: ¥91,110.
- Top 3 returns: ¥146,020, 5.56% of total return.
- Positive net dates: 5/38; positive net venues: 3/24.
- 2026-12-31 alone: 215 races, stake ¥129,000, return ¥104,720, 76 OR-hit, daily ROI 81.18%.
- The total portfolio remains materially loss-making; the positive days/venues are too few to support adoption.

## 2. main.py implementation check
Fetched `main.py` from main and research.
- The `create_statistics(results)` function is text-identical in both versions.
- It counts one ¥300 stake per race for main and backup, ¥600 total; total hits are main-hit OR backup-hit; returns are summed from `main_return_yen`, `backup_return_yen`, and `total_return_yen`.
- Both versions call `create_statistics(results)` after writing the settled result file.
- The research and main `main.py` files themselves have different blob SHAs, and PR #44 changes `main.py`. This does not mean main was changed; it means the PR would introduce production-entry code changes if merged.

## 3. Latest fixed-axis forward evaluation (main-side file; not copied into research)
Source: `data/fixed_axis_pair_forward_evaluation.json` on main.
- 336 paired settled races across 12 dates; target is 300 races AND 15 dates; `lock_complete=false`.
- Candidate: 79 hits / 23.512%; stake ¥201,600; return ¥210,260; net +¥8,660; ROI 104.296%.
- Contemporaneous baseline: 77 hits / 22.917%; same stake; return ¥131,030; net -¥70,570; ROI 64.995%.
- Paired delta: +0.595 percentage points hit rate; +39.301 ROI points; +¥79,230.
- Largest candidate-only payout: ¥38,700.
- Candidate return capped at ¥10,000 per race: ¥170,540; capped ROI 84.59%; capped net -¥31,060. Baseline capped return ¥131,030 (64.995%).
- The apparent uncapped positive candidate result becomes negative under the ¥10,000 cap. Top-3 payout concentration and chronological max DD are not present in this JSON and remain unverified.
- Research branch copy is stale: 62 paired races / 2 dates. Do not use it as if it represented the 336-race main-side cohort.
- Decision: HOLD. The date lock is incomplete and capped sensitivity is negative; no promotion.

## 4. Latest course-ST forward evaluation (main-side file; not copied into research)
Source: `data/course_st_trend_combo_forward_v2.json` on main; last_run_at 2026-12-31 23:27:36.
- 1,442 paired settled races; six tickets x ¥100.
- Baseline: 243 hits / 16.85%; stake ¥865,200; return ¥559,570; net -¥305,630; ROI 64.68%.
- Shrunk course-ST: 257 hits / 17.82%; same stake; return ¥606,150; net -¥259,050; ROI 70.06%.
- Recent form: 242 hits / 16.78%; return ¥528,650; net -¥336,550; ROI 61.10%.
- Combined: 250 hits / 17.34%; return ¥549,050; net -¥316,150; ROI 63.46%.
- Course-ST improves baseline by 5.38 ROI points and 14 hits, but remains ¥259,050 loss-making. Combined remains worse than course-ST alone.
- Research branch copy is stale: 574 paired races; last_run_at 2026-12-22 07:02:58. Its numbers are not interchangeable with the 1,442-race main-side cohort.
- Date/venue breakdown, max DD, losing streak, and payout concentration are absent from this JSON. Decision: HOLD course-ST alone; reject the current recent-form combination for promotion.

## 5. Afternoon independent opposition audit (2026-12-31)
Source: `AFTERNOON_OPPOSITION_AUDIT_20261231.md`, 857 unique races, 7 dates, 24 venues; gross shadow returns, refunds not accounted for.
| Metric | Current selection | Baseline slot 1 |
|---|---:|---:|
| Hits | 252 | 243 |
| Hit rate | 29.40% | 28.35% |
| Stake | ¥514,200 | ¥514,200 |
| Return | ¥348,160 | ¥366,810 |
| Net | -¥166,040 | -¥147,390 |
| ROI | 67.71% | 71.34% |
| Chronological max DD | ¥166,130 | ¥147,480 |

Current selection adds 9 hits but returns ¥18,650 less and has ¥18,650 worse max DD. Current is negative on all 7 dates. At ¥10,000 payout cap, ROIs are 67.51% vs 67.20%; removing each policy's largest payout gives 65.57% vs 65.33%. Tiny sensitivity differences do not overcome deep losses.
Decision: keep current and baseline in shadow; do not promote.

## 6. Morning readiness audit and workflow findings
Source: `MORNING_DATA_EXPERIMENT_READINESS_AUDIT_20261231.md`.
- Preserve prior term-ability holdout through 2026-12-14 untouched; new post-2026-12-14 cohort must be frozen separately and include point-in-time public-availability provenance.
- Historical preview refreshes without original capture timestamps are not valid cutoff features.
- Entrant number and actual course number must remain distinct; racer identity uses registration number.
- Refunds, voids, false starts, late starts, dead heats, cancelled/postponed races, and null payouts require explicit handling.
- Expected term multivariate holdout outputs and non-lane-1 paired portfolio outputs are absent; no new score is claimed.
- Workflow correction: collector workflow currently contains explicit stash-before-rebase handling. The 2026-12-30 report's concern that this was missing is stale.

## 7. Actions evidence
- Research Forward Data Capture run `52774138988` (head `f41f61b...`, 2026-12-30) completed successfully. All steps succeeded: snapshot import/validation, research prediction and settlement capture, full-ranking validation, commit, stash, fetch/rebase, and push. Logs show push `08eb391..baa4db4`. This confirms stash/rebase/push can complete, but the run's commit changed only one file (4 insertions/4 deletions); it does NOT prove that both results and statistics advanced together in that run.
- Latest run tied to current research HEAD `4a789333...`: Snapshot Storage Migration Checks run `52985332130`, success. Its compile, dry-run migration/readers, and storage helper test steps all passed.
- No Research Forward Data Capture run or Research Team Parallel Pilot run was found for current HEAD `4a789333...` in the commit-scoped push/schedule checks.
- Current collector workflow's explicit staging list includes `data/race_results.csv` and `data/statistics.csv`. The next successful collector run must verify both are committed together.

## 8. PR #44 safety review
- PR #44 remains Open / Draft / unmerged; GitHub reports `mergeable=false`.
- Current PR HEAD after the research-only statistics repair: `4a78933342c0b311efe6aab94ded7d32e18e764c`; base SHA `5a4e62641046a0430738b78db16a66baba15a91a`.
- Compare main...research: diverged; research ahead 1,509 / behind 4,234; merge base `5a4e626...`.
- PR reports 597 changed files, +94,241 / -7,376. File-level diff includes `main.py` (+85/-29), `trifecta_live_model.py` (+53/-8), `data/race_results.csv` (+1,786), and `data/statistics.csv` (+3/-3).
- PR description says four specialist analyses, but workflow matrix defines five teams with `max-parallel: 4`. It is deterministic Python, not autonomous LLM agents.
- Keep PR Draft and unmerged. Do not merge, rebase, reset, or force-push. A clean research-only PR should be reconstructed separately after file-level scope is agreed.

## Decisions
- Main/research results and summary: data integrity now reconciled; research statistics repaired. This is synchronization, not a separate model-performance win.
- Fixed axis: HOLD; 336 races but only 12/15 dates, and ¥10,000 payout cap makes ROI 84.59%.
- Course-ST shrink: HOLD; 1,442 races show improvement over baseline but ROI 70.06%, still deeply negative.
- Recent-form combination: reject for promotion; ROI 63.46%.
- Backup blend: HOLD in shadow; current selection inferior on return and drawdown.
- Term ability / non-lane-1 axis: no fresh holdout/paired result; no adoption.
- PR #44: keep Draft / unmerged; production-file diff and 5-vs-4 team mismatch remain unresolved.

## Next tasks
1. After the next successful collector run, verify `race_results.csv` and `statistics.csv` were both persisted at the same remote commit and re-fetch both.
2. Keep the 336-race fixed-axis cohort frozen; wait for at least 15 distinct dates, then compute chronological max DD, longest losing streak, top-1/top-3 payout concentration, cap/trim sensitivity, and date/venue stability before any decision.
3. Add per-race chronological risk outputs for the 1,442-race course-ST comparison; retain the recent-form combination as rejected unless a newly pre-registered test changes it.
4. Do not copy main-side fixed-axis/course-ST JSON into research and label it independent; instead import with source SHA/provenance or regenerate from research-owned frozen inputs.
5. Generate the missing post-2026-12-14 term-ability holdout and non-lane-1 paired portfolio outputs with exact cutoff provenance.
6. Review PR #44 file-by-file; separate production-entry/model changes and historical data diffs from research-only analysis. Correct the workflow description to five matrix entries / max four parallel jobs.
7. Confirm a current-HEAD collector run and current-HEAD parallel pilot run before claiming scheduled automation success.

No production changes, main-branch writes, PR merges, or video viewing were performed.
