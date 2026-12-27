# Batch 306 — Late-December source coverage for prior-racer-style extension

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: source coverage audit only. No prediction logic or production files changed.

## Newly verified source coverage

The current prior-style feature inputs are not simply missing every later date. There are partial recoverable snapshots:

- `data/racer_history.csv`: 25,842 rows, 2026-11-24 through 2026-12-21.
- `data/racer_snapshot_history.csv`: 264,786 rows, 2026-11-25 through 2026-12-22.
- `data/second_gen_prior_racer_features.csv`: 24,846 rows, through 2026-12-21.
- `data/second_gen_hierarchical_st_combo.csv`: through 2026-12-21.
- `data/race_results.csv`: settled results through 2026-12-27.
- Research race snapshots exist for 2026-12-22, 23, 24, and 25. No research race snapshot files exist for Dec26 or Dec27.
- Official pre-race exhibition snapshots exist for Dec27, but those records do not contain racer IDs / entry identity, so they cannot independently reconstruct the six-racer field for the prior-style model.

## Race-snapshot coverage and joins

Each Dec22–25 research snapshot row has six distinct racer IDs and six ticket slots. Matched settled results and usable four-lane ticket coverage:

| Date | Snapshot rows | Settled result joins | Exactly four distinct ticket lanes |
|---|---:|---:|---:|
| 2026-12-22 | 598 | 598 | 540 |
| 2026-12-23 | 678 | 678 | 578 |
| 2026-12-24 | 635 | 635 | 569 |
| 2026-12-25 | 180 | 167 | 159 |
| Total | 2,091 | 2,078 | 1,846 |

Pre-deadline course information in these race snapshots is sparse: all six course values were present in only 107, 121, 113, and 0 race rows respectively. The existing prior-style model's documented fallback to entry number would therefore apply to most of this extension.

## Interpretation

There is a viable research-only route to extend the prior-style model for Dec22–25:
1. Use the race snapshot's six racer IDs as the target field.
2. Calculate racer features only from the existing history ending Dec21 (strictly prior dates for every target date).
3. Recover the baseline's four-lane ordering from its stored prediction scoring details, not from outcome data.
4. Pair against settled results; exclude the 13 Dec25 rows without settled results.
5. Freeze the prior weight at 0.5; do not retune on this extension.

However, this requires a dedicated adapter and validation of the baseline ordering reconstruction. It is not safe to infer the baseline's four-lane ranking merely from the order in which lanes happen to appear in the six ticket strings. Rows with fewer than four distinct ticket lanes also need a documented exclusion or a separately justified reconstruction.

Dec26–27 cannot currently be added to the same experiment because the required race-level participant identity snapshots are absent. Dec27's official exhibition file is not a substitute for racer identities.

## Decision

**Do not claim a new prior-style performance result yet.** The next technically valid experiment is a frozen-weight Dec22–25 extension on the 1,846 potentially reconstructable rows, after independently checking baseline rank reconstruction and all joins. Keep the Dec26–27 gap explicit. No production changes.
