# Afternoon Independent Opposition Audit — 2026-12-24

Research-only. No production prediction logic, stakes, or main-branch files were changed.

## 1. Non-lane-1 current axis vs runner-up axis: independent paired re-aggregation

Source: `data/first_axis_switch_forward_audit.csv`; policy frozen as `non_lane1_gap_1_exact_runner_up_v2_frozen_20261208`. I independently re-parsed the committed CSV and re-aggregated the complete cohort from 2026-12-08 through 2026-12-17, excluding partial later dates.

- Complete paired races: 1,572.
- Current: 262/1,572 hits (16.67%), return ¥596,770, ROI 63.27%.
- Runner-up-axis policy: 259/1,572 (16.48%), return ¥593,050, ROI 62.88%.
- Difference: -3 hits, -¥3,720, -0.39 percentage points ROI.
- Triggered subset: 159 races; current 32 hits / ¥93,100 / 97.59% ROI; policy 29 hits / ¥89,380 / 93.69% ROI.

### Stability opposition checks

The policy does not show broad date/venue stability. By date it improves only on 2026-12-12 (+2 hits and +¥2,750) and 2026-12-14 (+1 hit and +¥780); it is unchanged on four dates and worse on four dates. By venue it improves at venues 6 (+1 hit, +¥1,770) and 11 (+2 hits, +¥1,760), is unchanged at 11 venues, and is worse at 8 venues. Venue sample sizes range from 36 to 96 races, so venue-level differences are descriptive and underpowered.

**Decision: reject this frozen axis-switch policy for adoption.** The aggregate paired comparison is negative and the apparent local gains are not stable enough to justify venue-specific exceptions.

## 2. Fixed-axis conditional pair forward lock

The committed lock remains 62 settled paired races across 2 dates (2026-12-20 and 2026-12-21), against its predeclared target of 300 races / 15 dates. Candidate: 11 hits, ¥49,990 return on ¥37,200 stake, 134.38% ROI. Baseline: 13 hits, ¥25,280 return, 67.96% ROI. Candidate advantage is dominated by a ¥38,700 candidate-only payout; with a ¥10,000 per-race return cap, candidate return falls to ¥21,290, below baseline ¥25,280.

**Decision: keep the lock frozen; no adoption and no mid-lock tuning.** Sample is far below target and the raw ROI advantage fails the payout-concentration sensitivity check.

## 3. Term ability / course development: code-level leakage audit

Reviewed `racer_term_multivariate_shadow.py` and `racer_term_features.py`.

Positive safeguards verified in source:
- term records are filtered by official half-term effective date (Jan 1 / Jul 1) and race date;
- only rows with sufficient samples are eligible;
- reliability shrinkage is based on the smaller from/to start count;
- scaler medians, means, and standard deviations are fitted on training dates only;
- regularization is selected on validation dates, then the later holdout is scored without tuning;
- output explicitly targets finish-order ranking, not trifecta ROI.

Important limitation: the current script's generated JSON/CSV outputs are not committed in the branch, so the latest term model's raw holdout predictions and per-race audit trail cannot be independently reproduced from the checked-in artifacts in this run. The prior dated audit reports 1,714 eligible races (872 train / 842 later-date test) and no reliable top-1/top-3 lift from adding course-growth features; reported bootstrap intervals cross zero. That is not sufficient to promote the feature.

**Decision: retain as research diagnostic only.** Commit immutable per-race holdout scores and model metadata before further claims about incremental lift. Do not connect it to live tickets yet.

## 4. Today's public results and data boundary

The official BOAT RACE site published the 2026-12-24 race schedule/results. Examples include 三国 7R (5-3-1, ¥2,810) and 三国 8R (4-1-5, ¥1,320). These public outcomes were not mixed into the locked historical model evaluations: the research branch's pre-race prediction ledger for 2026-12-24 was not available for a valid paired comparison in this audit.

Official source: https://www.boatrace.jp/owpc/pc/race/index?hd=20261224&jcd=24

## 5. Repository and PR safety

- PR #44 is still open, draft, and unmerged.
- No main or production prediction logic was changed.
- Research outputs remain research-only.

## Final disposition

No candidate clears the evidence bar for production adoption. Highest-value next steps:
1. Preserve and audit per-race term-model holdout predictions, including missingness and venue/date slices.
2. Continue the fixed-axis prospective lock unchanged to 300 settled races / 15 dates.
3. Keep the non-lane-1 runner-up swap as a negative control; do not add venue-specific rescue rules from these small slices.
