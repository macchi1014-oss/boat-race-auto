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


## Additional bottleneck diagnosis (2026-12-18)

The existing descriptive miss-cause report (`data/second_gen_miss_cause_analysis.json`) gives a clearer priority than adding more generic racer features:

- Across 1,884 races, 357 hit (18.95%). Of the 1,527 misses, 1,017 were first-axis misses (66.6% of all misses). Second-position misses were 273, third-position misses 182, and exact-pairing misses 55.
- First-axis accuracy was only 36.68%. Second-position coverage was 66.77%; third-position coverage was 61.25%.
- In the 308 races paying at least 10,000 yen, only 14 hit (4.55%). First-axis misses were 243 of 294 misses (82.7%). The winner was in the top-four candidate set in only 69.48% of this high-payout subset, versus 86.46% overall.

This suggests two separate tasks: (1) improve which boats enter the top-four pool in chaotic/high-payout races; (2) improve selection of the first-place axis from that pool. Merely rearranging second/third-place tickets cannot repair a wrong first-place candidate.

The existing ticket-axis forward test (`data/second_gen_ticket_axis_forward_validation.json`) is promising but not settled:
- Its 1,098-race test window shows fixed one-axis backup construction at 22.77% hit / 67.39% ROI, fixed two-axis at 22.68% / 69.45%, and fixed three-axis at 20.67% / 68.30%, compared with baseline 18.85% / 58.26%.
- However, the training-only selector chose three axes (training ROI 95.11% among the three axis-count candidates), and its frozen test result was the weaker 20.67% / 68.30%. The script's candidate selector does not include the original baseline in its selection set. Therefore the fixed one-/two-axis test results are diagnostic comparisons, not a validated selected policy. Do not promote based on this one split.

Priority for the next research cycle:
1. Build a first-axis candidate ranking audit with strict time splits, separately reporting winner-in-top4 recall and top1 accuracy.
2. Segment high-payout / chaotic races using only pre-race information, and test whether expanding or changing the top-four candidate pool improves recall without hurting ordinary-race performance.
3. Re-test one-axis vs two-axis backup construction over multiple forward folds, with baseline included as an eligible training policy and exact paired samples.
4. Keep second/third-place ordering work secondary until first-axis and top-four recall improve.


## Existing top-four candidate variants: additional signal

The paired retrospective comparison in `data/second_gen_hierarchical_st_combo.json` shows a potentially useful lead:

| Variant | Winner top-1 | Winner in top-4 | Six-ticket hit | ROI |
|---|---:|---:|---:|---:|
| base_only | 36.68% | 86.46% | 18.95% | 77.04% |
| hierarchical ST t5 mean | 39.28% | 89.38% | 20.91% | 71.78% |
| hierarchical ST t5 combined | 39.65% | 90.07% | 22.08% | 74.75% |

The t5 combined variant improves top-four winner recall by 3.61 percentage points and top1 accuracy by 2.97 points on the same 1,884 races. Six-ticket hit rate rises by 3.13 points, while ROI falls by 2.29 points (and remains below break-even). This is a promising candidate-ranking signal, not a promotion decision: these aggregate figures are retrospective and do not prove the variant was selected without outcome-informed tuning.

Next required test: a strict expanding-window comparison where, for each target date, the variant is selected using only earlier dates; compare top1 accuracy, winner-in-top4 recall, six-ticket hit rate, ROI, and day-level variance against base_only on exactly the same races. Keep a separate final untouched date block if enough data remains. Also audit whether the t5 hierarchical feature is sufficiently populated and whether its prior-date history is truly available at prediction time.


## Expanding-window selector test (2026-12-18)

A research-only expanding-window test was run over the paired rows in `data/second_gen_hierarchical_st_combo.csv`. For each target date, the policy was selected using strictly earlier dates only: highest prior six-ticket hit rate, with prior ROI as tie-break; `base_only` was eligible in the selector. The selected policy was frozen for the entire target date. A 100-prior-race warmup was used. This evaluates the seven existing variants and is not a production change.

