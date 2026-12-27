# Batch 285 — Strict course-ST prospective shadow protocol

Date: 2026-12-27
Status: protocol frozen; first scheduled execution is pending.
Research only. No production prediction logic or staking changes.

## Objective

Test whether pre-race racer-specific course ST adds useful information when the actual preview course is known, without silently substituting lane number for an unknown course.

## Frozen candidate definitions

- Baseline: the explicit score-based baseline ticket set stored in the prediction snapshot; it must reconstruct exactly from the saved base scores.
- Strict raw course ST: add course-specific prior ST ranking points only when the pre-deadline preview supplies a valid course number 1–6 and the racer has valid prior observations for that course.
- Strict shrunk course ST: same strict course eligibility, with the course mean shrunk toward the racer's overall prior ST using the existing prior strength k=5.
- Unknown course is missing. No lane-number fallback is permitted in either candidate.
- Six distinct trifecta tickets per policy, 3 main + 3 backup, ¥100 each for simulated comparison.

## Information and timing guards

- Freeze prediction tickets strictly before the race deadline.
- Use racer history from calendar dates earlier than the target race date only; exclude same-day history.
- Use the result only after settlement to score frozen tickets.
- Keep an append-only ledger and separate strict output paths; do not overwrite the older lane-fallback shadow ledger.
- Compare all policies on exactly the same settled race keys. If a policy cannot be reconstructed, fail the run rather than silently dropping only that policy's rows.

## Evaluation

Primary: paired six-ticket hit-rate difference versus baseline.

Secondary: simulated return, ROI, profit, candidate-only hits, baseline-only hits, and feature availability by race.

Use date-cluster paired bootstrap intervals for hit-rate and ROI deltas. Report number of distinct settled dates as well as race count. Avoid interpreting short-run point estimates as evidence of a stable improvement.

## Review gate

First meaningful review checkpoint: at least 30 distinct settled dates and 1,000 paired settled races, if data accrues at that rate. This is a minimum for an interim readout, not an automatic adoption threshold. Any adoption consideration still requires a positive, robust paired result, acceptable ROI behavior, no leakage, and a separate explicit approval. Until then, all variants remain shadow-only.

## Current state

- Strict retrospective replay has shown only a small hit-rate point improvement and no ROI improvement; uncertainty intervals include no effect.
- The independent strict prospective workflow has been added to the main branch and its first run is being checked.
- No strict prospective scorecard has yet been confirmed. Do not report any prospective performance result until the run produces and validates its JSON and CSV outputs.
