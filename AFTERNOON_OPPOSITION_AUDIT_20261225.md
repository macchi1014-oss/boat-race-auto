# Afternoon independent opposition audit — 2026-12-25

Research-only. No production logic, stake settings, or main-branch files were changed. PR #44 was not merged.

## 1. Independent re-aggregation: non-lane-1 current axis vs frozen runner-up swap

Source: `data/first_axis_switch_forward_audit.csv`. Re-parsed the committed race-level CSV independently and restricted the cohort to complete dates 2026-12-08 through 2026-12-17 (partial later dates excluded). Each arm uses six tickets x ¥100 per race.

| Metric | Current | Runner-up swap |
|---|---:|---:|
| Paired races | 1,572 | 1,572 |
| Hits | 262 | 259 |
| Hit rate | 16.67% | 16.48% |
| Gross return | ¥596,770 | ¥593,050 |
| Gross ROI | 63.27% | 62.88% |
| Profit | -¥346,430 | -¥350,150 |
| Chronological max drawdown | ¥351,160 | ¥354,880 |

Max drawdown is peak-to-trough on cumulative per-race net profit in date/venue/race order, starting from zero; returned-lane refunds are not available in this source and are excluded.

The runner-up policy loses 3 hits, ¥3,720 gross return, and 0.39 ROI points; maximum drawdown is ¥3,720 worse. Date-level deltas remain mixed: the policy improves only Dec 12 and Dec 14, is flat on four dates, and loses ground on four dates. This does not support adoption or venue-specific rescue rules.

**Disposition: reject the frozen axis swap as a production candidate; retain only as a negative control.**

## 2. Independent check of the term-growth holdout

Re-read `data/racer_term_growth_forward_validation.csv`, filtered to the six untouched holdout dates 2026-12-09 through 2026-12-14 (842 rows, no duplicate race keys per the committed audit). Simple race-weighted recomputation of composite minus ability-only gives:
- Winner top-1: -1.10 pp
- Winner top-2: +1.29 pp
- Winner top-3: -0.90 pp

The morning date-cluster bootstrap is the appropriate uncertainty check: 95% intervals were [-4.19,+1.03] pp, [-1.25,+4.45] pp, and [-3.93,+2.08] pp respectively. All cross zero. The composite has no reliable overall ranking lift; do not tune weights on this holdout or promote the feature.

## 3. Newer axis-diversification evidence is not the same as runner-up swap

The daily walk-forward file covers 1,915 target races over 26 dates and reports +18 hits (+0.94 pp) and +¥37,230 gross return (+3.24 pp ROI) for the selected three-axis policy versus baseline. However:
- the policy selected three axes on all 26 dates;
- aggregate ROI is still only 70.20%, hence materially loss-making;
- the recent 464-race window remains loss-making at 65.24% ROI;
- another chronological train/test protocol selected baseline on training, not the diversified rule;
- results are sensitive to selection window and target-date protocol.

This is a separate policy from the exact non-lane-1 runner-up swap. It is a research lead for hit-rate support, not a production-ready improvement.

## 4. Backup-blend and second/third ordering red-team findings

The seven-day retrospective paired sample (1,034 races, Dec 18–24) reports:
- current: 323 hits / 31.24%, gross ROI 66.18%;
- k=1: 324 hits / 31.33%, gross ROI 69.41%;
- k=2: 310 hits / 29.98%, gross ROI 75.12%;
- k=3: 300 hits / 29.01%, gross ROI 72.82%.

All arms lose money; refunds are excluded. The paired race bootstrap intervals are very wide and include zero. k=1's ROI lead reverses when Dec 18 is removed. k=2 trades away hit rate and first-axis coverage for a high-variance payout profile. No blend is adopted.

A critical provenance gate now exists for second/third-order research. The latest audit has exact-input parity on 180 rows, but 3,015 source rows were excluded for missing exact inputs and 105 for fallback/other model. Therefore the 180-row subset is not automatically representative; no hit-rate or ROI claim should be generalized from it. The earlier legacy replay is explicitly invalid for live-model performance because it used a different scoring path. Keep the strict provenance gate.

## 5. Research capture and current-day boundary

The latest committed exact-input shadow file contains 180 rows dated 2026-12-25, but this does not establish a settled, complete same-day comparison. The backup-blend evaluator still reports 0 new rows, only 113 evaluated races from Dec 24, and `refunds_accounted=false`. The official BOAT RACE site lists the 2026-12-25 program and payout page, but this audit does not mix current-day partial results into historical paired metrics without an exact pre-race prediction and settled-result join.

Official current-day pages:
- https://boatrace.jp/owpc/pc/race/index?hd=20261225
- https://boatrace.jp/owpc/pc/race/pay?hd=20261225

## 6. Repository / PR safety warning

At this check, PR #44 is open, draft, and unmerged. The compare endpoint reports `research/multi-team-pilot` is **294 commits ahead and 1,749 commits behind main**, with 114 changed files in the PR snapshot. This is a substantial divergence, not a small clean patch. Do not merge PR #44 as-is; first rebase/reconcile in a separate reviewed process, or split the research-only additions into a narrowly scoped branch. No such reconciliation was performed here.

## Final decision

- Non-lane-1 runner-up swap: reject.
- Term-growth composite: hold research-only; no reliable top-1/top-3 lift.
- Three-axis daily walk-forward: promising diagnostic for hit frequency, but loss-making and protocol-sensitive; continue untouched forward validation only.
- k=1/k=2/k=3 backup blends: no adoption; gross-only and payout-sensitive.
- Second/third ordering: no performance claim until exact prediction-time provenance coverage is materially higher and the eligible subset is checked for selection bias.
- Main and production remain unchanged; PR #44 remains draft and unmerged.

## Reproduction notes

- Axis metrics and chronological drawdown were recomputed from `data/first_axis_switch_forward_audit.csv`, complete dates only, sorting by date, venue, and race; stake fixed at ¥600 per race.
- Term holdout means were recomputed from `data/racer_term_growth_forward_validation.csv`, dates 2026-12-09 through 2026-12-14.
- Other policy totals and provenance counts are quoted from the named committed JSON/Markdown audit artifacts and are not recomputed in this report.
