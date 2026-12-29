# Batch 374 — Fixed-window paired capture runner

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Status: capture runner implemented; latest CI rerun pending; no live pair capture yet.

## Implementation

Added `research/capture_dual_model_pairs.py`.

- Reads the current-day API JSON already saved by `main.py`.
- Uses the latest imported official beforeinfo snapshot for the same race key.
- Runs only for races with 12–20 minutes remaining before `closed_at`.
- Rejects missing/expired deadlines, settled races, and races without six racer records.
- Calls the tested pair logger so rank and PL receive the same enriched race object.
- Stores the minutes remaining at capture.
- Scans previous pair JSONL files and skips race keys already frozen, preventing repeat captures of the same race.
- Writes a timestamped, create-only JSONL file; no output file is created if no new eligible race exists.
- Research-only; no live prediction, ticket, stake, production model, or production workflow changes.

## Tests and CI

Added `tests/test_dual_model_pair_capture.py` with checks for:
- valid 12–20 minute capture and JSONL persistence,
- out-of-window rejection,
- duplicate race-key suppression across prior pair files,
- settled/incomplete race rejection.

The first CI attempt on commit `b5d679271349ea160301f74f08277497f21a846e` ran 60 tests and exposed two test-fixture defects:
- the persistence test accidentally invoked capture twice, so the second call correctly skipped the already-frozen race;
- the duplicate-file fixture wrote a literal backslash-n instead of a JSONL line break.

Both test-fixture defects were corrected. The latest validation is running against commit `338cf96fc1482ef2e4f5bd008dfa43f8c2cece18`:
- Prediction Logic Tests: run 52418831240, pending at report time.
- Snapshot Storage Migration Checks: run 52418831226, pending at report time.

## Remaining gates

1. Confirm the latest CI rerun passes.
2. Obtain at least one actual pre-deadline paired capture and verify the output file is persisted on the research branch.
3. Join only exact race keys to settled results and evaluate both models on the same cohort, six distinct tickets, ¥600/race.
4. Build enough prospective sample before comparing hit rate, return, ROI, and calibration.

No scheduled capture workflow was added. Automatic repeated collection would require a research-only workflow schedule change; no workflow schedule was changed in this batch.

## Decision

**HOLD — runner implementation complete, CI and real-data capture gates pending.** No prediction-performance improvement is claimed and no production adoption is recommended.
