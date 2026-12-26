# Batch 242: Strict forward-capture quality gate

## Objective
Make the next forward experiment impossible to misclassify as a valid six-ticket replay when its prediction, full probability distribution, official inputs, timing, or settlement are incomplete.

## Research-only implementation
Added:
- `research/forward_capture_quality.py`: joins prediction, probability-shadow, and result rows by date/venue/race; requires matching generation timestamps, exactly 24 unique legacy candidates, exactly 120 normalized trifecta probabilities, six complete lane feature vectors, six known course assignments, six present exhibition values, an official snapshot timestamp, and a configurable near-deadline window (default >0 to 40 minutes before deadline). Only settled rows are returned as eligible for replay.
- `tests/test_forward_capture_quality.py`: four tests for valid capture, incomplete card-time inputs, unsettled rows, and timestamp mismatch.
- Updated `.github/workflows/research-candidate-ranking-test.yml` to compile the validator and run its tests.

The validator is research-only and does not modify production predictions or model coefficients.

## Current Dec 27 capture audit
Sources on research branch:
- `data/predictions.csv` SHA `d544651b05c59a3c238355cb80d112ed2d0e7960`
- `data/predictions_probability_shadow.csv` SHA `ae751b9be976554e013d5e0fa5f53336709cd048`
- `data/race_results.csv` SHA `40aec79876d589c180e15110240a5266eb0c04c9`

| Check | Result |
|---|---:|
| Prediction rows | 192 |
| Matching probability-shadow rows | 192 |
| Matching generated_at timestamps | 192 |
| Valid unique 24-candidate rankings | 192 |
| Valid normalized 120-way probability distributions | 192 |
| Six known course assignments | 0 |
| Six complete exhibition inputs | 0 |
| Official snapshot within 40-minute window | 0 |
| Settled result matches | 0 |
| Eligible settled replay rows | 0 |

This confirms that the ranking/probability serialization is working and timestamp-aligned, but the Dec 27 sample is an early/card-time capture, not an informed near-deadline sample. It cannot be used to evaluate the course-conditioned exhibition/ST adjustment.

## Validation status
- Source files and workflow edits were re-fetched and SHA-verified.
- Four regression tests are committed and wired into the research CI workflow.
- No workflow run for the latest commits was returned by the available run lookup at audit time; therefore CI execution is NOT claimed as passed.
- No production branch, production prediction, model coefficient, or live workflow schedule was changed.

## Decision
- Full candidate/probability capture: PASS for Dec 27's 192 rows.
- Same-time paired serialization: PASS for all 192.
- Near-deadline feature readiness: FAIL (0/192).
- Settled six-ticket replay: WAIT (0 eligible settled rows).
- Production adoption: HOLD.

## Next step
The missing dependency is not another ranking algorithm: it is a recurring, near-deadline research capture that can read the main branch's official snapshots and preserve all six course/exhibition inputs before settlement. The existing research collector is push-triggered; a recurring schedule on the non-default research branch will not run automatically. Activating a schedule would require an explicitly approved default-branch workflow change, so this report does not make that change.
