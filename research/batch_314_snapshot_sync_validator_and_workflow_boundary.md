# Batch 314 — snapshot sync validator and workflow boundary audit

## Research-only validator added

Added `research/tools/validate_race_snapshot_sync.py` on `research/multi-team-pilot`.

The tool is read-only and reports:
- SHA-256 and byte-size equality for source/destination files.
- JSONL parse failures and blank lines.
- Expected date, race identity, timestamp presence, and strict `captured_at < closed_at`.
- Exactly six lane keys (1–6), six unique racer IDs, three main tickets, three backup tickets, and six unique valid trifecta combinations.
- Duplicate race keys and capture-to-deadline freshness bands (<5m, 5–20m, 20–60m, 60m+).
- A final `eligible_for_shadow_import` boolean. It never modifies either file.

Suggested invocation after the partition has been copied into the research checkout:

```bash
python research/tools/validate_race_snapshot_sync.py \
  --source ../main-checkout/data/snapshots/race/20261228.part000.jsonl \
  --destination data/snapshots/race/20261228.part000.jsonl \
  --date 2026-12-28
```

The actual source/destination paths must be set to the runner's checkout layout. This invocation is an example, not a claim that the runner has been configured.

## Schema spot-check against Dec28 source

The Dec28 sample row confirms the actual identity shape is:
- `racers` object keyed by lanes `1` through `6`.
- Racer IDs are in each lane object's `number` field.
- Prediction tickets are nested under `prediction.main_candidates` and `prediction.backup_candidates`.
- Capture/deadline timestamps are top-level `captured_at` and `closed_at`.

The validator matches these observed fields. It deliberately does not require preview/exhibition/course fields because their absence must be measured, not treated as an identity/sync failure.

## Workflow boundary clarification

The main workflow has two distinct relevant areas:
1. The same-cycle research prediction checkout copies `data/snapshots/official/` into `research-engine/data/snapshots/official/`, then stages only research prediction/audit files and `data/snapshots/official/`. It does not copy or stage `data/snapshots/race/`.
2. A later snapshot commit section stages `data/snapshots/race_fast/` and `data/snapshots/official/`; it does not stage `data/snapshots/race/`.

Therefore the observed branch gap is real, but the precise producing step for the separate `data/snapshots/race/` partition still needs attribution before any workflow patch. Do not add that directory blindly to an unrelated capture step.

## Verification status and decision

- Validator file was created and fetched back from the research branch; key required checks were confirmed in its source.
- The validator has NOT yet been executed against a runner-side source/destination pair. Byte-equality, JSONL validity, and end-to-end copy are therefore NOT operationally verified.
- No workflow file, production prediction code, scoring weights, ticket selection, staking, or schedule was changed.
- Continue with source-step attribution and a controlled research-only copy test. Keep early and near-deadline cohorts separate.


## Follow-up correction (Batch 315)

The first validator draft treated repeated race keys as duplicates. That was too strict for append-only snapshots, where one race can legitimately have multiple captures at different timestamps. The validator now rejects only an identical (race key, captured_at) event repeated twice, while reporting unique race keys separately. See `research/batch_315_race_snapshot_producer_attribution.md` and `research/tools/test_validate_race_snapshot_sync.py`.

The race partition producer was also attributed more precisely: `main.py` calls `append_snapshot_rows("race", records)`; `snapshot_storage.py` writes the date-partitioned `data/snapshots/race/` files; `.github/workflows/main.yml` commits generated data. The missing import is in the same-cycle research-engine checkout step of `near-deadline-snapshot.yml`, which copies/stages official partitions but not race partitions.

The synthetic test file has been saved but has not yet been executed in a runner. Operational copy/hash verification remains pending.
