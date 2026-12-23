# Afternoon Independent Opposition Audit — 2026-12-23

Research-only. No production prediction or ticket logic was changed. All checks below use the research branch only.

## Scope checked

- `research/multi-team-pilot` branch data and scripts for fixed-axis pair forward lock, term-growth chronological validation, entry-course-change shadow, and four-team cross-audit.
- Draft PR #44 status.
- Official BOAT RACE public schedule/results page for 2026-12-23.

## 1. Fixed-axis conditional-pair forward lock: still not eligible

The committed evaluation remains 62 paired settled races across 2026-12-20 and 2026-12-21, versus a target of 300 races / 15 dates. The frozen candidate has 11 hits (17.742%) and ¥49,990 return on ¥37,200 stake (ROI 134.382%). The contemporaneous baseline has 13 hits (20.968%) and ¥25,280 return (ROI 67.957%).

The candidate's +¥24,710 profit advantage is not robust: its largest candidate-only payout is ¥38,700. Capping any single-race return at ¥10,000 reduces candidate return to ¥21,290, below the baseline's ¥25,280. Candidate-only hits = 7; baseline-only hits = 9; both = 4; neither = 42.

**Opposition decision:** do not promote. The observed ROI edge is payout-concentration dependent and comes with two fewer hits. Continue the frozen lock unchanged; no tuning before 300 races / 15 dates.

## 2. Effective-date term ability + course-growth: no holdout lift

The latest committed time-aware evaluation uses 1,714 eligible races (872 train, 842 later-date test; dates 2026-11-25 to 2026-12-14). Term ability features use effective-date cutoffs; course features require verified pre-race snapshots; the same boats/races are paired.

On the 842-race test:
- Ability-only top-ranked winner rate: 20.92%; top-2: 38.78%; top-3: 59.42%.
- Ability + course top-2 composite: 19.82%; 40.07%; 58.52%.
- Composite deltas: -1.10pp top-1, +1.29pp top-2, -0.90pp top-3.
- The course weight 0.75 selected on training gives -0.65pp top-1, +1.42pp top-2, -1.52pp top-3 on test.
- All reported 95% bootstrap intervals for these selected-weight deltas cross zero.

**Opposition decision:** the course-growth addition does not demonstrate reliable overall ranking improvement. The top-2-only lift is uncertain and does not carry through to top-1/top-3. Keep ability-only as the reference diagnostic and do not promote the composite.

## 3. Entry-course-change probability: promising, but incomplete evidence

The 2026-12-23 branch report states a five-date holdout (2026-12-17 to 2026-12-21; 4,608 boat observations) where racer+entry shrinkage improved Brier from 0.079046 to 0.075512 and logloss from 0.283811 to 0.272002. It reports Brier improvement in all six registered entry lanes and both Brier/logloss improvement on all five dates.

However, the report itself says venue-by-venue stability is not checked, and it predicts only the binary event “entry lane differs from actual course,” not the destination course. The report references generated JSON/CSV shadow outputs, but those output files are not present in the current research branch tree. The source script is present, and the research-team workflow for commit `be317f4999165b7cece0395a72f8069603edaa82` completed successfully with five artifacts, but that does not substitute for a committed, inspectable prediction ledger.

**Opposition decision:** retain as a promising calibration candidate only. Before any race-flow use, preserve the exact scored rows in the branch, check venue × entry stability and calibration, then test a six-class destination-course forecast using prior-date-only inputs. No ROI or ticket benefit has yet been established.

## 4. Current axis-switch negative control

The previous frozen non-lane-1 runner-up axis-switch comparison remains a negative result: on the complete 2026-12-08 to 2026-12-17 paired cohort (1,572 races), the policy produced 259 hits vs 262 for current selection and ¥593,050 vs ¥596,770 return. In the 159 triggered races it produced 29 hits vs 32 and ¥89,380 vs ¥93,100. Reject for production; retain as a negative control.

## 5. Repository / safety status

- Draft PR #44 remains open, draft, and unmerged.
- No main branch or production prediction logic was changed.
- The official BOAT RACE site lists 2026-12-23 race schedules and payout pages; current-day results were not used to alter the locked historical evaluations.
- No new policy was tuned against the forward-lock outcomes.

## Final disposition

No candidate in this audit meets the evidence bar for production adoption. The next highest-value task is to recover/commit the entry-course shadow prediction ledger and evaluate destination-course probabilities by venue and entry, then connect only a frozen, pre-race course forecast to a six-ticket portfolio holdout. Keep all work research-only.
