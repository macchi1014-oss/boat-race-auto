# Batch 305 — Prior-racer-style forward artifact reconciliation

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only artifact audit. No prediction code, weights, tickets, schedules, or production files changed.

## Current artifact state

Fetched the current research-branch files:
- `data/second_gen_prior_racer_style_forward_validation.json`
- `data/second_gen_prior_racer_style_forward_validation.csv`
- `second_gen_prior_racer_style_forward_validation.py`
- `data/second_gen_hierarchical_st_combo.csv`
- `data/racer_history.csv`
- Default-branch `data/race_results.csv`

The JSON and CSV agree with each other on the currently stored forward-evaluation sample:
- 464 matched races
- Test dates: 2026-12-13 through 2026-12-21 (9 calendar dates)
- Training dates end 2026-12-12; selected weight 0.5
- Candidate: 112 hits / 24.14%, return ¥181,070, stake ¥278,400, ROI 65.04%, loss ¥97,330
- Baseline: 85 hits / 18.32%, return ¥138,940, stake ¥278,400, ROI 49.91%, loss ¥139,460
- Candidate hit-rate edge: +5.82 percentage points; ROI edge: +15.13 percentage points
- Candidate and baseline hit counts recomputed from the CSV agree with JSON. Returns were independently recomputed from CSV hit flags, payout, and baseline winning-slot multiplicity.

## Material inconsistency with Batch 304 note

The existing `research/batch_304_prior_racer_style_holdout_robustness.md` describes a different evaluation:
- 430 races, test dates 2026-12-18 through 2026-12-27 (10 dates)
- Candidate 98 hits / 22.79%, ROI 59.34%
- Baseline 80 hits / 18.60%, ROI 56.67%

Those values do not match the current forward JSON/CSV, which contain 464 rows only through 2026-12-21. The current JSON/CSV therefore cannot substantiate the Batch 304 note's Dec18-27 sample, paired-test p-value, or daily bootstrap claims. Keep Batch 304 as a record of the earlier analysis, but do not treat its numbers as the current artifact result until the exact 430-row source snapshot is recovered and checksummed.

The current default-branch `data/race_results.csv` contains settled records through 2026-12-27, while the research-branch `data/second_gen_hierarchical_st_combo.csv` used by the generator ends 2026-12-21. The candidate pipeline is therefore not yet extended over the later settled dates. The current forward script selects the weight from a 70/30 chronological split of whatever race dates are present; it does not implement the frozen Nov25-Dec17 / Dec18-Dec27 split described in Batch 304.

## Decision

**HOLD — no adoption.** The currently stored 464-race artifact shows a meaningful hit-rate and ROI advantage over its matched baseline, but both policies remain substantially below break-even. The nine-date sample is short, and the later settled dates have not been included in this candidate pipeline. Do not retune or combine signals from this sample.

## Required repair before the next performance claim

1. Rebuild the prior-style source from a consistent, versioned input snapshot that includes settled races through the latest available date.
2. Freeze the training/test date boundary and selected weight before generating test predictions; preserve the prior 0.5 setting if continuing the Batch 304 test, rather than reselecting it on the same test.
3. Generate one immutable paired CSV and JSON from the same run, including explicit train/test dates, source commit SHAs, row counts, and checksums.
4. Assert that CSV row count, unique race keys, JSON test count, candidate hit count, baseline hit count, and payout totals agree.
5. Continue until at least 20 untouched calendar dates are evaluated, with refund-adjusted ROI. Keep all changes research-only.

No production files were changed.
