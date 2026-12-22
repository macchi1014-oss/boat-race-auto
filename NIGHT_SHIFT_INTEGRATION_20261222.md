# Night Shift Integration — 2026-12-22

## Scope and safety
- Research branch: `research/multi-team-pilot`
- PR: #44, base `main`, head at integration review: `cf7fd9fd3afa853d0b0a3ba318b6a16d1360a70f`
- PR remains open, draft, unmerged.
- No changes made to `main`, production prediction code, live stakes, or live ticket generation by this integration note.
- No PR merge or production promotion.

## Morning/afternoon evidence consolidated
The branch's specialist-team pilot design registers four deterministic Python analyses (racer/form, race-flow, first-axis reliability, risk/robustness). The documented earlier pilot (Actions run 50912180388; revision e2f24d5) completed four isolated jobs plus summary. This is a parallel execution success, not independent agreement on one hypothesis: teams answered different questions. The new `.github/workflows/research-team-parallel-pilot.yml` is configured for 05:15 JST daily and manual dispatch, but no run of this new workflow was found in the Actions run listing inspected in this shift. Do not claim the new scheduled pilot has executed.

## Integrated decisions

### HOLD / reject for production
1. **Second-generation replacement:** On the paired 2,071-race sample, baseline was 18.83% hit rate, ¥1,242,600 stake, ¥929,770 return, 74.82% ROI, -¥312,830 net, ¥412,690 max drawdown, 32 consecutive misses. Second generation was 19.56% hit rate, same stake, ¥826,580 return and 66.52% ROI, -¥416,020 net, ¥421,320 max drawdown, 32 consecutive misses. The small hit-rate gain does not compensate for lower ROI and larger loss/drawdown. Keep baseline live.
2. **Non-lane-1 runner-up axis swap:** 2,770 paired races; saved tickets 15.23% hit, ¥1,662,000 stake, ¥1,115,560 return, 67.12% ROI, -¥546,440 net, ¥557,180 max drawdown, 37 max losing streak. Swap 14.19% hit, same stake, ¥1,155,680 return, 69.54% ROI, -¥506,320 net, ¥512,120 max drawdown, 65 max losing streak. Slight ROI/drawdown improvement is offset by 29 fewer hits and a much longer losing streak; both lose heavily. Do not adopt.
3. **Gap >=10 abstention subset:** 299/2,770 races; 19.06% vs 15.72% hit and 109.28% vs 83.85% ROI, but the threshold was retrospective and selected on the same data. Reject as evidence; freeze a new threshold only before a future holdout.
4. **Recent saved-prediction vs saved-baseline paired audit:** 554 races over only four dates. Current: 28.34% hit, ¥332,400 stake, ¥204,710 return, 61.59% ROI, -¥127,690. Baseline: 15.52%, same stake, ¥244,470 return, 73.55% ROI, -¥87,930. Current boosts hits but lowers returns; current backup underperforms baseline backup. No replacement.
5. **Deduplicated / fixed-six hybrid:** deduplicated hybrid 25.99% hit, ¥314,500 stake, ¥275,520 return, 87.61% ROI, -¥38,980. Fixed-six hybrid 26.90%, ¥332,400 stake, ¥286,130 return, 86.08% ROI, -¥46,270. Both negative. Hold only as shadow candidates.
6. **Fixed-axis pair forward lock:** 62 races / 2 dates of 300-race / 15-date target. Candidate 17.74% hit, ¥37,200 stake, ¥49,990 return, 134.38% ROI, +¥12,790 versus baseline 20.97%, same stake, ¥25,280 return, 67.96% ROI, -¥11,920. One ¥38,700 candidate-only payout drives the apparent edge; capping per-race return at ¥10,000 gives candidate ¥21,290 vs baseline ¥25,280. Lock incomplete; continue unchanged, no tuning.
7. **Official exhibition/course ablation:** research note recomputed 343 settled races: baseline 17.20% hit, ¥205,800 stake, ¥88,710 return, 43.10% ROI, -¥117,090; exhibition-only 15.74%, same stake, ¥153,730 return, 74.70% ROI, -¥52,070; course-only 14.87%, ¥86,600 return, 42.08% ROI; both identical to exhibition-only. Exhibition-only's top one payout is 25.2% and top three 49.8% of its return; 7 of 15 dates beat baseline. Not stable and remains loss-making. Do not adopt.
8. **High-payout feature ranking:** train-selected signal did not transfer (test lift 0.958); exploratory feature scans are multiple-comparison diagnostics. Temporal multivariate top-quartile lift was 1.199 pooled but decayed from 1.421 on Dec 16–17 to 1.032 on Dec 18–21; not a stable ticket-value or ROI signal. Do not use for picks or stake sizing.
9. **Course feature ablation integrity:** current scoring path does not use official course_number directly; identical `both` and `exhibition_only` tickets are expected under that code path. Do not interpret this as proof course has no predictive value.