```json
{
  "source_races": 1884,
  "dates": 24,
  "walkforward_test_dates": 23,
  "walkforward_test_races": 1728,
  "selection": "prior dates only; max prior hit rate, ROI tie-break; baseline eligible",
  "selected_policy_counts": {
    "base_only": 0,
    "base_plus_hier_t1_mean": 1,
    "base_plus_hier_t1_combined": 0,
    "base_plus_hier_t3_mean": 0,
    "base_plus_hier_t3_combined": 1,
    "base_plus_hier_t5_mean": 0,
    "base_plus_hier_t5_combined": 21
  },
  "selected": {
    "races": 1728,
    "hit_pct": 20.6,
    "top1_pct": 37.33,
    "top4_pct": 88.77,
    "roi_pct": 68.8,
    "profit": -323450
  },
  "fixed": {
    "base_only": {
      "races": 1728,
      "hit_pct": 18.98,
      "top1_pct": 36.75,
      "top4_pct": 86.69,
      "roi_pct": 68.52,
      "profit": -326370
    },
    "base_plus_hier_t1_mean": {
      "races": 1728,
      "hit_pct": 18.11,
      "top1_pct": 37.09,
      "top4_pct": 86.98,
      "roi_pct": 65.18,
      "profit": -361050
    },
    "base_plus_hier_t1_combined": {
      "races": 1728,
      "hit_pct": 18.98,
      "top1_pct": 38.25,
      "top4_pct": 87.44,
      "roi_pct": 71.21,
      "profit": -298490
    },
    "base_plus_hier_t3_mean": {
      "races": 1728,
      "hit_pct": 20.2,
      "top1_pct": 37.85,
      "top4_pct": 87.79,
      "roi_pct": 70.09,
      "profit": -310070
    },
    "base_plus_hier_t3_combined": {
      "races": 1728,
      "hit_pct": 20.37,
      "top1_pct": 37.85,
      "top4_pct": 87.62,
      "roi_pct": 69.96,
      "profit": -311500
    },
    "base_plus_hier_t5_mean": {
      "races": 1728,
      "hit_pct": 21.01,
      "top1_pct": 38.54,
      "top4_pct": 89.41,
      "roi_pct": 70.46,
      "profit": -306250
    },
    "base_plus_hier_t5_combined": {
      "races": 1728,
      "hit_pct": 22.28,
      "top1_pct": 38.83,
      "top4_pct": 89.99,
      "roi_pct": 76.96,
      "profit": -238850
    }
  }
}
```

Interpretation: this is a useful first leakage-resistant check, but the selection objective is deliberately hit-rate-first and the same date series was used to explore the variants previously. It is not a clean untouched holdout. Do not promote based on this result alone; next run a later untouched block or a nested walk-forward with a predeclared policy-selection rule, and report daily drawdown/variance.


## Daily consistency check for t5 combined (2026-12-18)

Compared fixed `base_plus_hier_t5_combined` with `base_only` by date, excluding the final partial date with fewer than 10 paired races. Summary:

```json
{
  "date_range": [
    "2026-11-25",
    "2026-12-17"
  ],
  "days": 23,
  "races": 1883,
  "daily_hit_wins": 12,
  "daily_hit_losses": 9,
  "daily_hit_ties": 2,
  "days_roi_ge_100": {
    "t5": 5,
    "base": 5
  },
  "average_daily_roi_pct": {
    "t5": 73.31,
    "base": 69.3
  }
}
```

The t5 variant does not win on every date: daily hit counts are better on some dates and worse on others. It improves the average daily ROI in this sample, but both remain below break-even. This reinforces research-only status; do not deploy until a genuinely later untouched block and stability checks are available.


## Where t5 combined helps / hurts (2026-12-18)

Paired retrospective breakdown of the same 1,884 races, comparing fixed `base_only` and `base_plus_hier_t5_combined`:

| Group | Races | Base hit | t5 hit | Base ROI | t5 ROI |
|---|---:|---:|---:|---:|---:|
| All | 1,884 | 18.95% | 22.08% | 77.04% | 74.75% |
| Same first-axis lane | 1,230 | 19.84% | 22.28% | 72.60% | 72.99% |
| First-axis lane changed | 654 | 17.28% | 21.71% | 85.39% | 78.06% |

When the first-axis lane changes, t5 raises hit rate by 4.43 percentage points and first-place accuracy from 24.16% to 32.72%, but ROI drops 7.33 points. When the axis stays the same, hit rate rises 2.44 points and ROI is nearly unchanged (+0.39 points). This suggests the ST feature's main contribution is changing the axis more successfully, but its changed-axis payout profile is weaker. It may be improving selection frequency without enough payout calibration.

Important diagnostic only: subgroups defined by whether the predicted axis matched the actual winner are outcome-conditioned and must not be treated as deployable filters. The actionable next research is to score the *strength/conflict* of the base-vs-ST axis change using only pre-race inputs, then test whether a confidence gate can retain the hit-rate gain while reducing ROI loss. Need reconstruct per-race feature margins and perform date-ordered walk-forward; no production change.


## Axis-change gate and model-disagreement hybrid (2026-12-19)

Re-read the current main-branch artifact `data/second_gen_hierarchical_st_combo.csv` rather than relying on the earlier 1,884-row snapshot. The current file contains 13,538 variant rows and 1,934 fully paired races. This supersedes the older subgroup counts above for any comparison against the current artifact. Fixed-policy totals on these 1,934 races:

| Policy | Hit rate | ROI | Simulated P/L |
|---|---:|---:|---:|
| base_only | 18.72% | 77.24% | -¥264,120 |
| t5 combined | 21.72% | 74.02% | -¥301,450 |
| t5 only when first-axis lane is unchanged; otherwise base | 20.27% | 77.98% | -¥255,500 |
| t5 only when the two top-four pools fully agree (4/4); otherwise base | 20.17% | 79.34% | -¥239,700 |
| t5 only when axis is unchanged AND top-four pools agree 4/4; otherwise base | 19.29% | 79.84% | -¥233,880 |

