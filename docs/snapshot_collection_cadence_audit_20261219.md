# Snapshot collection cadence audit (2026-12-19)

## Workflow configuration
- `.github/workflows/main.yml`: scheduled at minutes 7, 22, 37, and 52 (nominal 15-minute cadence), plus manual dispatch and push.
- `.github/workflows/near-deadline-snapshot.yml`: scheduled every five minutes at minute offsets 3, 8, ... 58, plus manual dispatch, successful `Boat Race Auto` workflow completion, and push.
- Both workflows serialize writes through the same concurrency group. This avoids concurrent data commits but can queue capture runs behind longer main runs.

## Observed run history in the latest committed diagnostics
The current committed `data/race_snapshot_capture_diagnostics.json` audited the first 100 runs of each workflow, all event types:
- Main workflow: 100 runs = 73 workflow_dispatch, 23 schedule, 4 push. The largest gap between scheduled events was 72.65 minutes; the latest scheduled event in that report was 2026-12-18 20:57:17 UTC.
- Near-deadline snapshot workflow: 100 runs = 20 schedule, 80 workflow_run. The largest gap between scheduled events was 61.65 minutes; the latest scheduled event in that report was 2026-12-18 21:23:03 UTC.
- Queue delay was reported as zero in the audited sample, so these gaps are not explained by queue wait after a run was created.
- The main workflow's many workflow_dispatch runs are not proof of a five-minute external trigger: the audited latest dispatches were mostly spaced roughly 15 minutes apart.

## Interpretation
The five-minute GitHub cron expression is configured, but the observed schedule-triggered runs were far less frequent than five minutes. The `workflow_run` path does provide additional captures after successful main workflow completions, but it cannot guarantee five-minute coverage. GitHub scheduled workflows can be delayed under platform scheduling load; a five-minute cron expression is not a real-time guarantee.

## Instrumentation change
`second_gen_near_deadline_snapshot.py` was updated to report:
- workflow_dispatch event counts,
- maximum gap between all workflow runs,
- maximum gap between successful workflow runs,
- gaps over seven minutes for scheduled, successful, and all runs.

The committed diagnostics JSON predates this expanded instrumentation. A fresh run is required before claiming measured all-event or successful-run gap values. The source file has been read back and the new fields are present.

## Recommended operating policy
1. Keep the existing five-minute scheduled trigger as a best-effort fallback.
2. Treat the post-`Boat Race Auto` workflow_run capture as the dependable additional trigger, not as a five-minute clock.
3. Do not increase the main prediction workflow frequency blindly; it has more work and writes shared data.
4. If reliable five-minute capture is required, the external scheduler must explicitly dispatch the lightweight snapshot workflow at five-minute intervals. The existing run history does not demonstrate that this is currently happening.
5. Compare actual event timestamps after the next diagnostics refresh. Only then decide whether the external trigger needs adjustment.

## Model safety
No production prediction model, ticket selection, stake, or `main.py` logic was changed by this audit. Course signal remains shadow-only; high-payout/longshot coverage is preserved.
