# Batch 244: Same-cycle near-deadline research bridge

## What changed

A narrowly scoped step was added to the existing default-branch Near Deadline Snapshot Capture workflow. Immediately after official BOAT RACE beforeinfo snapshots are captured, it now:

1. Checks out research/multi-team-pilot into an isolated research-engine/ worktree.
2. Copies only the same-day official snapshot partitions from the main worktree.
3. Runs the research branch's snapshot import audit and research main.py prediction/shadow pipeline.
4. Runs research.forward_capture_quality.audit_capture and writes a compact research-only quality audit.
5. Commits only research prediction/result/shadow outputs, the audit, and official snapshot partitions to research/multi-team-pilot.

The bridge step uses continue-on-error: true, so a research-only failure cannot block the existing official snapshot workflow. The main workflow's existing capture, analysis, and main-branch data commit remain in place.

## Research-only timestamp alignment

The research branch now stamps the paired prediction and probability-shadow rows from the same per-race race_now value. This prevents a small processing-time gap from breaking paired joins. The quality gate interprets legacy naive timestamps as Japan local time and requires:

- official snapshot captured at or before prediction generation;
- prediction generated strictly before race deadline;
- snapshot's recorded minutes-left to agree with the deadline/capture timestamps within one minute;
- snapshot time strictly greater than 12 and at most 20 minutes before deadline;
- six complete exhibition/course feature vectors;
- valid unique 24-candidate and normalized 120-combination probability spaces.

The seven unit tests cover complete eligibility, incomplete inputs, unsettled rows, timestamp mismatch, out-of-window data, duplicate keys, and prediction-after-deadline rejection.

## Safety boundaries

- No production scorer, production coefficients, live prediction files, or ticket selections were changed.
- The new workflow step writes only to the research branch.
- Research failures do not fail the existing main snapshot capture.
- No recurring workflow was added to the research branch; the bridge runs from the already scheduled default-branch capture workflow.

## Verification state

- Main workflow bridge committed to main:
  - 54c7c0a87b3b726c3cf856d16027d9b091144f94 (initial bridge)
  - 501b48dfaa80c0650087366a61a83baef3139451 (same-day partition glob correction)
- Research-only changes:
  - paired timestamp alignment: 5eec019df851e2c2670685633072be8dafd24628
  - timestamp-order quality gate: ede688a7971a4744eb280dc1895fb4c9092cb884
  - tests for temporal ordering: 73483e64c6dc59af5435b0f2f14fa18ef6351b91
  - JST interpretation for naive timestamps: eb3def280c2c64834dabfe10ba0bc6204ad62f3e
- Research Candidate Ranking Tests 52020233551: completed successfully; the log confirms all seven forward-capture quality tests passed, along with the existing ranking/hybrid/evaluator suites.
- Snapshot Storage Migration Checks 52020233511: completed successfully.
- Near Deadline Snapshot Capture 52020211967: in progress; its job has reached the initial checkout phase. The corrected main-branch workflow commit has another queued run 52020251321.
- End-to-end research-branch capture and a settled eligible race are not yet verified.

## Decision

The cross-branch bridge is now configured, but it is not yet proven operational until the queued workflow runs and a real near-deadline race produces an eligible capture. Continue to hold all model adoption decisions until settled forward rows pass the strict gate and show measurable hit-rate/ROI improvement.
