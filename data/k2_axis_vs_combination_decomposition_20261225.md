# k=2 axis / combination decomposition — 2026-12-25

## Scope
- Source: main branch `data/predictions.csv` + `data/race_results.csv`.
- Exact join on date, stadium_number, race_number.
- Window: 2026-12-18 through 2026-12-24; paired rows with stored baseline tickets: 1,034.
- All portfolios contain three fixed current-selected main tickets and three distinct backups.
- k=2 backup construction exactly follows `backup_blend_live_shadow.py::blend_backup`: add first two baseline backups, then first one selected backup, then deterministic fill.
- Gross ROI uses ¥600/race and excludes returned-lane refunds.

## Paired result
| Policy | Hit races | Hit rate | Gross return | Gross ROI | Profit | >=¥10,000 hit races |
|---|---:|---:|---:|---:|---:|---:|
| Current selected | 323 | 31.24% | ¥410,580 | 66.18% | -¥209,820 | 1 |
| k=2 baseline-backup blend | 310 | 29.98% | ¥466,040 | 75.12% | -¥154,360 | 6 |

k=2 has 13 fewer hit races, but returns ¥55,460 more and improves gross ROI by 8.94 percentage points. Both policies remain materially loss-making.

## Axis versus ordering
- Winning first-place lane appeared as an axis in current-selected tickets in 882/1,034 races (85.3%); k=2: 852/1,034 (82.4%). k=2 reduces first-axis coverage by 30 races.
- Paired outcomes: both hit 287 races; current-only 36; k=2-only 23; neither 688.
- Among the 23 k=2-only hits, the current portfolio already contained the winning first-place lane as an axis in 19 (82.6%); only 4 were genuinely rescued by adding a previously absent first-place axis.
- Therefore most k=2-only recoveries in this sample came from changing the 2nd/3rd-place ordering/combinations under an already-covered first-place lane, not from broadening first-axis coverage.

## High-payout cases
- k=2 hit 6 races with payout >=¥10,000; current selected hit 1.
- The six k=2-only high-payout hits were:
  - 2026-12-18 venue 13 R6: 4-6-1, ¥21,410
  - 2026-12-18 venue 13 R8: 3-6-5, ¥12,280
  - 2026-12-18 venue 24 R4: 2-3-1, ¥10,150
  - 2026-12-19 venue 17 R2: 2-6-1, ¥15,700
  - 2026-12-21 venue 6 R10: 6-2-4, ¥38,700
  - 2026-12-23 venue 15 R6: 1-5-4, ¥17,580
- In five of these six cases, current-selected tickets already included the winning first-place lane as an axis. The Dec 21 venue 6 R10 case was the only one where k=2 also newly added the winning axis.
- Current selected had one high-payout hit that k=2 missed: 2026-12-22 venue 21 R9, 5-1-4, ¥16,440.

## Decision
- The useful research lead is not simply "add more first-place axes." It is to improve the ranking of 2nd/3rd-place combinations conditional on a first-place lane already being represented.
- This is a retrospective seven-day sample; payout concentration is high, refund treatment is absent, and both portfolios are loss-making.
- Research only. Do not adopt k=2 or change production. Next test should freeze the main three and first-axis coverage, compare second/third ordering alternatives on untouched future dates, and measure exact hits, high-payout recall, return, ROI, refunds, and drawdown together.
