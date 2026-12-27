# Batch 286 — Strict Course-ST Forward Shadow Idle-State Diagnosis

Date: 2026-12-27 (JST)
Branch: research/multi-team-pilot
Status: diagnostic only; no production changes.

## Findings

- The strict no-lane-fallback shadow workflow completed successfully after the idle-state validation fix.
- Its current scorecard is valid but empty: 0 frozen shadow predictions, 0 settled paired races, and 0 feature-active races. These are zero observations, not zero-performance results.
- The main prediction pipeline currently fetches only `https://boatraceopenapi.github.io/api/v1/today.json`.
- The latest `data/predictions.csv` ends with 2026-12-27, venue 24, race 12, deadline 2026-12-27 20:42:00, generated at 20:31:10 JST. No 2026-12-28 predictions were present in the inspected file.
- The strict shadow last ran at 2026-12-27 22:47:27 JST, after all currently recorded 12/27 deadlines. Its eligibility rule correctly skipped every row because `closed_at <= now`.
- The official BOAT RACE page already listed 12/28 meetings and races at 23:14 JST, including several venues carrying over from 12/27 and new opening-day meetings. This confirms that next-day racing exists, but it does not mean the repository's today.json pipeline has already ingested those next-day entries.

## Operational interpretation

The first strict shadow run did not fail because of a course-ST calculation or ticket validation defect. It had no eligible future prediction rows. The workflow's revised idle-state behavior now treats an empty pre-deadline queue as a normal idle cycle, while preserving failure on inconsistent paired samples or a non-empty frozen ledger with zero settled rows.

The existing main workflow runs every 15 minutes and obtains its source from today.json. The expected next capture opportunity is after the source rolls to the next calendar day's race card and the main pipeline writes predictions before each deadline. Do not infer that this will happen until a 2026-12-28 row appears in predictions.csv and is subsequently frozen by the strict shadow.

## Next verification

1. Confirm 2026-12-28 prediction rows appear in `data/predictions.csv`.
2. Confirm the strict shadow freezes them strictly before each `closed_at`.
3. Check that preview course values remain unknown when absent; never substitute lane.
4. Wait for those exact frozen race keys to settle, then compare baseline, raw strict course-ST, and k=5 shrunk strict course-ST on identical settled keys.
5. Keep all variants research-only. No production adoption until the predeclared 30-date / 1,000-race checkpoint and a separate approval.

## Evidence and limits

This is a point-in-time repository and official-schedule inspection, not a performance test. No prediction accuracy or ROI conclusion can be drawn from the zero-row run.
