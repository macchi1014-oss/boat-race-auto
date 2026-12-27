# Batch 315 — race snapshot producer attribution and corrected sync design

## Exact producer identified

The race partition `data/snapshots/race/YYYYMMDD.partNNN.jsonl` is produced by the normal prediction path:
- `main.py` builds a race snapshot record with race identity, six-lane racer data, prediction tickets, `captured_at`, and signature.
- It calls `append_snapshot_rows("race", records)`.
- `snapshot_storage.py` maps kind `race` to `data/snapshots/race/`, writes date partitions, and rotates at 40 MiB.
- `.github/workflows/main.yml` runs `python main.py` and later uses `git add -A` before committing generated data to `main`.

Relevant immutable source versions checked:
- `main.py`: `fb4249eaa9437c7883ddfbad23abf6767a83a79d`
- `snapshot_storage.py`: fetched from main during this audit.
- `.github/workflows/main.yml`: `9421dbfc0577a8c86ad38791d12613f5855dfb67`
- `.github/workflows/near-deadline-snapshot.yml`: `46c5b2727a3ab814af5ced364f21bb47ff49a380`

The near-deadline workflow is triggered by its own five-minute schedule and by successful completion of `Boat Race Auto`. It checks out `main`, then checks out `research/multi-team-pilot` into `research-engine`. Its same-cycle research step currently copies only today's `data/snapshots/official/` partitions. It does not copy `data/snapshots/race/`. A later snapshot commit section stages `race_fast` and `official`, not `race`.

This closes the producer-attribution question: the race partition is a normal prediction snapshot written by `main.py`; the gap is in the near-deadline workflow's cross-branch research-engine import/staging, not in the race snapshot writer.

## Correct minimal patch location (proposal only)

Inside `.github/workflows/near-deadline-snapshot.yml`, in the existing `Run same-cycle research prediction capture` step, before `cd research-engine`, copy today's race partitions in addition to official partitions:

```bash
mkdir -p research-engine/data/snapshots/race
find data/snapshots/race -maxdepth 1 -type f -name "${today}.part*.jsonl" \
  -exec cp -f {} research-engine/data/snapshots/race/ \;
```

In that same research-engine step, add `data/snapshots/race/` beside `data/snapshots/official/` in BOTH staging locations: before the first research commit and after the rebase. This avoids changing the separate official/near-deadline capture commit path, which has a different purpose.

The research checkout then has the exact source partitions available to the existing feature/history readers. Do not change the production snapshot writer, capture schedule, ticket scoring, staking, or live prediction logic.

## Validator correction

The validator initially treated any repeated race key as a duplicate. That is incorrect for append-only snapshots: the same race is expected to appear multiple times when captured at different timestamps.

The validator was corrected to:
- Count unique race keys separately.
- Reject only duplicate event keys where BOTH race identity and `captured_at` are identical.
- Permit multiple legitimate captures for one race at different timestamps.
- Continue to check byte equality, row schema, six racer IDs, six unique ticket combinations, timestamp ordering, and freshness cohorts.

This distinction is essential for future 5–20 minute near-deadline observations and must be retained in any later implementation.

## Operational verification status

- Producer and workflow gap attributed from source code.
- Validator correction saved on research branch.
- No real same-cycle runner copy test has been executed.
- No workflow file was changed or deployed.
- No production predictions or model parameters were changed.
- The Dec28 file remains an early-capture cohort (00:31 JST) and cannot be represented as near-deadline evidence.

## Next gates

1. Add synthetic unit tests covering one race with multiple distinct capture times, exact duplicate event rejection, wrong file hash, malformed lane keys, invalid ticket groups, and post-deadline timestamps.
2. After a separately authorized workflow patch, verify a main-to-research-engine copy with byte-identical hashes and complete date partition coverage.
3. Keep early and near-deadline cohorts separately reported.
4. Once Dec28 results settle, score only valid pre-deadline frozen tickets; do not infer missing snapshot values from outcomes.