The top-four overlap and first-axis agreement are available from the two pre-race model outputs, so these gates are not outcome-conditioned. They are still retrospective policy tests on the same historical sample used to discover the candidate variants, and are not forward validation.

Detailed subgroup signal:
- First-axis changed: 666 races; base 17.27% hit / 88.76% ROI; t5 21.47% / 77.26%. Hit count rises, but payout return deteriorates.
- First-axis unchanged: 1,268 races; base 19.48% / 71.19%; t5 21.85% / 72.32%.
- Top-four pool overlap 4/4: 993 races; base 20.54% / 72.34%; t5 23.36% / 76.44%.
- Top-four overlap 3/4: 901 races; base 17.20% / 85.42%; t5 20.31% / 73.26%.
- Top-four overlap <=2: only 40 races; too small for a reliable rule.

Interpretation: the broad t5 switch is not optimal for return. Its strongest apparent use is where the two rankings agree on the full candidate pool; in that subset, t5 improves both hit rate and ROI versus base. Where the candidate pool differs by one lane, t5 still improves hit rate but has a materially worse payout profile. A conservative candidate for further forward testing is therefore: use t5 only when base and t5 top-four pools match exactly; otherwise retain base. A stricter axis-unchanged + full-pool-agreement gate improves retrospective ROI further but reduces the hit-rate gain and may be too selective.

Critical caveats:
1. All policies above are evaluated retrospectively on the same 1,934 races; do not treat the best-looking gate as validated or promote it.
2. ROI is still below 100% for every policy. The best gate only reduces simulated loss; it does not establish profitability.
3. The 40-race <=2-overlap subgroup is too small for inference.
4. The next test must freeze the exact gate now, apply it on a later untouched date block, and report paired hit/ROI, daily variance, and confidence intervals. Do not tune thresholds on that holdout.
5. The prior 1,884-race figures and 654/1,230 subgroup counts in earlier sections refer to an earlier artifact snapshot; current artifact now has 1,934 races and 666/1,268 axis-change split. Preserve both as dated snapshots, but use the latest counts above for current conclusions.

No production files or live prediction logic were changed.


## Frozen top-four agreement gate: recent-date stress test (2026-12-19)

After defining the gate as `use t5 only if base and t5 top-four candidate sets agree 4/4; otherwise use base`, the same fixed rule was evaluated by chronological slices on the current paired artifact (1,934 races, 2026-11-25 through 2026-12-18). This is a stress test, not an untouched holdout: the historical period was already used for feature/variant exploration.

| Date slice | Policy | Races | Hit rate | ROI | P/L |
|---|---|---:|---:|---:|---:|
| All | base | 1,934 | 18.72% | 77.24% | -¥264,120 |
| All | t5 fixed | 1,934 | 21.72% | 74.02% | -¥301,450 |
| All | frozen agreement gate | 1,934 | 20.17% | 79.34% | -¥239,700 |
| Last 7 dates (Dec 12-18) | base | 356 | 17.70% | 52.89% | -¥100,620 |
| Last 7 dates | t5 fixed | 356 | 15.45% | 48.54% | -¥109,920 |
| Last 7 dates | frozen agreement gate | 356 | 15.73% | 42.68% | -¥122,430 |
| Last 10 dates (Dec 9-18) | base | 434 | 19.59% | 57.26% | -¥111,300 |
| Last 10 dates | t5 fixed | 434 | 16.59% | 54.01% | -¥119,750 |
| Last 10 dates | frozen agreement gate | 434 | 18.20% | 51.10% | -¥127,340 |

The gate's aggregate ROI advantage over base is not stable in the recent slices. Over the latest 7 dates it loses to base by 2. -? percentage points in hit rate and 10.21 ROI points; the 10-date slice also loses on both hit rate and ROI. Therefore, do not promote this gate. This is evidence of temporal instability / possible regime sensitivity, not proof that the gate is intrinsically bad. All three policies remain below break-even.

Next research priority: obtain a genuinely later period and run the frozen gate without changing thresholds. In parallel, inspect pre-race covariates for temporal drift (candidate agreement frequency, hierarchical ST coverage/level, venue/course mix, weather/wind if already captured) and report whether recent underperformance is concentrated in specific conditions. Do not use the recent outcome slice to tune a new threshold and then call it a holdout.


## Temporal-instability investigation: available pre-race signals and coverage (2026-12-19)

Inspected `data/second_gen_high_payout_pre_race_analysis.json`, `data/second_gen_course_st_segment_analysis.json`, `data/second_gen_course_st_venue_gate_validation.json`, `data/second_gen_snapshot_freshness_audit.json`, and `data/second_gen_hierarchical_st_features.csv`.

### 1) Candidate-pool disagreement is the clearest current warning
Across the 1,934-race artifact, base and t5 top-four pools agree 4/4 in 993 races (51.3%). In the other 941 races, the fixed agreement gate falls back to base. This split is observable before the race and is safe as a feature, but the recent-period stress test showed the policy still did not generalize. Do not treat agreement alone as a sufficient confidence signal.

