# Batch 210 — Candidate ranking capture CI verification

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: verify the Batch 209 research-only candidate-ranking instrumentation through the actual GitHub Actions run. No production changes.

## CI result

The push-triggered `Prediction Logic Tests` workflow ran for commit `54a410b9fff4a0c64636022377e89abd50228877`.

- Workflow run: [51837119485](https://github.com/macchi1014-oss/boat-race-auto/actions/runs/51837119485)
- Job: `test` — completed, conclusion `success`.
- The candidate-ranking test step completed successfully.
- The full test log reports **19 tests run, all OK**.
- The three candidate-ranking tests cover all 24 ordered combinations and determinism, legacy lane-number tie-breaking on equal scores, and the complete replay payload returned by `predict_race`.

## Interpretation

Batch 209's code and tests are now confirmed by CI; the earlier status of “not yet confirmed executed” is superseded.

This is a code-integrity result, not a prediction-performance result. No hit-rate, ROI, or return uplift was measured. No new live prediction rows were produced by this run. The branch remains research-only; scheduled production collection still checks out `main`.

## Decision

**Capture instrumentation: PASS for research-only testing. Model adoption: HOLD.**

Next useful experiment: use newly captured complete rankings to compare duplicate-removal policies and candidate-slot combinations on a genuinely forward, chronological cohort. Until the research branch is actually used to capture predictions, historical rows cannot be retroactively populated with the exact ranking that was available at prediction time.
