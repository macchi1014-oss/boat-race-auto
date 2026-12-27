# Batch 287 — Daily API Rollover and Strict Forward Capture Timing

Date: 2026-12-27 (JST)
Branch: research/multi-team-pilot
Status: source/operations diagnosis only; no production changes.

## Confirmed source behavior

The current main pipeline reads:
`https://boatraceopenapi.github.io/api/v1/today.json`

The Boatrace Open API documentation states:
- The dated endpoint is `/api/v1/YYYY/YYYYMMDD.json`, with dates interpreted in JST.
- A future date that has not been published returns HTTP 404.
- `today.json` represents the current day's data.
- The current-day file is updated about every 10 minutes.
- At 00:00 JST, the previous day's file is refreshed as a completed historical file.

Sources:
- https://github.com/boatraceopenapi/api
- https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md

## Repository state at inspection

- Main pipeline is configured on a 15-minute schedule at minutes 07, 22, 37, and 52.
- The latest inspected `data/predictions.csv` still contained only 2026-12-27 rows, ending at venue 24 race 12, generated 20:31:10 JST for a 20:42 deadline.
- The strict Course-ST forward workflow had completed successfully in idle mode at 22:48:10 JST.
- Its scorecard remained correctly empty: 0 frozen predictions, 0 settled paired races, 0 feature-active races.
- The official BOAT RACE page already listed 2026-12-28 events, including carry-over venues and new first-day venues.

## Diagnosis

The missing next-day predictions are explained by the API's documented daily rollover, not by a strict-shadow defect. Before midnight JST, the main pipeline's `today.json` points to 2026-12-27; the dated 2026-12-28 endpoint is not yet published because future dates return 404. At/after the daily rollover, `today.json` should represent 2026-12-28 and the main workflow can start writing next-day frozen predictions.

The strict shadow's 15-minute schedule and `workflow_run` trigger should then be able to pick up eligible pre-deadline predictions. This remains an expectation to verify, not an assumed success.

## Next checks

1. After 00:00 JST, verify that the API's `today.json` has 2026-12-28 race dates.
2. Verify that a successful main workflow writes 2026-12-28 rows into `data/predictions.csv`.
3. Verify strict shadow capture timestamps precede every race's `closed_at`.
4. Preserve unknown preview course as missing; no lane fallback.
5. Compare baseline, raw strict course-ST, and k=5 shrunk strict course-ST only on identical settled race keys.
6. Keep all experimental variants research-only; no live prediction change.

## Decision

No additional code change is justified before the daily rollover. The correct next action is to observe the first post-midnight main run and the strict shadow capture it triggers. Empty scorecards remain “not yet measured,” not zero hit rate or zero ROI.
