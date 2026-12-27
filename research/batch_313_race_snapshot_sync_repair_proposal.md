# Batch 313 — race-snapshot branch-sync repair proposal (research-only)

## Finding

The Dec28 race partition is present on `main` as `data/snapshots/race/20261228.part000.jsonl` (blob SHA `3b913d73d2e00dc4355e9b36f6058fa6978f4c2c`), but the same path is absent from `research/multi-team-pilot`. The current `main` workflow `.github/workflows/near-deadline-snapshot.yml` (SHA `46c5b2727a3ab814af5ced364f21bb47ff49a380`) copies and stages only date-partitioned `data/snapshots/official/` files for the same-cycle research checkout. It does not copy or stage `data/snapshots/race/`.

The Dec28 race file currently contains 180 unique race keys captured at 00:31 JST, with one early pre-deadline record per race. It is not a near-deadline cohort. Dec28 result rows are still absent from `data/race_results.csv` (SHA `cb5eb18403faf816e8833c0673805f8bd601eeac`), so no Dec28 performance score is available.

## Minimal proposed workflow change (NOT APPLIED)

In the existing same-cycle research step, immediately after the official-snapshot copy, add:

```bash
mkdir -p research-engine/data/snapshots/race
find data/snapshots/race -maxdepth 1 -type f -name "${today}.part*.jsonl" \
  -exec cp -f {} research-engine/data/snapshots/race/ \;
```

In both existing research staging locations, add:

```bash
git add data/snapshots/race/
```

Specifically:
1. Add the staging path alongside `data/snapshots/official/` before the first research commit.
2. Add it again after the existing rebase, alongside the second staging group.

Do not change capture cadence, ticket logic, main.py, production predictions, or the official capture sequence.

## Required safeguards before applying

1. The copy source must remain the main checkout's `data/snapshots/race/`; destination must be `research-engine/data/snapshots/race/`.
2. Match only the current `${today}.part*.jsonl` partitions. Do not copy all historical partitions every five minutes.
3. Preserve bytes and original blob content; no rewriting timestamps, IDs, tickets, or evaluation details.
4. Verify copied file names and SHA-256/content hashes against source before staging. If the copy is missing or differs, fail the research import step rather than silently continue with partial identity coverage.
5. Validate each JSONL row has date, stadium, race, captured_at, closed_at, six racer entries/IDs, and exactly three main plus three backup tickets. Keep invalid rows visible in a rejected-count report; do not manufacture missing values.
6. Preserve the existing research-only failure isolation so a research import failure cannot block official snapshot capture.
7. The research branch must continue to record the source blob SHAs and capture freshness; early snapshots must not be labeled near-deadline.

## Verification plan

After a separately approved workflow change:
- Confirm the same-cycle research checkout receives the current day's race partition.
- Confirm the staged/pushed research branch contains the same partition content as main.
- Compare source/destination SHA-256 and row counts.
- Confirm a repeat run with unchanged source produces no duplicate race keys or rewritten rows.
- Confirm official capture still completes when the research-only copy or validator fails.
- Only then mark the synchronization repair as operationally verified.

## Decision

Proposal only. No production workflow or repository workflow file was modified in this batch. No model or prediction changes were made. The Dec28 180-race file remains an early-capture cohort pending settlement and must not be merged into near-deadline performance results.
