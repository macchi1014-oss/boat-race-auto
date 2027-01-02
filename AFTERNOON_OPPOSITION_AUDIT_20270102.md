# Afternoon Independent Opposition Audit — 2027-01-02

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref: `research/multi-team-pilot`
- PR #44: Open / Draft / unmerged at lookup; no merge, PR mutation, workflow dispatch, main write, or production deployment performed.
- This run only added an audit script and report to the research branch. No prediction logic or production code was changed.

## 1. Fresh paired backup evaluation
Source: `data/backup_blend_live_shadow_evaluation.csv`
Source blob SHA: `c7121d4b386e4da3944b6ddfd5715396d3efa171`
Reproduction script: `research/afternoon_audit_20270102.py`

Method:
1. Parse the CSV as UTF-8 with BOM handling.
2. Assert uniqueness of (date, stadium_number, race_number).
3. For each policy, count its hit flag; count payout only on that policy's hit.
4. Use six ¥100 tickets = ¥600 stake per race.
5. Sort by closed_at, date, venue; calculate chronological cumulative net and peak-to-trough max drawdown from an initial peak of zero.
6. Separately cap each winning race's payout at ¥10,000 and remove each policy's own single largest winning payout.
7. Refunds are not represented in the source file; ROI is gross shadow ROI.

- Rows / unique races: 1,116 / 1,116; duplicates: 0.
- Coverage: 2026-12-24 through 2027-01-01 (9 dates), 24 venues.
- Current selection: 343/1,116 hits (30.735%); stake ¥669,600; return ¥484,790; gross ROI 72.400%; net -¥184,810; chronological max DD ¥188,080.
- Baseline backup slot 1: 324/1,116 hits (29.032%); stake ¥669,600; return ¥513,840; gross ROI 76.738%; net -¥155,760; chronological max DD ¥182,150.

Current selection has 19 more hits (+1.703 percentage points) but returns ¥29,050 less and has ¥5,930 worse max drawdown. Both are materially below break-even before refund adjustment. Compared with the prior 1,010-row report, the file now adds 106 Jan 1 races; do not combine the old and new denominators.

### Sensitivity and instability
- ¥10,000 per-race cap: current ¥483,790 / 72.251%; baseline ¥468,800 / 70.012%.
- Remove each policy's own largest winning payout: current ¥473,790 / 70.757%; baseline ¥480,090 / 71.698%.
- Largest payout: current ¥11,000; baseline ¥33,750.
- Daily gross-return wins across 9 dates: current 4, baseline 4, tie 1.
- Venue gross-return wins across 24 venues: current 14, baseline 6, tie 4. Venue counts range 13–65, so these are descriptive only and do not justify venue-specific weights.
- The cap reverses the raw ROI comparison, while largest-winner removal reverses it back. Policy ordering is sensitive to tail treatment; no stable profitability advantage is established.

### Timestamp integrity
- All 1,116 rows have captured_at before closed_at; zero negative time-order violations.
- Minimum capture lead is 3.82 minutes.
- This only checks the two timestamps present in the CSV. It does not prove every feature was available as-of capture; official source snapshot hashes and per-feature provenance are still needed.

## 2. Non-lane-1 axis current vs runner-up
The paired outputs `data/first_axis_swap_portfolio.json` and `data/first_axis_swap_portfolio_daily.csv` remain absent (404). No new six-ticket comparison or metrics were computed. Prior rejection remains provisional, not freshly reconfirmed.

## 3. term_ability_change
The expected chronological holdout file `data/racer_term_multivariate_shadow_holdout.csv` remains absent (404). No new holdout score was computed. Historical association is not evidence of forward predictive lift; publication-time provenance is still required to exclude leakage.

## 4. PR #44 / branch audit
- PR #44 is still Open / Draft according to the latest PR search; description still claims four specialist analyses.
- Current compare `main...research/multi-team-pilot`: diverged, ahead 1,899 / behind 4,651; 300 changed files; merge base `5a4e62641046a0430738b78db16a66baba15a91a`.
- No pull_request or push workflow run was returned for the PR #44 head SHA recorded in the Jan 1 audit (`b73c575f9c9deb93032b758723bc0ace62744f97`). This is not evidence of a current successful validation.
- Newer research PR #55 (Open / Draft) describes a material data-capture correction: select the latest official beforeinfo snapshot at or before paired prediction time; hold missing/future-dated snapshots; use a 1–13 minute deadline window. Its description says the Jan 2 capture attempt produced 0 new paired rows (193 outside the window, 9 already captured, 2 without valid as-of snapshot), despite 9/9 regression tests. This is data-pipeline validation, not predictive improvement, and no new Jan 2 paired sample was added to the evaluated CSV.
- Keep PR #44 unmerged; its large divergence and unresolved scope/validation questions remain.

## 5. Official race-day boundary
On 2027-01-02 the official site listed 17 venues, with some events cancelled or delayed. The official payout page had partial Jan 2 settlements at lookup time; the paired evaluation CSV ends Jan 1, so no Jan 2 results were inserted into the backtest.

## Final decision
- Backup current selection: keep shadow-only. Hit rate is higher, but raw ROI and max DD are worse; cap and tail-trim sensitivities disagree, so there is no robust policy winner.
- Non-lane-1 axis swap: not re-evaluated; paired artifacts absent.
- term_ability_change: no holdout result; no promotion.
- PR #44: keep Draft / unmerged.
- Main and production prediction logic unchanged.