### 2) Pre-race snapshot coverage is a major bottleneck
The freshness audit covers 3,685 races with six-boat snapshots. For snapshots no older than 30 minutes before deadline:
- all-six numeric ST available in 964 races (26.2%);
- all-six exhibition time available in 2,388 races (64.8%);
- all-six course available in 2,426 races (65.9%).
For snapshots no older than 10 minutes, all-six numeric ST is available in only 829 races (22.5%), exhibition time in 2,089 (56.7%), and course in 2,117 (57.5%). Therefore any gate heavily dependent on live ST can be operating on a minority of races or silently falling back to preview/history. Every evaluation should stratify by source and freshness age, and explicitly report coverage; missingness itself may be informative but must not be conflated with poor racer ability.

### 3) High-payout races show different race-shape signals, but samples are limited
The pre-race feature audit identifies 320 races with trifecta payout >=¥10,000 (16.55% of 1,934). Six-ticket hit rate overall is 18.72%; in this high-payout subset it is 4.69% (15 hits). Descriptive comparisons:
- R1-R4: pre-race course-change count mean 0.561 in high-payout races vs 0.378 overall for that segment; high-payout six-ticket hit rate 4.81% (104 races).
- R5-R8: course-change count 0.277 in high-payout races vs 0.427 overall; high-payout hit rate 1.79% (112 races).
- R9-R12: course-change count 0 in the high-payout subset vs 0.278 overall; high-payout hit rate 7.69% (104 races).
These are descriptive, outcome-defined groups, not a deployable rule. Course-change values are available for only a subset (e.g. 131/320 high-payout races overall), so the apparent differences may partly reflect missingness and race mix. Do not infer that course changes cause high payouts.

### 4) Existing course-ST segment research reinforces that effects are conditional
The 1,934-race paired course-ST segment report has 917 feature-active and 1,017 inactive races. Raw course-ST changed predictions in 816 races, gained 43 hits and lost 28, but only changed the top1 candidate in 124 races. Several segment-by-available-boat subgroups show positive and negative ROI changes; e.g. R5-R8 with five available boats (85 races) improved hit rate 22.35% to 25.88% and ROI 66.63% to 97.24%, while R1-R4 with six boats (102 races) kept hit rate at 20.59% but ROI fell 82.66% to 64.35%. These subgroup sizes are exploratory and all are still under 100% ROI overall; no segment gate is ready for deployment.

### Next experiment (predeclared; research-only)
Build one race-level table joining base/t5 outputs to hierarchical feature provenance and snapshot audit fields. For each race, retain: (a) t5 source and sample count distribution across the six entrants; (b) course source (snapshot vs entry fallback); (c) all-six snapshot freshness; (d) all-six ST/exhibition/course availability; (e) candidate-pool overlap; (f) venue and R1-R4/R5-R8/R9-R12. Then compare fixed base, fixed t5, and frozen agreement gate in chronological folds, stratified by these *pre-race* availability/source groups. Report sample size and confidence intervals; do not tune gates on the final fold. This will distinguish model drift from feature-coverage drift more directly.

No production prediction code was changed. Findings are descriptive and research-only.


## Hierarchical feature provenance × model performance (2026-12-19)

Joined the 3,685-race / 22,110-entrant `second_gen_hierarchical_st_features.csv` to the 1,934 paired base-vs-t5 ticket rows by date, venue, and race. All features are strictly prior-date; outcomes are used only to score tickets.

### Provenance distribution
Across 22,110 entrant rows, t5 source was:
- `racer_all`: 13,450 (60.8%)
- `population`: 8,159 (36.9%)
- course-specific sources combined (`racer_course_all_venues` + `racer_venue_course`): 501 (2.3%).

At race level, 836/3,685 races had all six entrants sourced from population; 464/3,685 had all six from `racer_all`; only 130/3,685 had at least one course-specific t5 source. Source mix changed sharply over time: 25 Nov–27 Nov were entirely population fallback; by 14–18 Dec, 46.2–61.3% of races had all six t5 sources as `racer_all`, while 15.4–22.4% still had at least one population fallback. This is a material feature-distribution shift, not just a model-score shift.

### Paired ticket results by t5 provenance (1,934-race paired artifact)
Same six tickets / ¥600 per race:
- All six population (836 races): base 19.26% hit / 106.96% ROI; t5 26.08% / 86.78% ROI.
- All six `racer_all` (464): base 16.59% / 59.09%; t5 14.01% / 44.93%.
- At least one course-specific t5 source (130): base 23.85% / 50.05%; t5 23.08% / 69.90%.
- Any population source (1,368): base 18.86% / 85.07%; t5 23.98% / 83.31%.
- All six non-population/personalized (566): base 18.37% / 58.31%; t5 16.25% / 51.57%.

Recent 7 dates (12–18 Dec, 356 races):
- all-six `racer_all` (184): base 13.59% / 65.68%; t5 9.78% / 37.28%.
- any population (94): base 19.15% / 33.28%; t5 17.02% / 42.84%.
- at least one course-specific source (90): base 25.56% / 47.22%; t5 24.44% / 75.04%.

