# Batch 291 — corrected timestamp-gated preview-course replay

## Status and correction
- Corrected script commit: 52f92266faba2fe7997f62b268408a3454ce57e7
- Workflow run: 52120349140
- Artifact: preview-course-replay-output, ID 17980114648
- The prior Batch 290 34-race readout is invalid and superseded. It arose because predictions were grouped by policy alone inside each date, overwriting all but one race per date.
- The grouping now uses the full race key (date, stadium, race number), then pairs the four policies.
- Artifact CSV has 10,040 rows = 2,510 races × 4 policies. All four policies have exactly the same 2,510 race keys.
- Research-only; live predictions and production scoring remain unchanged.

## Method and cohort
- Four policies: baseline, snapshot-course raw ST, timestamp-gated preview-course raw ST, timestamp-gated preview-course k=5 ST.
- 2,510 paired races across 34 calendar dates.
- 2,456 races have payout records and are used for ROI; 54 have no payout record.
- Hit rate denominator is all 2,510 predicted races, including the 54 races without payout records; ROI uses the 2,456 settled races.
- Six tickets × ¥100 per race; stake on settled cohort = ¥1,473,600.
- Prior-date-only features; same-day results excluded.
- Preview course accepted only for valid course 1–6 with capture timestamp and positive minutes before deadline; no lane fallback.
- Current race results used only for evaluation.

## Results
| Policy | Hits / 2,510 | Hit rate | Feature active | Return | ROI on 2,456 settled |
|---|---:|---:|---:|---:|---:|
| Baseline | 469 | 18.69% | — | ¥1,106,420 | 75.08% |
| Snapshot-course raw ST | 483 | 19.24% | 932 races | ¥1,144,290 | 77.65% |
| Preview-course gated raw ST | 499 | 19.88% | 1,463 races | ¥1,186,040 | 80.49% |
| Preview-course gated k=5 | 471 | 18.76% | 2,162 races | ¥982,320 | 66.66% |

## Paired hit comparison vs baseline (all 2,510 races)
| Policy | Candidate-only hits | Baseline-only hits | Both | Neither | Net hit difference |
|---|---:|---:|---:|---:|---:|
| Snapshot-course raw ST | 42 | 28 | 441 | 1,999 | +14 |
| Preview-course gated raw ST | 70 | 40 | 429 | 1,971 | +30 |
| Preview-course gated k=5 | 83 | 81 | 388 | 1,958 | +2 |

## ROI differences vs baseline
- Snapshot-course raw ST: +¥37,870 return, +2.57 ROI points.
- Preview-course gated raw ST: +¥79,620 return, +5.40 ROI points.
- Preview-course gated k=5: -¥124,100 return, -8.42 ROI points.

## Date-cluster bootstrap
20,000 paired bootstrap resamples of 34 calendar-date clusters:
- Snapshot-course raw ST vs baseline: hit-rate delta 95% interval -0.13 to +1.35 percentage points; ROI delta -4.00 to +12.34 points.
- Preview-course gated raw ST vs baseline: hit-rate delta +0.32 to +2.16 points; ROI delta -1.95 to +15.46 points.
- Preview-course gated k=5 vs baseline: hit-rate delta -0.75 to +0.90 points; ROI delta -21.99 to +2.14 points.
- Hit-rate bootstrap uses all 2,510 prediction races; ROI bootstrap uses the 2,456 settled races and paired payout differences.

## Interpretation and decision
- Corrected preview-course raw ST is the strongest point estimate: +30 net hits, +1.19 percentage points in hit rate, +¥79,620 return, and +5.40 ROI points vs baseline.
- Its date-cluster hit-rate interval is above zero, but the ROI interval still includes zero. This is encouraging evidence for further testing, not proof of a durable ROI improvement.
- Snapshot-course raw ST has a smaller positive point estimate with intervals spanning zero.
- k=5 is rejected for now: lower ROI than baseline and almost no net hit-rate gain.
- All four policies remain below 100% ROI.
- Decision: HOLD production; retain preview-course gated raw ST as a research/forward-shadow candidate only. No production scoring, weights, ticket count, or stake changes.
- Next: run genuinely prospective shadow with frozen timestamp gates and compare the same race keys; monitor hit rate, ROI, candidate-only wins, and date-cluster uncertainty. Do not select by this retrospective cohort alone.
