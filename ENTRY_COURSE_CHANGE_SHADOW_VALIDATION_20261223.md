# Entry Course-Change Shadow Validation — 2026-12-23

Research-only. No production prediction logic was changed.

## Method

- Source: `data/racer_history.csv`, 25,842 rows.
- Valid racer-race observations: 25,839.
- Holdout: 2026-12-17 through 2026-12-21, 4,608 boat-level observations.
- Each holdout date is predicted using strictly earlier dates only.
- Baseline: smoothed course-change probability for the registered entry lane.
- Candidate: racer-and-entry historical change tendency shrunk toward the entry-lane baseline.
- Outcome: binary `entry_number != course_number`; this does not predict the destination course.
- No result or same-day observation is used to predict another boat on that date.

## Aggregate holdout result

| Metric | Entry-lane baseline | Racer + entry tendency |
|---|---:|---:|
| Observations | 4,608 | 4,608 |
| Observed course-change rate | 8.963% | 8.963% |
| Brier score (lower is better) | 0.079046 | **0.075512** |
| Logloss (lower is better) | 0.283811 | **0.272002** |
| Accuracy at 0.5 threshold | 91.037% | 91.081% |

Candidate-minus-baseline deltas: Brier -0.003535; logloss -0.011809.

## Stability checks on the same holdout

### By date

Both Brier and logloss improved on all five holdout dates:

| Date | N | Brier delta | Logloss delta |
|---|---:|---:|---:|
| 2026-12-17 | 936 | -0.004774 | -0.014219 |
| 2026-12-18 | 936 | -0.002183 | -0.006165 |
| 2026-12-19 | 864 | -0.004577 | -0.018031 |
| 2026-12-20 | 1,008 | -0.001876 | -0.006221 |
| 2026-12-21 | 864 | -0.004549 | -0.015610 |

### By registered entry lane

Brier improved in all six lanes. Logloss improved in five of six; lane 3 worsened slightly.

| Entry | N | Brier baseline → candidate | Logloss baseline → candidate |
|---|---:|---:|---:|
| 1 | 768 | 0.011605 → 0.011516 | 0.065199 → 0.064417 |
| 2 | 768 | 0.049389 → 0.049374 | 0.204788 → 0.203283 |
| 3 | 768 | 0.063187 → 0.063143 | 0.248139 → 0.249257 |
| 4 | 768 | 0.097434 → 0.094318 | 0.345323 → 0.331770 |
| 5 | 768 | 0.134568 → 0.123970 | 0.440162 → 0.410445 |
| 6 | 768 | 0.118094 → 0.110749 | 0.399254 → 0.372841 |

The strongest gains are in entries 4–6, where course changes are more common. Entry 3 is a caution case for logloss.

## Interpretation and decision

This is a promising probability-calibration signal, not yet a race-course prediction improvement:
- The model predicts only whether the registered entry changes, not which actual course the racer will take.
- Threshold accuracy barely changes because most boats do not change course; Brier and logloss are more informative here.
- Venue-by-venue stability has not yet been checked.
- The result is based on a short five-day holdout and historical racer identities; it needs a longer prospective shadow period.
- No exact trifecta portfolio, hit-rate or ROI benefit has been demonstrated.

**Decision:** keep as a research candidate only. Next test should predict the actual destination course (1–6) conditional on registered entry, with prior-date-only features, venue and entry stratification, and then measure whether the resulting race-flow adjustment improves the frozen six-ticket portfolio. Do not promote the binary signal into live predictions yet.

## Workflow verification

The four independent research teams completed successfully on commit `be317f4999165b7cece0395a72f8069603edaa82`. The race-flow job generated both shadow output files and all three unit tests passed. Racer/term tests also passed (2 tests), and all four team artifacts were verified.
