# Batch 316 — Dec28 early-cohort refresh and validator test-coverage audit

## Dec28 snapshot refresh

Fetched current `main` inputs:
- Race snapshot partition SHA: `3b913d73d2e00dc4355e9b36f6058fa6978f4c2c`
- Results CSV SHA: `cb5eb18403faf816e8833c0673805f8bd601eeac`

The partition remains 180 JSONL events and 180 unique race keys. The results CSV still contains zero Dec28 result rows, so no Dec28 hit rate or ROI can be calculated.

Structural checks across all 180 rows:
- Six unique racer IDs: 180/180.
- Three main and three backup valid ordered trifecta tickets: 180/180.
- Six unique ticket combinations: 180/180.
- Course number complete across six racers: 0/180.
- Exhibition time complete across six racers: 0/180.
- Preview start timing complete across six racers: 0/180.
- Distinct capture timestamps: one (00:31 JST).
- Minutes to close: minimum 484, median 804, maximum 1,214.
- All 180 rows are 60+ minutes before close; none are in <5, 5–20, or 20–60 minute cohorts.

This remains an early-capture-only set, not a near-deadline validation cohort. Do not mix it with Dec26–27 late snapshots without explicit time-band stratification.

## Validator test coverage extended

Expanded `research/tools/test_validate_race_snapshot_sync.py` to cover:
1. Same race at two different capture times is allowed.
2. Exact duplicate race+capture event is rejected.
3. Missing lane key is rejected.
4. Capture at/after deadline is rejected.
5. Wrong ticket count is rejected.
6. Source/destination byte hash mismatch is rejected.
7. Wrong partition date is rejected.
8. Duplicate racer IDs are rejected.
9. Duplicate ticket within a group is rejected.

Corrected the hash-mismatch fixture to use a valid newline-terminated JSONL row so that its intended failure is the byte-hash mismatch, not malformed JSON.

The test file and validator were fetched back from the research branch after edits. The tests have NOT been executed in a Python runner; only source-level review and repository read-back are confirmed. Do not describe these as passing tests.

## Decision

- No Dec28 performance claim.
- No near-deadline cohort available in the Dec28 partition.
- No model weight, ticket selection, production workflow, or capture schedule changed.
- Keep the research-only sync proposal and validator; do not deploy until tests execute and a source-to-destination runner copy verifies byte identity.
