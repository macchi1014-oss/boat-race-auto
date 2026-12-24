# Exact prediction-time provenance correction — 2026-12-25

## Why the previous green run was insufficient

The earlier `second_third_ordering_live_shadow.py` replay selected the latest race snapshot before race close and rebuilt the Plackett–Luce probabilities from that snapshot alone. This was not enough to prove that the replay used the exact inputs from the live prediction pass:

- `main.py` merges the official beforeinfo snapshot into preview course/exhibition fields before calling `predict_probability_race`.
- The race snapshot is recorded after the prediction loop, so the latest pre-close snapshot can be from a later update than the prediction being replayed.
- The previous workflow only checked 120 outcomes, probability mass, and pre-close capture. It did not compare the reconstructed picks/probabilities with the actual live probability-shadow row.

Therefore the previous green check proves that the old replay produced valid 120-way probability distributions from pre-close snapshots, but it does **not** prove exact live-model input parity. Those earlier rows must not be used as verified model provenance.

## Correction made

The research replay now:

1. Reads the main-branch `data/predictions_probability_shadow.csv` as the authoritative live prediction record.
2. Pairs each row with the first race snapshot captured after its `generated_at`, with a maximum 300-second lag and strictly before `closed_at`.
3. Joins the exact official snapshot identified by `official_snapshot_captured_at`; missing or future official snapshots are rejected.
4. Applies the same official-beforeinfo merge fields as `main.py`.
5. Rebuilds all 120 Plackett–Luce probabilities using the frozen model.
6. Requires parity for main picks, backup picks, axis, top-1 probability, six-ticket probability, and course-known count.
7. Excludes partial-course fallback rows from this model parity check because their live selected tickets intentionally come from the legacy rank baseline.

The workflow now copies official snapshots and the live probability-shadow CSV from main, validates the strict parity audit, and persists the result only to `research/multi-team-pilot`.

## Decision

No production prediction code or ticket selection was changed. No hit-rate, ROI, or model-improvement claim is made. The next manual workflow run must pass the stricter exact-input parity checks before the 2nd/3rd-order experiment can be treated as valid.
