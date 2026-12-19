# Fixed-axis top-six pair evaluation — 2026-12-20

## Scope and method
- Research-only retrospective replay; no live prediction logic, stakes, or ticket selection were changed.
- Candidate policy: keep the first-place axis from the saved baseline main ticket, then take pair ranks 1–6 from `data/fixed_axis_pair_candidates.csv`.
- Baseline policy: saved `baseline_main_candidates` plus `baseline_backup_candidates` (six tickets per race).
- Compare the same 252 settled events with ¥100 per ticket (¥600 per event). One of 253 exported events had no settled result/payout and was excluded.
- Candidate generation did not use the winning combination or payout. However, this is still a retrospective cohort already used in prior shadow analysis, not an independent forward validation.

## Results
| Policy | Hits | Hit rate | Stake | Return | ROI |
|---|---:|---:|---:|---:|---:|
| Fixed baseline axis + top 6 conditional pairs | 39/252 | 15.48% | ¥151,200 | ¥81,570 | 53.95% |
| Saved baseline main 3 + backup 3 | 39/252 | 15.48% | ¥151,200 | ¥55,000 | 36.38% |

- Same total hit count; no hit-rate improvement.
- Candidate-only hits: 25 events, ¥63,610 return.
- Baseline-only hits: 25 events, ¥37,040 return.
- Both policies hit: 14 events; neither hit: 188 events.
- Return difference: +¥26,570 for the candidate policy.
- The largest candidate-only payout was ¥20,010. Excluding that one payout, candidate return is ¥61,560 and ROI 40.71%, still above the baseline's 36.38%, but the edge becomes much smaller.
- Capping each winning payout at ¥10,000 gives candidate return ¥71,560 (ROI 47.33%) vs baseline ¥55,000 (ROI 36.38%).

## Time stability check (descriptive only)
| Dates | Events | Candidate hits | Baseline hits | Candidate return | Baseline return |
|---|---:|---:|---:|---:|---:|
| 12/08–12/13 | 118 | 23 | 20 | ¥51,890 | ¥30,260 |
| 12/14–12/19 | 134 | 16 | 19 | ¥29,680 | ¥24,740 |

The later segment has fewer candidate hits than baseline (16 vs 19), despite higher return. This reinforces that the apparent ROI advantage is payout-sensitive and not a stable hit-rate gain.

## Decision
**Do not deploy.** This is a useful signal that the fixed-axis pair ranking may rearrange the second/third-place coverage differently, but it has not improved hit rate and the result remains retrospective. Keep the live policy unchanged.

## Next validation
Freeze this exact top-six policy without tuning and collect a genuinely forward cohort. Evaluate only after at least 300 settled races across at least 15 dates, with the same ¥100-per-ticket accounting and a contemporaneous six-ticket baseline. Report hit rate, ROI, payout concentration, and results by date. Do not change the ranking weights or choose a different pair count during the lock.
