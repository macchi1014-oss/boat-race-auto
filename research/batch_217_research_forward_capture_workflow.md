# Batch 217 — Research-only forward capture workflow

Date: 2026-12-27 JST
Branch: `research/multi-team-pilot`
Scope: add a branch-isolated, push-triggered one-shot capture path. No main-branch workflow or production prediction code changed.

## Workflow added

Added `.github/workflows/research-forward-collector.yml`.

- Trigger: push to `research/multi-team-pilot` when the collector workflow or its prediction dependencies change.
- Checkout: explicitly pins `research/multi-team-pilot`.
- Execution: installs the existing requirements and runs `python main.py` on the research branch.
- Validation: requires at least one current-Tokyo-date prediction with schema `legacy_rank_points_full24_v1`, 24 unique combinations, and ranks 1..24.
- Persistence: commits only `data/predictions.csv`, `data/predictions_probability_shadow.csv`, and `data/race_results.csv` back to the research branch. Data-only commits do not match the workflow's path filter, preventing a self-trigger loop.

This is a one-shot push-triggered capture, not a recurring schedule. The repository's active scheduled workflow remains on `main`; no main-branch change was made.

## First run

- Workflow run: `52006904991`
- URL: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52006904991
- Job: `160799888117`
- Last observed status at report creation: `in_progress`; checkout step was still running. Python setup, prediction capture, ranking validation, and data commit had not yet completed.
- Therefore no captured ranking rows or new prediction-performance results are claimed in this report.

## Decision

Research-only workflow committed and verified on the research branch. Await the first run's completion before treating the data path as operational. Production remains unchanged; model adoption HOLD.
