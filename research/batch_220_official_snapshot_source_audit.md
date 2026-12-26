# Batch 220 — Official snapshot source and research-branch freshness audit

Date: 2026-12-27 JST
Branch: `research/multi-team-pilot`

## Verified facts

1. The research forward collector completed successfully in run `52007049052` and persisted the 192 full-ranking predictions for 2026-12-27. Its run log explicitly reported:
   - official beforeinfo snapshots loaded: 0
   - race-analysis records: 0
   - newly generated predictions: 192
   - updated predictions: 0
   This is a valid card-time capture, not a near-deadline refresh.

2. The repository already has a near-deadline snapshot workflow on `main`:
   - `.github/workflows/near-deadline-snapshot.yml`
   - schedule: `3-58/5 * * * *` (every five minutes, offset from common boundaries)
   - captures official BOAT RACE pre-race information and related research snapshots.
   - commits partitioned official snapshots under `data/snapshots/official/` on `main`.

3. The main branch currently contains official snapshot partitions through 2026-12-26. The research branch's current-day capture did not load any official snapshot because its workflow checks out the research branch and reads that branch's local snapshot store. The main branch's official snapshot data is not automatically visible in the research checkout.

## Root cause

This is now a branch data-visibility / orchestration gap, not an absence of an official snapshot collector. The official collector is already scheduled on main, but the research collector does not consume its output. Adding another official scraper would duplicate existing collection and is not the preferred fix.

## Safest integration design

A research-only workflow can, before running the prediction/evaluation code:
- fetch the latest `main` ref;
- copy only today's `data/snapshots/official/YYYYMMDD.part*.jsonl` files into the research runner workspace;
- run a validation that reports snapshot count, newest `captured_at`, and per-race coverage;
- generate the research shadow using those snapshots;
- commit only research prediction/shadow/result CSVs back to `research/multi-team-pilot`.

This would read existing official snapshots without changing production predictions or writing anything to `main`. It still needs a trigger close enough to race deadlines; the current push-triggered collector is not a recurring five-minute process. A cross-branch scheduled relay would require a carefully scoped main-branch workflow change or an external scheduler credential/dispatch mechanism. No such production workflow change was made in this batch.

## Decision

- Existing official snapshot collector: FOUND.
- Research collector integration: NOT YET IMPLEMENTED.
- 2026-12-27 near-deadline official snapshot coverage in research branch: NOT VERIFIED.
- Predictive performance effect: NOT MEASURED.
- Production adoption: HOLD; main branch unchanged.

## Next experiment

First add a research-only import/coverage validator for today's official snapshot partitions from main. Then, only when an authorized recurring trigger is available, capture paired card-time and 12–20-minute pre-deadline shadow predictions and evaluate them on the same settled races. Do not treat the 192 early-card predictions as evidence for exhibition/course effects.
