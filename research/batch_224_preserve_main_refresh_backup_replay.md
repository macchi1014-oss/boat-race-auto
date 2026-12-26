# Batch 224 — Preserve-main / refresh-backup replay

Date: 2026-12-27 (JST)
Source: main branch `data/official_beforeinfo_12_20_shadow_history.csv`, 440 settled paired races (Dec 8–26).
Research branch only. No production code or live prediction logic changed.

## Policy replay

Policy under test: retain the three baseline main tickets unchanged; fill the three backup slots from the official-snapshot refreshed backup list in source order, excluding overlap with the retained main tickets; if fewer than three distinct refreshed backups remain, fill from baseline backups in source order. Exactly six distinct tickets, ¥100 each, ¥600 per race.

This isolates backup refresh while preserving the baseline main axis and main tickets.

## Results

| Cohort | Policy | Hit rate | ROI | Profit |
|---|---|---:|---:|---:|
| 15–20 min, n=199 | Baseline six | 21.11% | 57.46% | -¥50,790 |
| 15–20 min, n=199 | Full refresh six | 21.61% | 107.95% | +¥9,490 |
| 15–20 min, n=199 | **Baseline main + refreshed backup** | **21.61%** | **100.56%** | **+¥670** |
| 12–15 min, n=241 | Baseline six | 14.52% | 36.17% | -¥92,300 |
| 12–15 min, n=241 | Baseline main + refreshed backup | 12.86% | 42.63% | -¥82,950 |
| All windows, n=440 | Baseline six | 17.50% | 45.80% | -¥143,090 |
| All windows, n=440 | Baseline main + refreshed backup | 16.82% | 68.83% | -¥82,280 |

For the 15–20 minute cohort, the hybrid backup policy recorded 43 hits: 21 from the retained baseline main tickets and 22 from the refreshed backup set. Backup changes occurred in 183 of 199 races.

## Chronological split — 15–20 minutes only

| Period | n | Baseline hit / ROI | Hybrid hit / ROI | Hybrid profit |
|---|---:|---:|---:|---:|
| Dec 8–17 | 96 | 18.75% / 49.39% | 19.79% / 44.44% | -¥32,000 |
| Dec 18–26 | 103 | 23.30% / 64.98% | 23.30% / 152.86% | +¥32,670 |

The hybrid hit rate is slightly higher in the first block but unchanged in the second. ROI lift is concentrated in the later block, so this is not a stable chronological confirmation.

## Payout concentration

For the 15–20 minute hybrid backup policy:
- 43/199 races hit; total returned: ¥120,070.
- Top five winning payouts contribute 57.0% of returned yen; top ten contribute 70.2%.
- Removing only the five largest payouts leaves approximately 43.3% ROI.

The nominal 100.56% ROI is therefore not robust to payout concentration.

## Decision

**HOLD — not ready for adoption.** This is a promising structural observation: keeping the baseline main tickets while refreshing only backup slots preserved the pooled hit rate of the full-refresh strategy and retained most of its pooled ROI. But the chronological split and payout concentration show that the apparent positive return is fragile.

Keep the policy as a shadow candidate only. The next required evidence is a genuinely forward-only sample with complete official snapshots captured 15–20 minutes before deadline, evaluated on the same race keys against the untouched baseline. Require at least another independent block and venue-spread stability before considering deployment. Do not infer a general 15–20 minute timing rule from this replay.

No actual betting is represented. No profitability claim is made.