These are retrospective descriptive slices, with overlapping groups and small course-specific samples. They are not independent validation, and every ROI above is below 100% except the base population-only slice (which itself is selected by source provenance and may be noisy). In particular, do not interpret the population-only ROI as a reason to force population fallback: t5 hit rate rises but payout capture worsens. The sharpest actionable hypothesis is that t5's broad `racer_all` estimates are currently over-influencing candidate order; test shrinkage/weight caps against base, separately by provenance, in chronological folds. Course-specific t5 evidence is promising but only 130 races overall and 90 recent, so require a larger future sample before any use.

### Next predeclared test
Run a provenance-aware shrinkage experiment with no outcome-derived thresholds: compare base, current t5, and t5 contributions shrunk toward base according to source tier and sample count. Use strictly prior-date source labels and sample counts; define tiers before scoring; report all races plus provenance strata and date folds. Do not promote until a genuinely later untouched holdout confirms the gain and ROI improves without relying on a few payouts. Production unchanged.


## 2026-12-19 provenance-aware ticket-rank fusion probe (research only)

Using the 1,934 paired races in `data/second_gen_hierarchical_st_combo.csv` joined by date/venue/race to all six entrant rows in `data/second_gen_hierarchical_st_features.csv`, a ticket-level rank-fusion probe was run. For each race, candidate trifectas from base and t5-combined were unioned; each model contributed reciprocal rank (1/rank) and the six highest weighted-sum tickets were selected. This is a ticket-list fusion probe, not a rerun of the underlying entrant scoring model.

Tested t5 weights 0.25/0.50/0.75 globally. Global results respectively: hit 19.70/22.08/22.54%, ROI 70.52/72.49/75.29%; all were below the base-only 18.72% / 77.24% ROI. A source-tier rule was then tested: if all six t5 sources were `racer_all`, set t5 rank weight to 0; otherwise set it to 0.75 (thus population-only and any-course-specific/mixed-source races received 0.75). This retrospective rule yielded 22.80% hit / 77.53% ROI / -¥260,770 over 1,934 races, versus base 18.72% / 77.24% / -¥264,120 and t5 21.72% / 74.02% / -¥301,450. Recent 10 dates (434 races): base 19.59% / 57.26%, rule 19.59% / 64.72%. Recent 7 dates (356): base 17.70% / 52.89%, rule 17.98% / 62.38%.

Interpretation: suppressing broad `racer_all`-only t5 rankings while retaining t5 influence elsewhere is a plausible direction; aggregate ROI lift is only +0.29 percentage points and remains deeply unprofitable. The source rule was selected after examining these same data, so this is explicitly retrospective and subject to selection bias. It is NOT a promotion candidate. Next required test: freeze the rule and evaluate only on future untouched dates, while also testing a continuous source/sample-count shrinkage (not a hard all-six source switch). Production remains unchanged.


## 2026-12-19 continuous source/sample shrinkage probe (research only)

A second ticket-rank fusion probe assigned each entrant a t5 weight and averaged the six weights to obtain the race-level t5 rank-fusion weight. Population fallback was assigned 0.75; non-population sources were assigned (0.75*n/(n+k)), where n is the entrant's t5_samples and k was tested at 3, 8, and 15. The six final tickets were selected from the union of base and t5-combined candidate tickets by weighted reciprocal rank.

Paired 1,934-race results: base 18.72% hit / 77.24% ROI; t5 21.72% / 74.02%. k=3: 23.11% / 78.03% / -¥254,970; k=8: 22.91% / 72.84%; k=15: 22.70% / 71.53%. The simpler source-only rule was 22.49% / 70.93%. On recent 7 dates (356 races), k=3 was 17.70% / 55.01% versus base 17.70% / 52.89%; on recent 10 dates (434), k=3 was 19.59% / 60.32% versus base 19.59% / 57.26%. These are in-sample exploratory results; k=3 was selected after comparing the grid, so it is not an unbiased validation and ROI remains far below break-even. This remains research-only. Freeze k=3 as a candidate hypothesis only, then evaluate prospectively on untouched future dates; do not promote to production.

Important limitation: this is rank fusion of the two existing six-ticket lists, not a refit of entrant-level ST scores. It tests whether source/sample reliability can guide how much the t5 candidate ordering influences the ticket list, but does not prove the underlying hierarchical ST feature should receive these weights.


## 2026-12-19 frozen prospective monitor prepared

Added `provenance_rank_fusion_prospective.py` on the research branch. It freezes the candidate rule after 2026-12-18: per-entrant weight is 0.75 for population fallback and otherwise (0.75*n/(n+3)); the race weight is the six-entrant mean; the final six tickets are selected by weighted reciprocal-rank fusion of the base and t5-combined candidate lists. It only evaluates dates strictly later than the cutoff, requires paired settled base/t5 rows, six feature rows, and the explicit strictly-before-target-date feature cutoff flag; it reports daily and cumulative hit/ROI/P&L and exclusions. It writes a research JSON only and never touches production prediction files.

