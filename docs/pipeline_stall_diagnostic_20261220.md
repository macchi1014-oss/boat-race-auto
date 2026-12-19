# Main pipeline stall diagnostic — 2026-12-20

## Finding
The prospective prediction/result files were stale because the main GitHub Actions workflow was not completing.

Observed GitHub Actions state:
- Workflow: `Boat Race Auto` (`.github/workflows/main.yml`), workflow ID `428473801`, state `active`.
- Latest visible run at inspection: run ID `50508213546`.
- Trigger: `workflow_dispatch`.
- Started: `2026-12-19T16:00:19Z` (2026-12-20 01:00:19 JST).
- State at inspection: `in_progress`; last updated `2026-12-19T16:01:29Z`.
- Job `run` remains `in_progress`.
- Step `Run prediction system` (`python main.py`) remains `in_progress`.
- All subsequent audit, collection, shadow, and save steps remain `pending`.
- Workflow concurrency is configured as `queue: max` with `cancel-in-progress: false`, so a stuck run can prevent subsequent main runs from starting/completing normally.

The run is far beyond the workflow's declared `timeout-minutes: 10`, which is abnormal. Job logs could not be retrieved (GitHub returned BlobNotFound), and no workflow-cancel/dispatch action was available in the connected GitHub tools during this check.

## Data impact
- `predictions.csv` and `predictions_probability_shadow.csv` contain 168 eligible 2026-12-20 paired forecasts, all generated at 00:46:11 JST.
- `race_results.csv` still ends at 2026-12-19.
- `official_beforeinfo_snapshots.jsonl` has pre-race snapshot records through 2026-12-19, but no 2026-12-20 records were found in the inspected tail.
- `second_gen_course_st_reliability.csv` has no post-2026-12-19 rows.
- Therefore the prospective hybrid cohort has zero settled results at this checkpoint; this is a pipeline/data freshness issue, not evidence of model performance.

## Safety / next action
No workflow, prediction code, or production model was changed. Do not alter the frozen 5+1 hybrid validation rule or infer outcomes from historical backfill. The workflow needs an owner-side check in GitHub Actions: inspect run 50508213546 and cancel it if genuinely wedged, then rerun `Boat Race Auto` and confirm the next run reaches `Save data`. Only after fresh result rows arrive should the prospective cohort be evaluated.
