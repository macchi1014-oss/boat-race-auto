# Batch 235: Correct the BOM regression test itself

## Finding
A code review of the Batch 234 BOM fix found that both the evaluator and its regression test contained a double-escaped `\\ufeff` sequence. That matches a literal backslash-u string, not the Unicode BOM character. Consequently, the earlier test could pass without exercising a real BOM-prefixed CSV header.

## Correction
- `research/probability_retention_evaluator.py` now uses the Python string escape `"\ufeff"` in `lstrip`, which resolves to the actual U+FEFF character.
- `tests/test_probability_retention_evaluator.py` now constructs the key using `"\ufeffdate"`, which also resolves to the actual U+FEFF character.
- Both files were refetched from the research branch after the sequential updates; the source now contains a single backslash before the Unicode escape.

## Validation
- Earlier Batch 234 CI runs 52017038087 (candidate-ranking tests) and 52017038075 (snapshot migration checks) completed successfully, but those runs preceded this correction and do not validate the corrected BOM regression test.
- A workflow run for the corrected latest commit was not returned by the commit-run lookup at the time of this report. Therefore the corrected test is awaiting fresh CI confirmation.
- No settled outcomes have been added beyond 2026-12-21; the 192 full-probability captures from 2026-12-27 remain without settled-result matches.

## Decision
- BOM normalization source correction: implemented on research branch.
- Regression-test confirmation: WAIT for a fresh CI result.
- Probability-retention performance: NOT EVALUABLE until captured races are settled and joined.
- Production adoption: HOLD. No production branch files or workflows were changed.

## Follow-up CI status
After report creation, GitHub surfaced fresh runs for the corrected source commits:
- Research Candidate Ranking Tests: 52018084812 and 52018088764 — in progress.
- Snapshot Storage Migration Checks: 52018084770 and 52018088648 — in progress.
- Prediction Logic Tests: 52018088701 — in progress.

At the latest job inspection, all were still at checkout/setup; the actual test steps had not completed. No fresh passing result is claimed yet.

## Final validation update
The corrected latest-branch test run completed successfully:
- Research Candidate Ranking Tests run 52018088764: success, including compile and all four research test suites (including the BOM regression test).
- Prediction Logic Tests run 52018088701: success.
- Snapshot Storage Migration Checks runs 52018084770 and 52018088648: success.
- An overlapping earlier candidate-ranking run 52018084812 was still in progress at last inspection; the later 52018088764 run is the passing validation for the corrected latest branch.

## Current live-input diagnostic (2026-12-27 07:18 JST)
The official beforeinfo page loaded successfully, but for the four races within the 120-minute capture window (76.56–114.56 minutes before deadline), the preview table still contained blank exhibition/start values. No new official snapshot rows were saved. This is a source-readiness limitation at that capture time, not evidence that the model's probability logic improved or regressed.
