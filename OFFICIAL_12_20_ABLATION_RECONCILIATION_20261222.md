# Official 12–20 Minute Ablation Reconciliation — 2026-12-22

## Source and scope

Read the current `main` branch files:
- `data/official_beforeinfo_ablation_history.csv`
- `data/official_beforeinfo_ablation.json`

The CSV currently contains 344 unique race keys: 343 settled and 1 unsettled. The JSON summary currently reports 315 unique ablation races and 314 settled. These counts do not reconcile. The figures below are recomputed directly from the CSV's settled rows; the JSON summary should not be treated as current until the generator is rerun and both files reconcile.

## Recomputed settled results from CSV

All four variants use the same 343 settled race rows and six distinct tickets per race.

| Variant | Hits | Hit rate | Stake | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|
| Saved baseline | 59 | 17.20% | ¥205,800 | ¥88,710 | 43.10% | -¥117,090 |
| Exhibition time only | 54 | 15.74% | ¥205,800 | ¥153,730 | **74.70%** | -¥52,070 |
| Course number only | 51 | 14.87% | ¥205,800 | ¥86,600 | 42.08% | -¥119,200 |
| Both fields | 54 | 15.74% | ¥205,800 | ¥153,730 | **74.70%** | -¥52,070 |

Exhibition-time-only and both-fields are identical in these saved picks and returns. Exhibition-only improves ROI relative to baseline in this retrospective sample, but remains substantially below break-even. It also has fewer hits than baseline. Do not interpret the result as a stable or causal benefit.

## 2026-12-22 rows only

The CSV contains 29 settled rows for Dec 22.

| Variant | Hits | Hit rate | Stake | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|
| Saved baseline | 7 | 24.14% | ¥17,400 | ¥8,430 | 48.45% | -¥8,970 |
| Exhibition time only | 6 | 20.69% | ¥17,400 | ¥25,130 | **144.43%** | +¥7,730 |
| Course number only | 5 | 17.24% | ¥17,400 | ¥12,710 | 73.05% | -¥4,690 |
| Both fields | 6 | 20.69% | ¥17,400 | ¥25,130 | **144.43%** | +¥7,730 |

Today's exhibition-only return is concentrated in the ¥16,440 winning ticket; the ¥23,820 winning payout race was not captured by any of the four variants. A single day's positive result is not evidence of persistent profitability.

## Data-integrity action

The mismatch between the CSV (344 unique rows, 343 settled) and JSON (315 unique, 314 settled) is a reproducibility/integrity issue. The next run should regenerate the JSON from the CSV and verify:
- report unique race count equals CSV unique race-key count;
- report settled count equals CSV settled-row count;
- per-variant hit counts, stake, return, and ROI match recomputation from CSV.

No model or production prediction logic was changed by this audit.
