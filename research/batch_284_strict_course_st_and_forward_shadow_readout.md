# Batch 284 — Strict course-ST replay and forward shadow readout

Date: 2026-12-27
Branch: `research/multi-team-pilot`
Research only. No production model, ticket policy, stake, or scheduler changes.

## 1. Strict chronological course-ST replay

The corrected strict replay completed successfully after fixing the repository-root import path. It uses `snapshot_course_number` only; unknown pre-race course is left missing (no lane fallback). Features are calculated using prior calendar dates only; same-day results are excluded.

- Paired prediction cohort: 2,237 races.
- Settled cohort for ROI: 2,183 races across 28 dates.
- Six tickets × ¥100 per settled race.
- Baseline: 412/2,183 hits (18.87%), return ¥1,008,130, ROI 76.97%.
- Raw course ST: 420/2,183 (19.24%), +8 net hits; return ¥1,007,820, ROI 76.94%.
  - Candidate-only hits 27; baseline-only hits 19.
- Shrink k=5: 421/2,183 (19.29%), +9 net hits; return ¥919,010, ROI 70.16%.
  - Candidate-only hits 74; baseline-only hits 65.
- Shrink k=10: 418/2,183 (19.15%), return ¥931,990, ROI 71.16%.
- Shrink k=20: 418/2,183 (19.15%), return ¥934,120, ROI 71.32%.

Date-cluster paired bootstrap (12,000 resamples; 28 dates):
- Raw course-ST vs baseline: hit-rate delta 95% interval -0.23 to +1.01 percentage points; ROI delta -3.96 to +3.29 points.
- Shrink k=5 vs baseline: hit-rate delta -0.35 to +1.20 points; ROI delta -21.54 to +4.99 points.

Interpretation: strict raw course-ST gives a small positive point estimate for hit rate but essentially flat/slightly lower ROI; uncertainty includes no improvement. Shrinkage settings raise hit count slightly but materially reduce return. No setting qualifies for adoption.

## 2. Frozen prospective course-ST + recent-form shadow

The append-only forward ledger currently contains 1,150 predictions, with 1,137 settled paired races across 11 dates. The run added zero new rows in this execution; this is a cumulative shadow scorecard, not a newly observed one-run result. The script marks predictions created before deadline and uses prior calendar dates for history. This variant uses lane as a fallback when preview course is missing, so it is not equivalent to the strict no-fallback replay above.

| Policy | Hits / 1,137 | Hit rate | Return | ROI |
|---|---:|---:|---:|---:|
| Baseline | 187 | 16.45% | ¥429,240 | 62.92% |
| Shrunk course ST | 203 | 17.85% | ¥510,340 | 74.81% |
| Recent form only | 186 | 16.36% | ¥395,320 | 57.95% |
| Course ST + recent form | 193 | 16.97% | ¥448,130 | 65.69% |

Paired hit comparison:
- Combined vs baseline: 46 candidate-only hits, 40 baseline-only hits; net +6.
- Course-ST-only vs baseline: 50 candidate-only, 34 baseline-only; net +16.
- Recent-form-only vs baseline: 11 candidate-only, 12 baseline-only; net -1.

Date-cluster paired bootstrap (12,000 resamples; only 11 dates):
- Combined vs baseline: hit-rate delta 95% interval -0.94 to +2.01 pp; ROI delta -14.91 to +22.40 pp.
- Course-ST-only vs baseline: hit-rate delta 0.00 to +2.91 pp; ROI delta -8.18 to +31.30 pp.

Interpretation: forward shadow point estimates are encouraging for course-ST-only and modest for the combined model, but the 11-date sample is too short and bootstrap intervals are wide. All ROIs remain below 100%; no profitability claim is supported. Recent-form-only did not improve this cohort.

## 3. Decision and next tests

- **HOLD** all course-ST variants; keep them research-only.
- Do not adopt recent-form-only.
- Keep the combined variant frozen in shadow until more prospective dates accumulate.
- Next validation should compare strict no-fallback course-ST against baseline prospectively on the exact same eligible races, then measure paired hit-rate and ROI deltas with date-cluster uncertainty.
- Keep knowledge gathering, candidate logic work, and chronological validation balanced. No production changes in this batch.
