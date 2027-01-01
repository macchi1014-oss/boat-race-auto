# Afternoon Independent Opposition Audit — 2027-01-01

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref: `research/multi-team-pilot`
- PR #44: Open, Draft, unmerged; head SHA `b73c575f9c9deb93032b758723bc0ace62744f97`.
- No workflow dispatch, PR mutation, merge, main write, deployment, or production-logic change was performed.

## 1. Fresh paired backup evaluation
Source file: `data/backup_blend_live_shadow_evaluation.csv` at `research/multi-team-pilot`.
Source blob SHA: `7bc771116433b22ea5193c907eb874ce05a06612`.
Cross-check summary: `data/backup_blend_live_shadow_evaluation.json`, blob SHA `dd06dffc115448953396da504042a0797f9cfe0e`.

Reproducible method:
1. Parse the CSV; remove UTF-8 BOM.
2. Verify uniqueness of (date, stadium_number, race_number).
3. For each policy, count the policy hit flag; return payout_yen only when that policy's hit flag is 1, otherwise zero.
4. Stake is ¥600 per race (six tickets × ¥100).
5. Sort by closed_at, then date, stadium_number, race_number for deterministic ties. Compute cumulative net = returned payout - ¥600 per race; peak starts at zero; max drawdown is max(peak - cumulative net).
6. Refunds are not represented in this file; ROI is gross shadow ROI.

- Rows: 1,010; unique race keys: 1,010; duplicates: 0.
- Coverage: 2026-12-24 through 2026-12-31 (8 dates), 24 venues.
- Current selected: 312/1,010 hits (30.89%); stake ¥606,000; return ¥434,450; gross ROI 71.69%; net -¥171,550; chronological max DD ¥183,100.
- Baseline backup slot 1: 297/1,010 hits (29.41%); stake ¥606,000; return ¥442,620; gross ROI 73.04%; net -¥163,380; chronological max DD ¥170,200.

Current selection gains 15 hits (+1.49 percentage points), but returns ¥8,170 less and has ¥12,900 worse chronological max DD. Both remain materially unprofitable before refund adjustment. The earlier 857-row cohort is superseded by this 1,010-row file; do not mix their denominators.

### Date / venue stability
- Daily gross-return winner counts: current 4 dates, baseline 3 dates, tie 1 date.
- Venue gross-return winner counts: current 17, baseline 3, tie 4.
- Venue counts are small/unequal; descriptive subgroup results are not sufficient to create venue-specific weights.
- Current policy was still negative in aggregate. Day/venue subgroup differences do not establish a robust policy advantage.

### High-payout sensitivity
- ¥10,000 per-race payout cap: current return ¥433,450 / 71.53% ROI; baseline ¥421,330 / 69.53% ROI.
- Remove each policy's own single largest payout: current ¥422,450 / 69.88% ROI; baseline ¥411,750 / 67.95% ROI.
- Largest payout: current ¥11,000; baseline ¥30,870.
The sensitivity favors current after capping/trimming, but both policies remain unprofitable and the conclusion is sensitive to payout treatment. Keep shadow-only; require longer pre-registered forward evaluation and refund-adjusted settlement.

## 2. Non-lane-1 axis current vs runner-up
The expected paired outputs `data/first_axis_swap_portfolio.json` and `data/first_axis_swap_portfolio_daily.csv` are still absent (404) at the inspected research ref. No new six-ticket hit-rate, payout, ROI, max-DD, date, or venue comparison was computed. Prior rejection remains provisional; do not claim a fresh result.

## 3. term_ability_change
The expected chronological outputs `data/racer_term_multivariate_shadow.json` and `data/racer_term_multivariate_shadow_holdout.csv` remain absent (404). No new holdout score was established. Prior retrospective association is not holdout evidence. Historical publication-time provenance remains necessary to rule out leakage.

## 4. PR and workflow audit
- PR #44 remains Open / Draft / unmerged; GitHub reports mergeable=false.
- PR body says four specialist analyses; current workflow matrix defines five teams with `max-parallel: 4`. Five teams are queued with at most four concurrent, not four total teams.
- PR metadata reports 662 changed files and 1,645 commits.
- Fresh compare `main...research/multi-team-pilot`: diverged, ahead 1,645 / behind 4,393; merge base `5a4e62641046a0430738b78db16a66baba15a91a`.
- No pull_request or push workflow run was returned for the current PR head SHA. Do not infer a successful validation run from a run on another SHA.

## 5. Official race-day boundary
Official BOAT RACE pages were checked on 2027-01-01. The official race list shows the day's venue schedule/status; the official payout page is the source of settlement results. The inspected research evaluation file ends on 2026-12-31 and contains no 2027-01-01 cohort, so no Jan 1 results were added to the paired evaluation.

## Final decision
- Backup current selection: retain in shadow. Hit rate is higher, but aggregate gross ROI and max DD are worse than baseline; cap/trim sensitivity reverses the small return difference but does not make either policy profitable.
- Non-lane-1 axis swap: not re-evaluated because paired output files are absent.
- term_ability_change: no holdout output; no promotion.
- PR #44: keep Draft / unmerged; reconcile four-vs-five team description, 662-file scope, branch divergence, and exact-head workflow evidence.
- No main or production logic changed.
