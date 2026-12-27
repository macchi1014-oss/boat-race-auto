# Batch 293: Role-Specific Walk-Forward and Legacy-Backup Hybrid Audit

Date: 2026-12-27

## Executive summary

A strict expanding-window walk-forward replay of role-specific positional weighting shows a repeatable hit-rate point improvement over the baseline across 1,876 out-of-sample races on 30 dates. The per-date policy is selected using prior calendar dates only. The hit-rate improvement is supported by a date-cluster bootstrap interval that excludes zero, while the ROI interval still includes zero and both strategies remain unprofitable.

A second, post-hoc reconstruction applies the Batch 292 legacy-backup-preserving hybrid rule across those same 30 walk-forward dates. It gives a smaller hit-rate gain than the full role-specific six-ticket set, but improves the ROI point estimate and retains more of the baseline's high-payout outcomes. Because the hybrid construction rule was devised after reviewing a later holdout, its 30-date replay is exploratory, not independent confirmation.

No production logic or live picks were changed.

## Part A — Role-specific expanding-window walk-forward

### Protocol

Source: `data/second_gen_role_specific_walkforward.json` and `data/second_gen_role_specific_walkforward.csv`.

- 2,344 paired historical races across 33 dates.
- 30 whole-date out-of-sample folds, 1,876 races.
- Minimum training window: 3 prior dates and 100 prior races.
- For each target date, choose positional weights using only earlier dates; the target date's results are not used in selection.
- Selection rule: prior-date hit rate, then ROI, then second/third-position coverage.
- The selected policy is frozen for the entire target date.
- Same six-ticket count and ¥600 simulated stake per race for candidate and baseline.

### Results

| Policy | Out-of-sample races | Hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 1,876 | 352 | 18.76% | ¥661,140 | 58.74% | -¥464,460 |
| Date-wise role-specific selection | 1,876 | 414 | **22.07%** | ¥741,200 | **65.85%** | -¥384,400 |

Paired change:
- +62 hits (+3.30 percentage points)
- +¥80,060 return (+7.11 ROI percentage points)
- Candidate-only hits: 124; baseline-only hits: 62.

### Date-cluster bootstrap

30,000 paired bootstrap resamples, sampling the 30 out-of-sample dates with replacement:
- Hit-rate delta: +3.30 pp; 95% interval **[+1.94, +4.62] pp**.
- ROI delta: +7.11 pp; 95% interval **[-2.42, +16.63] pp**.

The hit-rate improvement is more convincing than the ROI improvement. ROI uncertainty still includes no improvement.

### Temporal consistency

| Segment | Races | Baseline hit rate | Candidate hit rate | Hit delta | Baseline ROI | Candidate ROI |
|---|---:|---:|---:|---:|---:|---:|
| First 15 out-of-sample dates | 1,139 | 18.96% | 21.51% | +2.55 pp | 62.03% | 66.50% |
| Last 15 out-of-sample dates | 737 | 18.45% | 22.93% | +4.48 pp | 53.65% | 64.85% |

The hit-rate gain is positive in both halves. The policy selector chose `0.5|0.5|1.0` on 26 of 30 dates; the remaining four dates used three other nearby configurations. This suggests the selection process usually returns to the same positional weighting rather than changing erratically.

### Interpretation

This is meaningful evidence that position-specific racer-course profiles can improve six-ticket hit rate when weights are selected only from prior dates. It is not evidence of profitability: the walk-forward ROI is 65.85%, still below break-even, and the ROI confidence interval crosses zero. The repeated grid search and limited date count also leave residual model-selection risk.

## Part B — Post-hoc hybrid replay preserving baseline backup priority

### Construction

This exploratory replay uses the selected role-specific policy for each walk-forward date, then:
1. Takes the first three (highest-ranked) role-specific tickets.
2. Adds the baseline's three backup tickets in their original order, skipping duplicates.
3. Fills remaining slots with unused baseline main tickets.
4. If needed, fills remaining slots with the role-specific tickets ranked fourth through sixth.
5. Requires exactly six unique tickets.

The construction rule was devised after reviewing the 2026-12-18 to 2026-12-27 holdout. Applying it to all 30 dates is a retrospective robustness check, not a fresh independent holdout. The per-date positional weights themselves remain selected only from prior dates.

### Results on the same 1,876 races

| Portfolio | Hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Baseline | 352 | 18.76% | ¥661,140 | 58.74% | -¥464,460 |
| Role-specific six tickets | 414 | 22.07% | ¥741,200 | 65.85% | -¥384,400 |
| Hybrid with legacy backup priority | 362 | 19.30% | ¥696,220 | 61.85% | -¥429,380 |

Hybrid vs baseline:
- +10 hits (+0.53 pp)
- +¥35,080 return (+3.12 ROI pp)
- Candidate-only hits: 43; baseline-only hits: 33.

Date-cluster bootstrap, 30,000 resamples:
- Hit-rate delta: +0.53 pp; 95% interval **[-0.48, +1.58] pp**.
- ROI delta: +3.12 pp; 95% interval **[-2.49, +9.62] pp**.

Both intervals include zero. The hybrid's point estimates are positive but not statistically decisive.

### Longshot preservation diagnostic

Using actual settled payout only to label outcome groups (never as a prediction input):

| Actual payout group | Races | Baseline hits | Hybrid hits | Baseline ROI | Hybrid ROI |
|---|---:|---:|---:|---:|---:|
| Under ¥10,000 | 1,577 | 343 | 352 | 56.95% | 59.46% |
| ¥10,000 or more | 299 | 9 | 10 | 68.18% | 74.50% |

The hybrid retains the baseline's backup-ticket priority and, in this retrospective sample, captures one additional ¥10,000+ outcome. This is a small subgroup difference, not proof of a durable longshot edge.

## Decision

- **Role-specific six-ticket ranking:** continue as a priority hit-rate research candidate. Its 30-date walk-forward hit-rate improvement is the strongest result in this batch. Do not adopt yet because ROI remains below 100% and its ROI interval includes zero.
- **Legacy-backup hybrid:** keep as a separate exploratory candidate. It offers a more conservative trade-off between hit rate and longshot retention, but its bootstrap intervals include zero and its construction was post-hoc.
- **No production changes.** Keep both candidates separate from the live 3-main + 3-backup output until a prospective test confirms behavior.

## Next validation

Freeze two distinct prospective policies:
1. Role-specific six-ticket ranking with the date-wise prior-only selector.
2. The hybrid top-three plus legacy-backup-priority portfolio, with its exact duplicate-fill order frozen.

Capture both before each race deadline, append-only, and compare them with the baseline on identical settled races. Do not retune the weights or fill order during the prospective period. Report six-ticket hit rate, ROI, high-payout subgroup outcomes, daily stability, and date-cluster uncertainty. Require at least 20 new race dates before an adoption review.

No production prediction logic, ticket budget, or staking policy was changed.
