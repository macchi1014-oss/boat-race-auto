# Independent AI research audit (2026-12-18)

## Scope and safety
- Research-only branch. No changes to `main.py`, live picks, production schedules, or `predictions.csv`.
- Existing research scripts and append-only shadow datasets are extensive. Do not create another overlapping shadow model until the current evidence is reconciled.
- Use only data available before each race deadline for features and policy selection. Outcomes and payout may be joined only after picks are frozen.
- Every comparison must use the same paired race population, six tickets, and 600-yen simulated stake unless a clearly labelled separate ticket-budget experiment is being run.

## Verified findings from committed evaluation files

| Candidate | Paired races | Baseline hit / ROI | Candidate hit / ROI | Interpretation |
|---|---:|---:|---:|---|
| Role-specific daily walk-forward | 1,416 | 18.93% / 59.31% | 22.18% / 68.73% | Largest hit-rate gain found in this audit; still deeply negative ROI. |
| Recent racer form | 2,185 | 15.79% / 62.58% | 16.02% / 69.93% | Small hit gain and ROI gain; needs longer prospective confirmation. |
| Course-specific prior ST (raw) | 2,242 | 15.88% / 62.94% | 16.73% / 71.27% | Same race count; promising shadow candidate, but still negative ROI. |
| Course-ST shrinkage | 2,086 | **16.01% / 62.79%** | **16.83% / 79.05%** | Recomputed baseline from the exact same 2,086 rows with a non-empty shrinkage result; candidate remains negative ROI. |
| Adaptive racer profile | 2,242 | 15.88% / 62.94% | 15.88% / 67.17% | ROI gain without hit-rate gain; day-level losses show instability. |
| Racer + rising motor | 2,182 | 15.77% / 62.51% | 15.54% / 66.45% | ROI gain but fewer hits; not a hit-rate improvement. |

The course-ST shrinkage paired baseline was recalculated directly from `data/course_st_live_shadow_evaluation.csv`, filtering to the exact 2,086 rows where `course_st_shrunk_hit` is present. Baseline: 334/2,086 hits, 785,860 yen return on 1,251,600 yen stake. Candidate: 351/2,086 hits, 989,390 yen return on the same stake. This corrects the misleading full-sample baseline shown in the summary JSON.

All reported ROI values are below 100%; every candidate is losing at the stated 600-yen stake. These are shadow/backtest results, not proof of future profitability.

## High-priority audit conclusions

1. **Separate hit-rate optimization from payout optimization.** The role-specific walk-forward chooses a policy using prior-date hit rate, then ROI and position coverage as tie-breakers. That is sensible for a hit-rate target, but it does not optimize expected profit. Run separate policies with (a) hit rate as the primary objective, (b) ROI / net return as primary objective, and (c) a conservative utility objective that penalizes unstable daily returns. Never select on the test date.
2. **Fix paired-sample reporting.** Every variant must be scored on exactly the same race keys as its baseline. If a feature is unavailable, report both (a) the paired eligible subset baseline and (b) coverage loss against the full population. Never present a smaller-sample candidate against a larger-sample baseline as a direct win.
3. **Measure uncertainty and day-to-day stability.** Add paired bootstrap confidence intervals clustered by calendar date, day-level ROI distribution, worst-day loss, and paired hit/no-hit discordance. A few high-payout races can dominate ROI; show results with and without the largest payout observations as a sensitivity diagnostic, not as a replacement metric.
4. **Audit ticket construction by finishing position.** Preserve separate first-, second-, and third-position coverage. Identify whether misses are caused by wrong first-axis selection or by second/third-place ordering. Compare six-ticket allocations with fixed 3+3 main/backup while keeping total stake constant.
5. **Treat odds as a pre-deadline probability/calibration feature, not a result feature.** Verify timestamp, market snapshot completeness, missing odds, and late movement. Compare model probabilities to implied probabilities with calibration and expected-value tests; do not let post-deadline odds or payouts leak into picks.
6. **Use the existing course-ST and racer-form work before inventing more features.** Test interactions only when they have a clear racing hypothesis (e.g. course-specific ST × exhibition ST, recent form × course suitability, entry/course change × first-axis reliability), with a small predeclared grid and forward holdout.
7. **Video research is a separate evidence stream.** Use only publicly accessible, permitted race footage and retain source URL, race key, observation timestamp, and a compact annotation schema (start reaction, acceleration, turn entry, lane/boat movement, contact/interference, and finish). Do not make video acquisition a blocker for the tabular validation work.

## Immediate research plan

### A. Consolidate comparison integrity
- Keep the exact paired-subset calculation for course-ST shrinkage as a regression check.
- Produce one consolidated comparison table for all shadow candidates with race-key hashes, sample coverage, hit rate, ROI, profit, daily distribution, and confidence intervals.
- Confirm all six-ticket variants count returns consistently and that duplicate tickets are not silently treated as extra unique combinations.

### B. Run separate selection objectives
- Reuse the existing role-specific walk-forward inputs.
- Keep identical expanding-window dates and six-ticket budget.
- Compare hit-first selection against ROI-first and conservative utility selection.
- Report fold-by-fold selected policy, test metrics, and how often each policy changes.
- Include a fixed-policy benchmark so adaptive selection is not mistaken for a stable improvement.

### C. Diagnose the largest remaining hit-rate bottleneck
- Build miss cohorts: first-axis missed; first axis covered but second/third order missed; feature unavailable; late entry/course change; and low-confidence/poor-data races.
- For each cohort, measure whether a different six-ticket allocation can recover hits without reducing coverage elsewhere.
- Keep race-skip policy separate from prediction quality; report coverage and returns per eligible race and per all-race population.

### D. Promotion gate
No candidate enters production unless it:
- improves on an exact paired population over multiple forward periods;
- has no leakage and reproducible frozen predictions;
- reports uncertainty and daily downside;
- improves the declared target (hit rate or ROI) without hiding the other metric;
- survives a later untouched holdout;
- is reviewed in a separate PR. No direct production edit from this audit.

## Existing files to reuse
- `second_gen_role_specific_walkforward.py` and `data/second_gen_role_specific_walkforward.json`
- `racer_trend_live_shadow.py` and `data/racer_trend_live_shadow_evaluation.json`
- `course_st_live_shadow.py` and `data/course_st_live_shadow_evaluation.json`
- `adaptive_profile_live_shadow.py` and `data/adaptive_profile_live_shadow_evaluation.json`
- `motor_rising_live_shadow.py` and `data/motor_rising_live_shadow_evaluation.json`
- Related existing research: first-axis reliability/switch audits, exhibition-ST interaction forward tests, official course-ST audits, trifecta probability shadow tests, race-flow pattern research, and racer-term growth validation.

## External independent-agent handoff
Issue #34 contains the task brief. An issue is a task specification, not evidence that Codex, Claude, or another external agent has started. This audit was prepared from repository files and committed evaluation outputs; no external AI execution is claimed here.