## Reproducibility / data discrepancies
- PR #44 has 80 commits and 40 changed files; the changed-file list is research notes, research scripts/data, tests, and research workflows. No production `main.py` change appears in the PR file list. One existing workflow (`near-deadline-snapshot.yml`) is modified and must be reviewed separately for operational effects before any merge.
- Snapshot-storage migration checks passed in the inspected PR run. Entry-lane shadow test was still in progress in the latest run list at first inspection; a later jobs lookup showed a completed successful test job for the relevant run. Recheck the latest head SHA's final checks before treating CI as green.
- A correction note says official ablation CSV/JSON reconcile at 344 unique / 343 settled on `main`; however the research-branch `data/official_beforeinfo_ablation.json` fetched at this head still reports 315 unique / 314 settled. This is a branch artifact freshness mismatch. Regenerate branch JSON from the exact CSV snapshot, record its SHA, and compare all per-variant counts, stake, returns, ROI before citing the correction as applied to the branch.
- The branch has a frozen high-payout model artifact and scored CSV. These must remain research-only; no confidence or staking changes.

## Adopt / hold / reject
- **Adopt into research process only:** frozen paired evaluation, exact timestamp eligibility, same-race/same-budget comparisons, separate team artifacts, explicit payout concentration and drawdown checks, and independent audit.
- **Hold for prospective shadow:** fixed-axis pair policy until 300 eligible races across 15 dates; current-main + baseline-backup hybrid; pre-registered entry-lane model capture.
- **Reject for production now:** second-generation replacement, axis swap, retrospective gap threshold, backup portfolio replacement/mix, exhibition-only ablation, high-payout ranking filter.
- **Production decision:** no candidate qualifies. Keep `main` and live prediction logic unchanged.

## Next concrete tasks
1. Reconcile official ablation CSV/JSON on the research branch from one frozen CSV; assert race keys, settled counts, hit counts, stake, return, ROI all match.
2. Re-run the specialist-team pilot on the current head and preserve four separate artifacts plus summary. Record incomplete jobs as incomplete, not negative results.
3. Continue the fixed-axis pair forward lock without tuning until at least 300 settled eligible races and 15 dates; report hit rate, ROI, net, max drawdown, longest losing streak, largest/top-3 payout shares, daily and venue stability, plus capped-return sensitivity.
4. Extend current-vs-baseline paired comparison beyond four dates; stratify the 501 pairwise and 53 partial-course rows and test a frozen current-main + baseline-backup hybrid on a later untouched period.
5. Run venue/date-cluster uncertainty and leave-one-date / leave-one-venue sensitivity for any candidate that approaches baseline; never use post-hoc venue exclusions as a selection rule.
6. Keep entry-lane shadow capture research-only. Verify the latest head's workflow and actual capture artifact before claiming prospective data exists.
7. Keep public-video review limited to pages legally viewable without login/application/permission. No new footage was observed during this integration pass.

## Limitations of this shift
- The new daily parallel-team workflow was inspected but no completed run for that workflow was found in the available run list.
- No new video was viewed.
- All ROI figures are hypothetical fixed-¥100-per-ticket backtests, not actual betting outcomes.
