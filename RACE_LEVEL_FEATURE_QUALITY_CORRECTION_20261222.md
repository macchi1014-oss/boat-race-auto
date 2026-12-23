# Corrected race-level feature quality audit — 2026-12-22

## Correction to the first matrix
The initial 435-row matrix incorrectly treated signed legacy ST values for F-marked starts as numeric ST magnitudes, and its prior-ST feature join required course equality before the racer identity had been independently reconciled. That first matrix must NOT be used for ST-spread modeling. This correction supersedes it.

A rebuilt matrix is stored at:
`data/race_level_pre_race_features_quality_corrected_20261219_21.csv`

## Corrected construction
- Select the latest official beforeinfo snapshot strictly before the race deadline for each race.
- Join official boats to `racer_history.csv` by date, venue, race, and entry number.
- Join prior-date ST features by date, venue, race, and racer registration number; preserve feature course and source separately, and compare the feature course with the official snapshot course instead of using it as the identity key.
- Treat ST status categorically: only `NORMAL` observations enter numeric ST spread; F and L are separate counts; unknown/missing remain separate.
- Exhibition time accepted only when numeric and within 6.0–8.0 seconds.
- Motor top-2 values retain raw values and missingness; no zero is silently interpreted as missing or as reliable 0%.
- Results/payout/predictions are appended only as outcome/evaluation columns, never as feature inputs.

## Coverage over 446 races
| Field | Complete six-boat coverage |
|---|---:|
| Racer-history join | 446/446 |
| Prior-date ST feature join by racer | 446/446 |
| Feature-course concordance | NOT VALIDATED — comparison column failed raw-source reconciliation |
| Six normal numeric exhibition-start ST values | 162/446 |
| Six valid exhibition times | 435/446 |
| Six nonblank motor top-2 values | 127/446 |

The matrix's course-match count and the derived 10-race/34-boat mismatch summary are withdrawn. A raw-source audit found that the matrix's `actual_course_by_entry` field does not reconcile with the official daily JSON or the result course values stored by `racer_history_collector.py`. Do not use that concordance count until its one-off construction is traced and rebuilt. The ST sample is much sparser than the original matrix suggested: only 162 races have six normal numeric ST observations. F/L flags must not be mixed into continuous ST ranges.

## Subsequent correction
The course comparison is invalidated by `COURSE_PROVENANCE_EXCEPTION_AUDIT_20261222.md` (corrected version). This does not invalidate the racer identity join, categorical ST handling, exhibition-time validation, or motor-value missingness checks; it specifically withdraws the course-concordance metric pending a raw-source rebuild.

## Decision
- Retire the original `race_level_pre_race_features_20261219_21.csv` from ST analysis.
- Use only the quality-corrected matrix for future diagnostics.
- Do not run an all-six motor-gap condition yet (127/446 complete).
- Exhibition time and prior-date ST history are the strongest complete candidate inputs; keep the actual-course mismatch flag and prior-feature provenance.
- No threshold/policy is selected from this repeatedly inspected three-day sample.
- No production code or live workflow was changed. Existing official snapshot collection already runs on the main branch; the corrected research builder must be run on future daily snapshots before prospective evaluation can accumulate.
