# Batch 223 — Official preview 12–20 minute timing segmentation

Date: 2026-12-27 (JST)
Scope: research-only analysis of main-branch `data/official_beforeinfo_12_20_shadow_history.csv` (440 paired races, 2026-12-08 through 2026-12-26). No production files or live prediction logic changed.

## Headline

The 15–20 minute subset looks better in the pooled sample, but the result is not stable enough to adopt. The pooled ROI advantage is dominated by a handful of large payouts and appears mainly in the later chronological half.

## Paired results by snapshot timing

All rows use six distinct tickets / ¥600 hypothetical stake per race.

| Window | Races | Baseline hit | Refreshed hit | Baseline ROI | Refreshed ROI | ROI delta |
|---|---:|---:|---:|---:|---:|---:|
| 15–20 min | 199 | 21.1% | 21.6% | 57.5% | 107.9% | +50.5 pp |
| 12–15 min | 241 | 14.5% | 12.0% | 36.2% | 43.7% | +7.5 pp |

## Chronological stability check

| Window | Period | Races | Baseline ROI | Refreshed ROI | Refreshed hit |
|---|---|---:|---:|---:|---:|
| 15–20 min | Dec 8–17 | 96 | 49.4% | 40.0% | 18.8% |
| 15–20 min | Dec 18–26 | 103 | 65.0% | 171.3% | 24.3% |
| 12–15 min | Dec 8–17 | 107 | 27.9% | 19.6% | 9.3% |
| 12–15 min | Dec 18–26 | 134 | 42.8% | 62.8% | 14.2% |

The 15–20 minute refreshed ROI was below baseline in Dec 8–17, then unusually high in Dec 18–26. This is not a consistent forward edge. Hit-rate movement is small (+0.5 pp pooled for 15–20) and negative for 12–15.

## Payout concentration

For the 15–20 minute subset:
- Refreshed tickets hit 43 of 199 races.
- Total returned amount: ¥128,890.
- The five largest returns account for 61.8% of all returned yen; the ten largest account for 74.1%.
- Removing only the five largest payouts leaves approximately ¥49,140 returned on ¥119,400 stake (about 41.2% ROI).

Therefore the pooled 107.9% ROI is highly payout-concentrated, not evidence of a robust hit-rate improvement.

## Decision

**HOLD — do not deploy the 15–20 minute refresh as a general model change.** Keep it as a research candidate. Continue collecting forward-only paired samples, report hit rate and ROI separately, and require the effect to persist across chronological blocks and venues. A next experiment may test whether refreshing only selected backup slots preserves the baseline's hit rate while retaining the upside, but it must be compared on identical races and remain shadow-only.

## Data availability note

The successful research-branch import/capture pipeline run (Actions run `52007620946`) validated 192 full 24-candidate rankings, but the same-day 2026-12-27 official snapshot audit was still zero at that run. This Batch 223 timing analysis uses the existing settled Dec 8–26 shadow history, not the early Dec 27 card-time predictions.

No claim of positive long-run profitability is made.
