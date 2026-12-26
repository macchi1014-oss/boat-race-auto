# Batch 251 — Official preview coverage diagnosis

Date: 2026-12-27 (JST)

## Finding
The zero-row strict forward cohort is currently dominated by missing official course/exhibition inputs, not by a demonstrated prediction-model regression.

Evidence from the main-branch official capture diagnostics at 2026-12-27 08:34:01 JST:
- 16 venues / 192 races were read from the daily API.
- 13 races were within the official-preview capture script's 120-minute window.
- 13 requests were attempted; 2 records were saved with all six exhibition times, course assignments, and start timings.
- 11 pages returned HTTP 200 and the expected table containers, but their preview cells were still empty or not yet published. These were explicitly classified as deferred preview data, not network errors.
- A historical probe against 2026-12-03, venue 19 race 12 parsed all six boats' exhibition times, courses, and start timings successfully. This is evidence that the selectors can parse a populated official page; it does not prove every live layout is covered.

The same-day research import audit reported 3 snapshot rows across 2 unique races, captured between 08:26:41 and 08:34:01 JST. The forward quality audit therefore had no settled rows meeting the full strict gate. It reported 190 incomplete course/exhibition rows, alongside older/missing ranking and probability-shadow records.

## Interpretation
- The dominant immediate issue is preview availability/coverage at the time of capture. The diagnostic explicitly shows blank official cells for deferred races.
- The historical parser probe succeeded, so changing selectors immediately would be premature.
- The official capture job is scheduled every five minutes; successful snapshots are retained, and races with no parsed preview are not marked as successfully captured, allowing later retries.
- The strict 12–20-minute evaluation gate must remain fixed. Do not relax it or backfill missing fields from post-race outcomes.

## Decision
- No scorer, ticket selection, stake, coefficient, or production schedule changes.
- No prediction hit-rate or ROI improvement is claimed.
- Keep the existing official preview capture/retry path unchanged for now and inspect the next same-day diagnostics/import audit after subsequent scheduled runs.
- If later captures still show empty official fields close to deadline, investigate source publication timing and the capture workflow's actual run cadence before modifying parsing logic.
- Only after complete, timestamp-aligned, settled races accumulate should the frozen legacy-backup reserve policies be compared prospectively.

Status: HOLD — data coverage is not yet sufficient for a valid forward policy comparison.
