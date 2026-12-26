# Batch 221 — Research official-snapshot import implementation

Date: 2026-12-27 JST
Branch: `research/multi-team-pilot`

## Implemented

1. Added `research/import_official_snapshots.py`.
   - Reads only the current JST date partition under `data/snapshots/official/`.
   - Writes `data/research_official_snapshot_import_audit.json`.
   - Reports row count, unique race count, earliest/latest capture timestamps, and whether same-day snapshots are available.
   - Marks the audit research-only and explicitly states production predictions were not changed.

2. Updated `.github/workflows/research-forward-collector.yml`.
   - Fetches the current `main` ref in the research runner.
   - Uses `git ls-tree` / `git show` to import only today's official snapshot partitions from `main`; it does not copy the full historical snapshot archive.
   - Runs the freshness/coverage audit before prediction generation.
   - Commits only research prediction/result CSVs, the import audit, and imported same-day official snapshot partitions to the research branch.
   - No writes or workflow changes on `main`.

## Verification and run status

- Both files were refetched after commits and their content checked.
- Workflow commits triggered GitHub Actions run `52007461625` (Research Forward Data Capture) and related snapshot checks.
- The observed collector job was still at the checkout step when inspected; later rapid workflow edits caused queued attempts to be cancelled before execution. The final corrected workflow revision has not yet produced a completed run.
- Therefore import execution, same-day snapshot count, and prediction refresh are NOT yet verified.
- No performance metric is claimed.

## Safety / decision

- Research branch only.
- Production prediction code and `main` branch unchanged.
- No scheduled relay was added; the collector remains push-triggered, not a recurring five-minute research job.
- Adoption status: HOLD until a completed run proves import coverage and a forward cohort can be evaluated.


## Follow-up execution debugging (2026-12-27)

- First run reached the import validation step and failed with `ModuleNotFoundError: No module named 'snapshot_storage'` because executing a script under `research/` places that folder, not the repository root, first on `sys.path`.
- Fixed `research/import_official_snapshots.py` to add the repository root to `sys.path` before importing `snapshot_storage`.
- The earlier active run was still using an older workflow revision and had not reached the import step at the time of the last check. A fresh run for the helper fix had not yet appeared in the Actions listing.
- Final implementation therefore remains unverified until the new run completes. Do not interpret the prior failure as a data-source failure.
