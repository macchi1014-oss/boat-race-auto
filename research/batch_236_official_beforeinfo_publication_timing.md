# Batch 236: Official beforeinfo publication timing and capture-window efficiency

## Objective
Determine whether the 2026-12-27 early-window empty preview diagnostic indicates a parser regression, and whether the current 120-minute polling window is justified by historical capture timing.

## Sources and frozen audit
Read-only audit of `main:data/official_beforeinfo_asof_audit.json` (generated 2026-12-26T22:19:34Z / 2026-12-27 07:19:34 JST), plus the current official capture diagnostic. No source files or production workflows were changed.

## Findings

### 1. The current empty page is consistent with pre-publication timing, not a demonstrated parser regression
At 07:18 JST, four races were within the configured 120-minute window, with 76.56–114.56 minutes remaining. The official page and its exhibition/start tables loaded, but the relevant table cells and start-time selectors were empty. No snapshot rows were saved.

The same parser's historical probe for 2026-12-03 / venue 19 / race 12 succeeded with six exhibition times, six course assignments, and six start timings (HTTP 200). Existing parser unit tests also cover both short and long DOM layouts. This does not prove the parser can never regress, but the current diagnostic's blank cells are evidence of fields not yet being published at that capture time, rather than a confirmed selector failure.

### 2. Historical data shows complete information usually appears much closer to deadline
The frozen audit covers 3,468 races across 23 dates (Dec 4–26):
- 21,302 official snapshot rows across 3,468 unique races.
- 3,326 races had a complete six-boat exhibition-time and start-timing snapshot: 95.9% of matched races.
- First complete snapshot timing: mean 11.13 minutes before deadline; median 11.09; observed range 0.01–31.97 minutes before deadline.
- Mean repeat interval between stored snapshots: 11.50 minutes; median 12.18 minutes.

### 3. Prediction-time alignment is material
- 2,738 races had at least one snapshot at or before the saved prediction time.
- 730 races had only post-prediction snapshots; these must not be fed into the original prediction.
- 1,011 races had a complete NORMAL snapshot after the saved prediction.
- First complete post-prediction snapshot arrived a mean 2.93 minutes after the saved prediction (median 2.97), with a mean 5.71 minutes remaining before deadline (median 5.37).

The late-arriving snapshot can support a separate shadow refresh only when timestamp order is explicit. It must never be backfilled into the earlier saved prediction.

### 4. Existing baseline results on the settled complete subset are not evidence of model improvement
On 713 settled races in the complete-snapshot subset, the saved six-ticket baseline recorded 24.54% hit rate and 67.57% ROI (600 yen assumed stake per race). This is a selected subset and remains below break-even. It is not a comparison against a new policy and is not a deployment result.

## Capture-window recommendation (research finding only)
The current 120-minute window is substantially wider than the observed first-complete timing distribution. A 40-minute research capture window would cover the historical maximum of 31.97 minutes with a small buffer, while avoiding most early empty-page requests. However, this is a historical coverage observation, not proof of future coverage. Keep the production 120-minute setting unchanged until a prospective 40-minute shadow run is compared against the existing collector for several days and all venues.

## Decision
- Current empty DOM at 76–114 minutes: classify as not-yet-published preview fields; do not change parser based on this event alone.
- Historical official parser / capture pipeline: demonstrated useful coverage, but keep monitoring.
- 40-minute window: candidate for a research-only prospective test; NOT approved for production.
- Probability-retention experiment: still WAIT for settled rows with full 120-way probabilities.
- Production adoption: HOLD. No production code, schedule, or workflow changed.

## Next validation
1. Keep the current 120-minute source capture unchanged while measuring the time of first complete snapshot per race.
2. Compare a 40-minute eligibility filter against the same underlying captures; quantify missed complete snapshots, HTTP attempts, and per-venue coverage.
3. If the prospective missed-snapshot rate remains negligible, request approval before changing the production workflow.