At preparation time, main-branch source data ended on 2026-12-18 (1,934 paired races / 22,110 feature rows), so there are zero post-cutoff races to score yet. The monitor is therefore prepared but has no prospective result; it must not be represented as a successful forward test. Next evaluation begins when the normal data pipeline publishes settled races dated 2026-12-19 or later.


## 2026-12-19 re-audit: chronological course-ST venue gate

Re-read the saved `second_gen_course_st_venue_gate_validation.json` rather than relying on the earlier segment summaries. This is a single chronological split: 14 train dates / 1,011 races and 10 later test dates / 243 R1-R8 races. The per-venue gate was chosen on training dates only (minimum 25 races per venue, requiring both at least +1 hit and better ROI).

Held-out test results, same 243 race IDs and six tickets / ¥600 per race:
- Baseline: 55/243 hits (22.63%), ROI 57.53%, P/L -¥61,920.
- Raw course-ST at all venues: 60/243 (24.69%), ROI 63.35%, P/L -¥53,440.
- Training-selected venue gate: 55/243 (22.63%), ROI 58.06%, P/L -¥61,150.

Interpretation: raw course-ST gained 5 test hits and +5.82 ROI points vs baseline, while the more complicated venue gate gained zero hits and only +0.53 ROI points. Even raw course-ST remained deeply unprofitable, and the test contains only 243 races over 10 dates. This supports continued broad shadow evaluation of course-ST, not enabling it in production; it does not support the per-venue gate. The one-split result is preliminary and must be checked on additional untouched dates.


## 2026-12-19 course-ST multiplier audit: apparent holdout gain is not promotion evidence

Inspected `course_st_multiplier_research.json` and its source design. The artifact covers only 2026-12-15 through 2026-12-18 (four dates); its chronological split has two training dates and only two holdout dates, 187 eligible races. It compares five multipliers across four feature families and three active-boat cohorts, so the displayed holdout maximum is exposed to substantial multiple-comparison/selection risk.

On those 187 holdout races, raw ST multiplier 0.5 gives 34 hits (18.18%) and 59.80% ROI versus multiplier 0.0 at 31 hits (16.58%) / 57.53% ROI. Shrunk ST multiplier 1.0 shows 31 hits / 104.55% ROI and multiplier 1.25 shows 33 hits / 107.33% ROI; however, these values are among many tested combinations, are based on only two dates, and remain a post-hoc best-of-grid result. The JSON's top-one/top-two payout-exclusion sensitivities remain above 100% for these two rows, but that does not remove the multiple-testing or two-date instability problem.

Decision: do not select or promote any multiplier from this artifact. Treat the entire grid as exploratory, freeze a single future candidate only after a training-only selection protocol is defined, and assess it on new untouched dates. The existing course-ST shadow work remains research-only; production unchanged.


## 2026-12-19: course-ST × hierarchical racer-ST overlap audit

Inspected `second_gen_hierarchical_st_combo.py`, `course_st_live_shadow.py`, `second_gen_venue_course_st_validation.py`, and joined the current research-branch feature/evaluation CSVs by date, venue, race, and pre-race feature course.

- Hierarchical t5 uses prior-date ST means/stddevs with source fallback: venue-course → racer-course across venues → racer-all → population; it adds the t5 mean and (combined variant) t5 standard deviation to a base score that already includes `average_start_timing`.
- Course-ST shadow separately ranks each racer's prior ST at the predicted course (with sparse course observations shrunk toward the racer's overall ST mean). Both features therefore encode overlapping historical start-timing behavior, though their scopes and shrinkage differ.
- Across 2,916 matched entrant-feature rows from the 539 course-ST shadow rows that had persisted lane components, Pearson correlation between hierarchical t5 ST mean and raw course-ST rank points was -0.350; against shrunk course-ST rank points it was -0.551. For t5 ST stddev the corresponding correlations were -0.157 and -0.242. Negative sign is expected because lower ST is better and higher rank points are better.
- Matched hierarchical source counts: racer_all 2,620; racer_course_all_venues 170; racer_venue_course 32; population 94. Counts are entrant rows, not independent races.

Interpretation: there is measurable overlap, especially between t5 mean and the shrunk course-ST rank. This is evidence of correlated inputs / possible double-counting, not proof that combined predictions are worse or that the signals are interchangeable. The join is limited to the 539 shadow races with persisted lane components and is retrospective. Do not add both at full weight or promote a combined score from this correlation alone.

Next validation: on a future frozen prospective ledger, compare base, hierarchical-ST-only, course-ST-only, and a capped/shrunk combined model on the same eligible races and six-ticket budget. Keep source tier, sample count, missingness, and date-level results; select weights only on earlier dates and report untouched later dates separately. Production remains unchanged.


## 2026-12-19: コースSTと階層STの情報重複監査

ソースコードを確認し、両特徴の定義を照合した。

