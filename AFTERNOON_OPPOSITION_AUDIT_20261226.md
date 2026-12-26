# Afternoon independent opposition audit — 2026-12-26

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref read: `research/multi-team-pilot`
- No production branch or live prediction code was edited in this run.
- PR #44 remains open, draft, and unmerged. Do not merge as part of this research.
- Official BOAT RACE public page checked on 2026-12-26: https://www.boatrace.jp/owsp/sp/race/index?hd=20261226 . It listed 13 active venues and 三国 as 中止順延 at the time of lookup. This public lookup was not used as an outcome source for the paired shadow calculations.

## New paired backup-blend shadow audit
Source files:
- `data/backup_blend_live_shadow_evaluation.json`
- `data/backup_blend_live_shadow_evaluation.csv`
- `data/second_third_ordering_provenance_audit.json`

The JSON summary reports 351 captured shadow rows, 111 newly added, and 231 settled/evaluated paired races across 2026-12-24 and 2026-12-25. Six tickets per race, gross stake ¥138,600 per policy. Refunds are explicitly not accounted for; therefore these are gross shadow returns, not net-of-refund settlement results.

| Policy | Hits | Hit rate | Gross return | Gross ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Current selected backup | 77 | 33.33% | ¥101,550 | 73.27% | -¥37,050 |
| Baseline backup slot 1 | 74 | 32.03% | ¥120,750 | 87.12% | -¥17,850 |
| Baseline backup slot 2 | 70 | 30.30% | ¥112,360 | 81.07% | -¥26,240 |
| Baseline backup slot 3 | 58 | 25.11% | ¥93,980 | 67.81% | -¥44,620 |

Independent row-level recomputation from the 231-row evaluation CSV:
- Current selected backup max payout among hits: ¥5,820; return after per-hit ¥10,000 cap remains ¥101,550.
- Baseline slot 1 max payout: ¥30,870; return after per-hit ¥10,000 cap falls to ¥99,880.
- On that single cap sensitivity, current selected is ¥1,670 ahead of baseline slot 1, but both remain deeply below the ¥138,600 gross stake.
- Chronological cumulative net (gross return minus ¥600/race) maximum peak-to-trough drawdown: current selected ¥37,140; baseline slot 1 ¥42,760; slot 2 ¥49,670; slot 3 ¥68,050. These are computed on the 231-row evaluation subset only, beginning at zero, and exclude refunds.
- Daily split: 2026-12-24 current selected ROI 71.18% vs slot 1 66.39%; 2026-12-25 current selected 75.27% vs slot 1 106.98%. The direction reverses by day, so two dates are not enough to claim stability.
- The candidate's modest hit-rate lead (+3 hits, +1.30 percentage points) does not translate to higher uncapped gross return; baseline slot 1 returns ¥19,200 more.

Decision: no adoption. Preserve current selection as shadow only. Require more prospective dates, venue-stratified paired uncertainty, official refund reconciliation, and a frozen input-parity gate before interpreting small deltas as a model improvement.

## Provenance / selection-bias update
The current provenance audit reports 3,456 source probability rows, 307 exact-input replay rows, 0 parity failures, and 134 fallback/other rows; 3,015 rows lack exact input snapshots. This is a newer, more complete replay than the earlier 180-row checkpoint, but only 307/3,456 (8.88%) have exact replay parity. The 231 settled six-ticket evaluation rows are a still narrower subset. This is a major representativeness limitation: do not extrapolate the paired result to the full live population without a missingness/selection audit. The previous 180-row count is superseded by this newer artifact; it should not be repeated as the current exact-parity count.

## Fixed-axis prospective lock
The frozen fixed-axis pair experiment remains at 62 settled races across two dates (2026-12-20 and 2026-12-21), versus a target of 300 races / 15 dates. Candidate: 11/62 hits (17.74%), ¥49,990 gross return, 134.38% gross ROI; contemporaneous baseline: 13/62 hits (20.97%), ¥25,280, 67.96% ROI. Candidate-only largest payout is ¥38,700; with each per-race return capped at ¥10,000, candidate return is ¥21,290 versus baseline ¥25,280. Lock incomplete; no tuning and no adoption.

## Term ability change
Reviewed `racer_term_multivariate_shadow.py`. It uses date-effective term data, strictly chronological train/validation/holdout date partitions, and fits feature medians/scaling and weights on training dates only; regularization is selected on validation dates. Its stated target is pairwise finish-order ranking, not exact trifecta or ROI. This is structurally leakage-aware, but this run did not execute the model because its input data files and generated holdout JSON were not fetched/verified in this audit. No new term-feature performance claim is made.

## Repository / PR safety warning
PR #44 is open, draft, unmerged, and currently reported unmergeable. The PR diff includes modifications to `main.py` (+72/-27) and `trifecta_live_model.py` (+48/-8), despite the PR description saying production prediction code is unchanged. The compare endpoint also reports the research ref as diverged from main (462 commits ahead, 2,128 behind; 151 changed files). This makes PR #44 unsafe to merge as-is. This audit did not alter PR state, merge, or change main. Before any future review, inspect the exact PR head, isolate research-only commits, and prove the live-code files are unchanged relative to the intended production base.

## Current decision
- Non-lane-1 runner-up axis switch: continue rejected based on prior paired forward evidence; no new same-race dataset was recalculated in this run.
- Backup blend: shadow-only; small hit-rate improvement, lower gross return, two-day instability, severe overall negative ROI, and incomplete input provenance.
- Fixed-axis conditional pair: continue frozen prospective lock; no adoption.
- Term ability change: no new performance claim; methodology appears chronologically constrained but not independently rerun here.
- Production/main: unchanged by this run.
