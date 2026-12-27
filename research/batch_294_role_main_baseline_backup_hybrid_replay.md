# Batch 294: Role-specific main + baseline backup hybrid replay

## Status
Research-only retrospective candidate. No production prediction logic, weights, ticket count, stake, or live workflow changed. The Dec 18–27 period is exploratory here: this hybrid was formulated after inspecting results on that same period, so it is not an untouched confirmatory holdout. Do not treat its apparent improvement as proof of a durable edge.

## Frozen candidate definition for this replay
- Use the frozen role-specific configuration selected on the earlier training period: `w1=0.5, w2=0.5, w3=1.0`.
- Keep its first three ranked tickets as the candidate main three.
- Add the baseline's original backup tickets (positions 4–6).
- Remove duplicates; if fewer than six remain, fill from the remaining role-specific ranked tickets first, then remaining baseline tickets, preserving order.
- Enforce exactly six unique tickets per race.
- Baseline is the original three main + three backup tickets.
- Stake is six × ¥100 per race.
- Same race cohort and actual result/payout for both policies.

## Cohort and result
- Paired races: 2,344 total; training dates before 2026-12-18: 1,883; exploratory period 2026-12-18 through 2026-12-27: 461 races across 10 dates.
- Training-period descriptive result:
  - Baseline: 356/1,883 hits (18.91%), return ¥870,510, ROI 77.05%.
  - Hybrid: 368/1,883 hits (19.54%), return ¥931,790, ROI 82.47%.
- Exploratory Dec 18–27:
  | Policy | Hits | Hit rate | Return | ROI | Profit |
  |---|---:|---:|---:|---:|---:|
  | Baseline | 85/461 | 18.44% | ¥157,550 | 56.96% | -¥119,050 |
  | Hybrid | 95/461 | 20.61% | ¥180,280 | 65.18% | -¥96,320 |
- Paired outcomes: hybrid-only hits 16; baseline-only hits 6; both hit 79; neither hit 360. Net +10 hit races and +¥22,730 return.
- Date-cluster bootstrap, 20,000 resamples over 10 dates: hit-rate delta 95% interval +0.44 to +4.49 percentage points; ROI delta 95% interval -0.84 to +23.59 percentage points. Small number of date clusters and post-hoc candidate design make these intervals exploratory only.

## Payout-band decomposition (exploratory period)
| Actual winning payout | Races | Baseline hits | Hybrid hits | Baseline return | Hybrid return |
|---|---:|---:|---:|---:|---:|
| ¥10,000 or more | 75 | 2 | 3 | ¥34,790 | ¥47,030 |
| Under ¥10,000 | 386 | 83 | 92 | ¥122,760 | ¥133,250 |

The hybrid recovered one additional high-payout race relative to baseline in this period, while also adding nine hits below ¥10,000. It still had ROI only 65.18%, far below break-even. This does not establish longshot preservation over future races.

## Decision
**Promising research candidate; not adopted.** This simple hybrid gives a better balance than the pure role-specific six-ticket policy in this retrospective slice: it restores the baseline backup three while retaining the role-specific main three. However, because the candidate definition followed inspection of the Dec 18–27 results, the period is not independent validation. Freeze this exact definition and run a prospective shadow over future dates before comparing adoption. Keep the pure role-specific and baseline policies as controls. Require sufficient new dates, paired hit-rate/ROI reporting, and payout-band decomposition; no production change until prospective results justify it.

## Reproducibility notes
Source data on main:
- `data/second_gen_role_specific_shadow.csv`, configuration `0.5|0.5|1.0`.
- `data/second_gen_backtest.csv`, rows with `model=baseline`.
The selected role-specific configuration had been selected using training dates only. The hybrid composition itself was newly specified for this retrospective analysis and must be treated as post-hoc.
