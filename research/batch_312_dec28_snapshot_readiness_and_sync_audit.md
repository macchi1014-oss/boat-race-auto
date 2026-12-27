# Batch 312 — Dec28 snapshot readiness and research-branch synchronization audit

## Decision

Research-only audit. Do not include Dec28 in settled performance metrics yet. Preserve its 180 pre-deadline ticket snapshots as an **early-capture cohort**, not as near-deadline predictions. No production code, model weights, tickets, staking, schedules, or workflows were changed.

## Immutable source inputs

- Source branch: `main`
- `data/snapshots/race/20261228.part000.jsonl` SHA: `3b913d73d2e00dc4355e9b36f6058fa6978f4c2c`
- `data/race_results.csv` SHA: `cb5eb18403faf816e8833c0673805f8bd601eeac`
- `.github/workflows/near-deadline-snapshot.yml` SHA: `46c5b2727a3ab814af5ced364f21bb47ff49a380`
- `main.py` SHA: `fb4249eaa9437c7883ddfbad23abf6767a83a79d`

## Dec28 snapshot readiness

| Check | Result |
|---|---:|
| Snapshot events | 180 |
| Unique race keys | 180 |
| Latest pre-deadline snapshot available | 180/180 |
| Six racer entries / identities | 180/180 |
| Three main + three backup tickets | 180/180 |
| Evaluation details available | 180/180 |
| Dec28 settled result rows in race_results.csv | 0 |
| Exhibition time populated | 0/180 races |
| Course number populated | 0/180 races |
| Preview start timing populated | 0/180 races |

All 180 snapshot rows had `captured_at < closed_at`. However, the capture timestamp was 2026-12-28 00:31:00 across the sample. The time-to-deadline distribution for each race's latest available row was:
- Median: 804 minutes (13h 24m)
- Minimum: 484 minutes (8h 04m)
- Maximum: 1,214 minutes (20h 14m)

Therefore, these records are valid early pre-deadline snapshots but do not satisfy a near-deadline freshness standard. They must not be mixed into the same prospective cohort as predictions captured within the final 5–20 minutes. Dec28 performance is pending until settled result keys are available; no outcomes are inferred.

## Pipeline synchronization finding

The main-branch `near-deadline-snapshot.yml` same-cycle research step currently copies only the date-partitioned files from `data/snapshots/official/` into `research-engine/data/snapshots/official/`. It does not copy the main-branch race snapshot partitions. The same step stages official snapshot files and research prediction/result outputs, but does not stage `data/snapshots/race/`.

This is consistent with the earlier branch-coverage discrepancy: race snapshot partitions exist on `main`, while the research branch can lack those partitions. It is a synchronization/staging gap, not proof that race capture stopped. Any fix should explicitly copy and stage the date-partitioned race snapshot files, preserve original capture timestamps and source hashes, and avoid rewriting or fabricating old tickets.

No workflow change was applied in this batch.

## Required quality gates for future evaluation

1. **Identity:** exactly six racer IDs for each date/stadium/race key.
2. **Tickets:** exactly three main and three backup ordered trifecta tickets; six unique combinations.
3. **Time integrity:** every ticket snapshot has `captured_at < closed_at`; record minutes-to-deadline.
4. **Freshness cohorts:** keep early captures, 60–20 minute captures, 20–5 minute captures, and final 5-minute captures separate. Do not silently substitute one cohort for another.
5. **Preview completeness:** count course number, exhibition time, and exhibition start timing independently; missing fields remain missing, never backfilled from post-race outcomes.
6. **Settlement:** join by date/stadium/race only after a settled result exists. Do not infer a ticket or racer identity from result data.
7. **Reproducibility:** freeze source blob SHAs and the exact latest-pre-deadline selection rule before computing metrics.

## Next decision

Wait for Dec28 settled result rows and a genuinely later pre-deadline snapshot cohort. Then compare early and late snapshots separately, including whether ticket changes between captures improve hit rate and ROI. Keep all results in shadow; no promotion or tuning from this single day.
