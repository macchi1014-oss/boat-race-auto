# Morning Clustered Uncertainty Audit — 2026-12-25

Research-only. Branch: `research/multi-team-pilot`. No main/prod logic changes and no PR merge.

## Work performed

Re-read the committed term-growth validation script, JSON result, and race-level CSV. Recomputed the six-date holdout uncertainty using a date-cluster bootstrap (20,000 replicates; deterministic LCG seed 20261225). The unit resampled was the whole calendar date, retaining all races from each sampled date. Also recomputed descriptive venue-stratified paired deltas from the same test CSV.

## Data integrity

- Validation CSV rows: 1,714.
- Eligible chronological holdout rows: 842 across 6 dates (2026-12-09 to 2026-12-14).
- Duplicate (date, venue, race) keys in the validation CSV: 0.
- The same 842 race rows are used for ability-only and ability-plus-course comparisons.
- This is a diagnostic ranking metric, not betting ROI.

## Date-cluster bootstrap result

Composite minus ability-only, equal-date-weighted delta:

| Metric | Delta | 95% date-cluster bootstrap interval |
|---|---:|---:|
| Winner in top 1 | -1.38 pp | [-4.19, +1.03] pp |
| Winner in top 2 | +1.37 pp | [-1.25, +4.45] pp |
| Winner in top 3 | -0.79 pp | [-3.93, +2.08] pp |

All three intervals include zero. The top-1 and top-3 point estimates remain negative; top-2 is positive but uncertain. This agrees with the prior race-row bootstrap conclusion: no reliable overall improvement. Date clustering does not reverse the adoption decision.

Daily deltas vary materially. Top-1 ranges from -7.12 pp (Dec 9) to +1.72 pp (Dec 12); top-3 reaches -7.39 pp (Dec 14). This is a warning against treating the pooled point estimate as stable.

## Venue stratification

The holdout contains 22 venues with eligible samples, but per-venue cells are small (12 to 56 races). Descriptive top-1 deltas range from -20.83 pp (venue 14, n=12) to +12.95 pp (venue 23, n=56). These are not reliable venue effects and must not be used to create venue-specific weights. The small cells are exploratory only.

## Data-source update checked 2026-12-25

- Official BOAT RACE download page continues to list half-year racer term files, race-results downloads, and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official successor OpenAPI continues to publish programs, preview, and results. Its schema warns that historical preview values are re-collected final values and may differ from the exact pre-deadline snapshot; preview weather may reflect the previous race's result. Use preview fields only with explicit provenance and do not label historical final preview as a captured live snapshot: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- The older results-only API remains marked deprecated; avoid adding new dependencies to it: https://github.com/BoatraceOpenAPI/results/blob/gh-pages/README.md

## Decision

- Keep the term-ability + course-growth composite research-only.
- Do not tune weights against the existing six-date test set.
- Preserve ability-only as the diagnostic baseline.
- A larger forward sample and date-cluster uncertainty analysis are required before any consideration of adoption.
- Venue effects remain unproven due small cells.
- Non-lane-1 axis policy remains separately frozen; no new axis rule was introduced in this run.

## Not performed

- No new Actions workflow was launched.
- No official raw source files were re-downloaded in this run; this audit used the already committed race-level validation CSV and verified public source documentation.
- No replay video was opened or analyzed.
- No production prediction, ticket, main branch, or PR merge was changed.

## Reproduction

The calculation is reproducible from `data/racer_term_growth_forward_validation.csv`:
1. Filter dates 2026-12-09 through 2026-12-14.
2. For each date and metric, compute the within-date mean of composite minus ability-only.
3. Draw six dates with replacement for each replicate, average their date means, and repeat 20,000 times.
4. Use the 2.5th and 97.5th percentile order statistics (replicates 501 and 19,500 after sorting).

Seed: 20261225. The CSV contains no duplicate (date, venue, race) keys.
