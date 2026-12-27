# Batch 292: Role-Specific Ranking with Legacy Backup Preservation — Exploratory Holdout Replay

Date: 2026-12-27

## Purpose

The role-specific positional-weight experiment improved hit rate on its training-selected holdout, but its six-ticket portfolio was built entirely from the fixed top-four pool. A first review also showed weaker capture of payouts at or above ¥10,000. Because the project explicitly values retaining some longshot upside, this audit tests a simple hybrid portfolio that keeps the role-specific candidate's three highest-ranked tickets while prioritizing the baseline's three backup tickets.

This is a post-hoc exploratory construction, not a pre-registered holdout test. The 2026-12-18 to 2026-12-27 holdout has already been examined in the preceding analysis. Results are hypothesis-generating only and must not be treated as independent confirmation.

## Data and freeze

- Source role-specific experiment: `data/second_gen_role_specific_shadow.csv`.
- Source baseline tickets/results: `data/second_gen_backtest.csv`, model=`baseline`.
- Selected role-specific weights were chosen on earlier training dates only: `w1=0.5, w2=0.5, w3=1.0`.
- Holdout: 461 same-race paired races across 10 dates, 2026-12-18 through 2026-12-27.
- No same-day results are used to form tickets. Winning combinations and payouts are used only to score completed races.
- Six distinct tickets per race, ¥100 each (¥600 stake).
- No production files or live prediction logic changed.

## Hybrid ticket construction

For each race:
1. Take the first three tickets from the frozen role-specific six-ticket ranking (highest three by its positional score).
2. Append the baseline's three backup tickets in their existing order, skipping any ticket already selected.
3. If fewer than six unique tickets remain, fill from unused baseline main tickets in their existing order.
4. If still short, fill from the remaining role-specific tickets in their existing order.
5. Require exactly six unique tickets. All 461 holdout races passed this check.

This preserves legacy backup choices where they do not duplicate the new top-three role-specific choices, while filling overlaps without increasing the six-ticket budget.

## Paired holdout results

| Portfolio | Hits / races | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Baseline main 3 + backup 3 | 85 / 461 | 18.44% | ¥157,550 | 56.96% | -¥119,050 |
| Role-specific six tickets | 101 / 461 | 21.91% | ¥157,590 | 56.97% | -¥119,010 |
| **Hybrid: role-specific top 3 + legacy backup priority** | **91 / 461** | **19.74%** | **¥175,540** | **63.46%** | **-¥101,060** |

Hybrid vs baseline:
- Candidate-only hits: 11
- Baseline-only hits: 5
- Both hit: 80
- Neither hit: 365
- Net +6 hits (+1.30 percentage points)
- Return +¥17,990; ROI +6.50 percentage points

The hybrid deliberately gives up some of the role-only candidate's hit-rate point estimate, while recovering more of the baseline's return profile. It remains well below break-even ROI.

## Date-cluster uncertainty

A paired bootstrap resampled the 10 holdout dates with replacement (20,000 resamples):
- Hit-rate delta: +1.30 pp; 95% interval **[-0.23, +3.75] pp**
- ROI delta: +6.50 pp; 95% interval **[-3.60, +22.60] pp**

Both intervals include zero. With only 10 date clusters, uncertainty is substantial.

## Temporal stability diagnostic

The split at 2026-12-23 is post-hoc and descriptive only.

| Segment | Races | Baseline hits | Hybrid hits | Hit delta | Baseline ROI | Hybrid ROI |
|---|---:|---:|---:|---:|---:|---:|
| 2026-12-18 to 2026-12-22 | 235 | 44 | 46 | +2 (+0.85 pp) | 51.74% | 53.95% |
| 2026-12-23 to 2026-12-27 | 226 | 41 | 45 | +4 (+1.77 pp) | 62.38% | 73.36% |

The point estimate is positive in both halves, but neither segment is a separate untouched validation sample.

## Longshot / payout preservation check

Payout categories are assigned from the settled result only for retrospective evaluation; they are not model inputs.

| Actual payout group | Races | Baseline hits | Hybrid hits | Baseline return | Hybrid return |
|---|---:|---:|---:|---:|---:|
| Under ¥10,000 | 386 | 83 | 88 | ¥122,760 | ¥128,510 |
| ¥10,000 or more | 75 | 2 | 3 | ¥34,790 | ¥47,030 |

The hybrid's high-payout subset has only 75 races and 3 hits, so this is not evidence of a durable longshot edge. It does show that, in this particular replay, preserving baseline backup priority did not sacrifice the high-payout hits seen by the baseline; it captured one additional such hit.

## Decision

**HOLD — advance only to a frozen prospective shadow. Do not adopt in production.**

Why this is worth a prospective test:
- The hybrid improves hit-rate and ROI point estimates over the baseline in this already-examined holdout.
- It preserves the baseline backup choices unless they duplicate a higher-ranked role-specific ticket.
- Its point estimates are more balanced than the role-only six-ticket result for the user's hit-rate plus longshot-upside objective.

Why it is not yet evidence of a production edge:
- This portfolio construction was designed after inspecting the holdout, so the same holdout cannot be reused as independent confirmation.
- Date-cluster confidence intervals include zero.
- ROI remains 63.46%, materially below 100%.
- The high-payout subgroup has only 75 races and three candidate hits.
- The role-specific source experiment and all preceding shadow candidates have been examined across multiple hypotheses; no multiple-testing adjustment is applied.

## Next test

Freeze this exact hybrid construction and weights as a separate research-only prospective policy. Capture only pre-deadline predictions, append them without revision, and compare against the baseline on identical settled race keys. Report main/backup composition, six-ticket hits, payout bands, hit rate, ROI, and date-cluster uncertainty. Do not tune weights or alter the fill order using prospective outcomes. Require a predeclared minimum of at least 20 new race dates before considering an adoption review.

No production changes are authorized by this report.