- 階層ST（`second_gen_hierarchical_st_combo.py`）は、同一選手・同一場・事前コース → 同一選手・同一コース（全場）→ 同一選手全体 → 全体母集団の順に履歴を選び、過去日ST平均を母集団平均へ事前強度5で縮約する。combined variant は平均に加えてST標準偏差も順位点へ加える。
- コースST（`second_gen_course_st_reliability.py`）は、同一選手のコース別平均STを、同一選手の全体平均STへ有効観測数に応じて縮約する。基礎指標に対して追加の順位点として加算する。
- したがって両者は完全に独立した特徴ではない。特にコース別STと階層STの上位ソースは同一または重複するST観測を使い得る。両方を固定加点すると、スタート能力を二重評価するリスクがある。
- ただし定義は同一ではない。階層STは会場・コースの階層選択と母集団事前分布、標準偏差（安定性）を含む。一方、コースSTはコース平均を選手全体平均へ縮約する別設計である。

**次の検証仮説:** (1) 基礎モデル、(2) コースSTのみ、(3) 階層STのみ、(4) 両方を単純加算、(5) 相関・重複を抑えるゲート付き併用、を同一レース・同一6点・時系列分割で比較する。予想軸の一致/変更、1着候補捕捉、3着候補捕捉、的中率、回収率、日別安定性を併記する。特徴値の生成元とサンプル数もレース単位で記録する。

現時点ではこの監査はコード定義の照合であり、新しいバックテスト数値は算出していない。特徴の併用・重み変更は本番へ反映していない。


## 2026-12-19: コースST×階層STのチケット順位融合プローブ

既存の2つの予想CSVを日付・場・レースで突合し、同一レース1,884件に限定して、各モデルの6点（本線3＋押さえ3）の順位を逆順位加点（1位=1、2位=1/2…）で融合。候補は各モデルが既に出した組み合わせの和集合から上位6点を選択した。新しい艇スコアを再学習した検証ではなく、既存チケットの順位融合に限定した探索。

| 方針 | 的中 | 的中率 | 回収率 | 損益 |
|---|---:|---:|---:|---:|
| 基礎 | 357/1,884 | 18.95% | 77.04% | -¥259,580 |
| コースST単独 | 370/1,884 | 19.64% | 79.02% | -¥237,210 |
| 階層ST t5単独 | 416/1,884 | 22.08% | 74.75% | -¥285,420 |
| 基礎＋コースST＋階層ST（各1.0） | 416/1,884 | 22.08% | 79.24% | -¥234,620 |
| 基礎＋コースST 0.75＋階層ST 0.25 | 372/1,884 | 19.75% | 80.19% | -¥223,930 |

最近7日（306件）では、基礎18.95%/47.67% ROI、均等融合19.61%/53.62%、階層ST軽め20.92%/56.20%。最近10日（384件）では、基礎20.83%/53.66%、均等融合21.09%/59.57%、階層ST軽め22.14%/60.16%。均等融合は日別的中数で基礎を15日上回り、3日下回り、6日同数。階層ST軽めは9日上回り、4日下回り、11日同数。

**解釈:** チケット順位融合は、階層ST単独より回収率を少し押し上げ、コースST単独より的中率を押し上げる可能性を示した。ただし全体・直近とも回収率100%未満で赤字。融合比率は同じ期間の結果を見てから試した探索値であり、未使用の未来データによる検証ではない。最近7日・10日も独立ホールドアウトではない。したがって採用・本番反映は禁止。次は比率を固定し、2026-12-18より後の新規日付だけで前向き評価する。

データ整合性: コースST CSVと階層ST CSVの各13,188行から、共通レース1,884件（24日）を抽出。各モデルの同一レースの結果・払戻を照合して評価。想定投資は6点×100円/レース。


## 2026-12-19 追加調査: 予想リスト間の重複・独立性

対象はコースST信頼度CSVと階層ST t5 combined CSVの共通1,884レース。各方式の本線3点＋押さえ3点、計6点を集合として比較した。払戻は共通の実結果を使用し、1レース600円固定で再集計。

- baseとcourse-ST rawの6点重複数は平均5.30点/6点。1着候補も1,884レース中1,767レース（93.8%）で一致。course-ST rawは基礎予想とかなり近く、独立した別モデルというより基礎候補の微調整に近い。
- baseとhierarchical t5の重複数は平均2.80点/6点、1着候補一致は1,230/1,884（65.3%）。course-STとhierarchical t5の重複数は平均2.85点、1着候補一致は1,243/1,884（66.0%）。階層STの方が基礎予想に対して候補の多様性を持つ。
- base/course-STの6点重複数別では、重複3点の47レースでcourse-ST rawの的中率27.66%（base14.89%）、重複5点の198レースでは23.74%（base21.21%）。ただし重複3点群は少数で、事後セグメント分析。重複6点群1,252レースでは両者の結果は完全に同じ。
- base/hierarchical t5の重複1点群82レースではbase7.32%、t5 20.73%だが、ROIはbase13.41%、t5 67.66%。重複4点群473レースではbase20.30%、t5 23.68%、ROIはbase63.20%、t5 90.32%。重複0点群314レースではt5の的中率は上がる一方、ROIは43.84%（base65.46%）。候補の違いが大きいほど常に有利とは言えず、高配当捕捉との関係も不安定。
- 直近7日（12/12–18、306レース）ではbase/course-STの平均重複は4.41点。全期間平均5.30点より差分が大きくなっているが、直近期間のcourse-ST優位は独立ホールドアウトではない。

