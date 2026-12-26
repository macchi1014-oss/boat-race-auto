# Batch 243: Fixed-window capture gate and integration path audit

## Objective
Tighten the forward-capture gate to the empirically used 12–20-minute window, reject duplicate race keys and malformed candidate spaces, and identify the remaining orchestration dependency without touching production.

## Research-only changes
- \`research/forward_capture_quality.py\`
  - Default eligibility window is now strictly more than 12 and at most 20 minutes before deadline.
  - Rejects duplicate race keys rather than silently overwriting them.
  - Validates 24 unique, well-formed trifecta candidates with ranks 1–24.
  - Validates 120 unique, well-formed trifecta probability keys, nonnegative values, and normalized probability mass.
  - Requires six 26-feature vectors with exhibition present and one-hot course known for every lane.
  - Requires a parseable official snapshot timestamp and numeric minutes-to-deadline.
  - Joins settled results only after all prediction-time eligibility checks pass.
- \`tests/test_forward_capture_quality.py\`
  - Six tests cover valid settled capture, incomplete card-time inputs, unsettled rows, timestamp mismatch, out-of-window capture, and duplicate prediction keys.
- Research CI workflow updated to compile the validator and run the six tests.

## Existing production-side capture path audit (read-only)
The default-branch workflow \`.github/workflows/near-deadline-snapshot.yml\` already runs every five minutes and executes:
1. \`official_beforeinfo_snapshot.py\` (official exhibition/course/ST capture),
2. \`official_beforeinfo_late_shadow.py\`,
3. \`official_beforeinfo_12_20_shadow.py\`,
4. additional research-only diagnostics.

The 12–20-minute shadow is already explicitly guarded and validated in that workflow. The blocker is that the full 24-candidate ranking and full 120-way PL distribution are currently generated on the research branch, while the near-deadline capture workflow runs on main. The research collector is push-triggered and cannot automatically react to a main-branch workflow run merely by adding a trigger on the non-default branch.

## Required integration to close the gap
The least invasive complete route is a reviewed default-branch bridge:
- after the existing official snapshot step, export the timestamped official snapshot data as a workflow artifact or pass the exact snapshot partition reference;
- invoke a research-only evaluator using the research branch's frozen PL model and full24 ranking code;
- save its output to a research-only artifact or research branch data path;
- after settlement, join the same race key and run this strict 12–20-minute gate.

This requires a small change to the default-branch workflow or an equivalent default-branch workflow-run bridge. No such change was made because it would alter a production-branch workflow and needs explicit approval.

## Current data status
The latest audited Dec 27 capture remains 192/192 with valid full24 rankings and 120-way PL probabilities, but 0/192 with all six course/exhibition inputs and 0 settled matches. Therefore it is not an eligible forward sample.

## CI status at report creation
The latest research commit triggered three workflow runs, all still in progress when checked:
- Prediction Logic Tests: run 52019991093
- Research Candidate Ranking Tests: run 52019991120
- Snapshot Storage Migration Checks: run 52019991210

No CI success is claimed in this report.

## Decision
- Research capture gate: tightened and committed.
- Existing official near-deadline capture: confirmed present on main.
- Cross-branch full-candidate/probability integration: still blocked on a default-branch workflow bridge.
- Production model, coefficients, predictions, and scheduled workflows: unchanged.
- Adoption: HOLD.
