# Batch 300 — Official 12–20 minute snapshot refresh: payout concentration audit

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only replay; no production model or live ticket changes.

## Frozen test and data
Source artifacts:
- `data/official_beforeinfo_12_20_shadow.json`
- `data/official_beforeinfo_12_20_shadow_history.csv`
- `data/snapshot_quality_report.json`
- `data/race_snapshot_capture_diagnostics.json`

The 12–20 minute test began 2026-12-08 and uses the first complete official pre-race snapshot captured after the saved prediction, with 12–20 minutes remaining. The official snapshot supplies course and exhibition time to the existing scorer; exhibition ST is a completeness gate, not a model feature. Results are used only after the shadow prediction.

History contains 315 unique race events across 14 dates; 314 have settled outcomes.

## Aggregate paired result

| Policy | Settled races | Hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|
| Saved baseline | 314 | 52 | 16.56% | ¥80,280 | 42.61% | -¥108,120 |
| 12–20 minute snapshot refresh | 314 | 48 | 15.29% | ¥128,600 | 68.26% | -¥59,800 |

The refresh has four fewer hits (-1.27 percentage points) but ¥48,320 more gross return (+25.65 ROI points). Tickets changed in 284/314 races (90.4%); the main axis changed in 103 races. Median snapshot delay after the saved prediction was 3.08 minutes; the 90th percentile was 7.52 minutes.

## Payout concentration test

The two largest refresh-only returns are:
- 2026-12-21, venue 6 R10, 6-2-4: ¥38,700.
- 2026-12-18, venue 13 R6, 4-6-1: ¥21,410.

Together these two races contribute ¥60,110 to the refresh return advantage. Removing just these two races from both policies gives:

| Policy | Races | Hits | Hit rate | ROI |
|---|---:|---:|---:|---:|
| Baseline, excluding the two races | 312 | 52 | 16.67% | 42.88% |
| Refresh, excluding the two races | 312 | 46 | 14.74% | 36.59% |

The apparent aggregate ROI advantage reverses. Removing the full dates Dec 18 and Dec 21 is also unfavorable to the refresh: baseline ROI 43.39%, refresh ROI 34.58%, with seven fewer refresh hits over the remaining 257 races.

The refresh ROI improvement is therefore not broad-based; it is dominated by two longshot outcomes. It does not support a general hit-rate or stable ROI improvement.

## Snapshot availability diagnosis

The lightweight `today.json` capture's `preview.racers` fields for course number, start timing, and exhibition time were all null in the inspected near-deadline sample (0/864 values in the diagnostic). This feed is useful for program fields but should not be treated as a source of usable course/ST/exhibition measurements in the 60–120 minute window.

The separate official before-information snapshot history has materially better late coverage. In the broader snapshot quality audit, course number / start timing / exhibition time coverage rises to approximately 57.19% / 56.76% / 53.47% in the 10–15 minute bucket and 79.71% / 79.59% / 78.50% in the 5–10 minute bucket. This supports using official snapshots as late data-quality inputs, not assuming early preview fields are populated.

## Decision

**HOLD — do not adopt the 12–20 minute refresh as a prediction improvement.**

The higher aggregate ROI is caused by two exceptional payouts and disappears when those two races are removed. Hit rate is lower both overall and in the trimmed sample. All strategies remain loss-making, and the replay is not a prospective live wagering test.

Keep the 12–20 minute refresh as a data-timing and payout-concentration research case only. Do not add official exhibition/course values to production scoring based on this result. Any new feature test must be separately frozen and evaluated on untouched future dates, with hit rate, ROI, payout concentration, and daily stability reported together.