解釈: course-STはbaseと強く重複し、単独で大きく予想構造を変える要素ではない。一方、hierarchical t5は候補を広く入れ替えるため的中率改善に寄与し得るが、重複度だけで採否を決めるとROIを損なう区分もある。したがって「重複が少ない時だけt5を採用」などのルールは現時点で作らない。次の検証では、予測日より前のデータだけで重複度・特徴量出所・直近成績を使うゲートを固定し、未使用の将来日で評価する。全体ROIは依然100%未満であり、本番反映なし。


## 2026-12-19 追加調査: 将来検証モニターの入力品質チェック

prospective rank-fusion monitorの対象CSVを独立に点検。
- 階層ST特徴量: 21,210行 / 3,535レース / 24日（2026-11-25〜2026-12-18）。全レースで6行、レーサー番号6名ユニーク、feature_cutoff_ruleは全行 `strictly_before_target_date`、t5_samplesは全て数値かつ非負。
- t5_source件数: population 8,123、racer_all 12,649、racer_course_all_venues 335、racer_venue_course 103。未知ソースなし。
- 階層ST候補CSV: base_onlyとbase_plus_hier_t5_combinedは各1,884レース。今回の対象範囲で同一レース・同一variantの重複行なし。
- この点検で確認できたのは保存済み特徴量のcutoffラベルと構造整合性。元の履歴抽出コードを全件再実行したわけではないため、ラベルだけをもって完全なデータ非漏洩を証明したとは扱わない。

この確認を受け、将来検証スクリプト `provenance_rank_fusion_prospective.py` を研究ブランチ上で堅牢化。重複variant、6名の重複/不足、未知source、不正なsample数、重複ticketを評価から除外する検査を追加した。commit: `c19925d8e906a4b1a2426ffe30ac7c68de1d89f9`。

重要: データの最新日付は2026-12-18で、cutoffも2026-12-18のため、将来検証対象はまだ0レース。スクリプトは未実行であり、prospective成績は存在しない。GitHub Actionsの実行・Pythonランナーはこの作業環境から起動できないため、実行済みとは記載しない。本番変更なし。


## 2026-12-19 追加対応: 将来検証を定期研究ワークフローへ接続

前回の点検で、prospective monitor単体は既存CSVを読むだけで、新しい日付の特徴量/候補CSVを自力では生成しないことを確認。既存の `precision-research.yml` は6時間ごとに実行され、`racer_history.py` → `second_gen_hierarchical_st_validation.py`（特徴量CSV生成）→ `second_gen_hierarchical_st_combo.py`（base/t5候補CSV生成）の順で処理する。この生成直後にmonitorを実行する構成が適切。

そのため、mainブランチに研究専用スクリプト `provenance_rank_fusion_prospective.py` を追加（commit `bc3ca0df48885ec579fcd61da038e59f5eed5583`）。また `.github/workflows/precision-research.yml` に、階層ST候補生成直後のmonitor実行と出力安全性/件数整合チェックを追加（commit `c857a20121e5fb0d615a41d86d956417a9fef696`）。スクリプトはcutoff 2026-12-18より後の日付だけを評価し、研究JSONのみを生成する。予想本番ファイル/ロジックへの書き込みはない。

これはワークフローへの接続まで完了した状態であり、今回のGitHub API確認では当該commitのActions runをまだ確認できていない。したがって「実行成功」とは扱わない。次の定期研究実行で実際のrunと `data/provenance_rank_fusion_prospective.json` の出力を確認して初めて運用開始とする。将来対象データがなければ `awaiting_future_dates` のまま安全に通過する想定。


## 2026-12-19 prospective monitor execution check
- Main-branch Precision Research workflow run #180 for commit `c857a20121e5fb0d615a41d86d956417a9fef696` completed successfully; all 106 listed steps completed successfully.
- The frozen provenance-aware rank-fusion monitor ran and reported `awaiting_future_dates`, `evaluated_races: 0`. Its safety validation passed and confirmed production unchanged.
- Interpretation: the automation is wired and executing, but there are not yet any settled race rows dated after the frozen cutoff (2026-12-18) in the generated research data. No prospective hit-rate or ROI evidence exists yet; this is not a model improvement result.

- Follow-up scheduled run #181 (`schedule`, run ID `50362979352`) also completed successfully. The prospective monitor again passed validation but remained `awaiting_future_dates` with 0 evaluated races. The latest run therefore confirms repeatable execution, not a measured improvement; new post-cutoff settled race data is still the gating input.
