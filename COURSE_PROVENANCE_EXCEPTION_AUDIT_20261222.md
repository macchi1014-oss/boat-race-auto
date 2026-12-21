# Course-provenance exception audit — corrected 2026-12-22

## Correction notice
This is the corrected version of the earlier audit. The previous note that the 436/446 concordance and the 10-race/34-slot exception count should be withdrawn was too broad. The underlying counts reproduce when the CSV is parsed with quoted-field handling and the matrix's `actual_course_by_entry` vector is compared entry-by-entry with the official daily JSON `preview.racers[entry].course_number`.

However, this comparison does **not** validate the provenance or semantics of `actual_course_by_entry`. That field fails to reconcile on 10 races, so the associated `feature_course_match_count` must not be treated as a fully validated course-quality metric until the field-generation path is traced.

## Reproducible comparison
Source files:
- `data/race_level_pre_race_features_quality_corrected_20261219_21.csv`
- `data/20261219.json`, `data/20261220.json`, `data/20261221.json`

The comparison uses a proper CSV parser (quoted commas preserved), exact date/venue/race keys, and entry-number order. The matrix vector is compared with the daily JSON race-preview course number, not with result place numbers.

- 446 races checked.
- 436/446 matrix course vectors match the official preview course vector in all six entries.
- 10/446 races contain at least one mismatch, totalling 34 entry slots.
- Exception distribution: 4 races have 6 mismatches; 1 race has 5; 5 races have 1.
- All 446 race keys were found in the corresponding daily JSON.

Exception races:
- 2026-12-19 V10 R7: 1 slot
- 2026-12-19 V2 R11: 6 slots
- 2026-12-19 V17 R12: 6 slots
- 2026-12-19 V13 R11: 6 slots
- 2026-12-19 V2 R12: 5 slots
- 2026-12-20 V23 R9: 1 slot
- 2026-12-21 V21 R5: 6 slots
- 2026-12-21 V16 R9: 1 slot
- 2026-12-21 V11 R11: 1 slot
- 2026-12-21 V7 R11: 1 slot

## Important interpretation
- The comparison target is the official race-preview course vector in the daily JSON. A match establishes value agreement with that field, not that the matrix vector was captured at a particular time or from a particular source.
- The matrix also contains a separate `feature_course_source` field (`snapshot_course_number` or `entry_number_fallback`). Keep that provenance separate. Do not infer that every value in `actual_course_by_entry` came from the same source.
- In the 2026-12-19 V2 R11, V17 R12, V13 R11, and V2 R12 exceptions, the archived preview has course values 1–6, while the matrix vector differs materially. The precise construction path for the matrix vector has not yet been found in the branch tree.
- Do not compare this vector with `result.racers[entry].place_number`; place is finishing order, not course. Result-side course fields are a separate post-race field and must not be used as pre-race features.
- The 436/446 count is therefore a useful integrity check against the preview field, but not sufficient to approve the course feature or any course-conditioned ST interaction.

## Required next steps
1. Find or recreate the exact one-off builder that produced `actual_course_by_entry`; preserve the raw input and per-entry source for each value.
2. Rebuild the vector directly from the chosen pre-race source (latest strictly pre-deadline snapshot, or preview if that is the intended source), with an explicit timestamp and provenance per boat.
3. Recompute `feature_course_match_count` from the rebuilt vector and report snapshot-vs-preview differences separately.
4. Until then, exclude course-conditioned interactions from model changes. Keep the independently validated categorical ST, exhibition-time, and motor missingness checks separate.

## Decision
HOLD. The 10-race/34-slot exception is reproducible as a matrix-vs-preview mismatch, but its source semantics remain unresolved. No course-conditioned model adjustment is justified. No production code or live prediction policy changed.
