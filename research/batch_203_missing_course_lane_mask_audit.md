# Batch 203 — Missing-course lane mask coverage audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: partial-course (1–5 known lanes) rows in the existing paired PL shadow cohort. Diagnostic only.

## Coverage finding
- Re-fetched PL shadow predictions/results; matched 292 settled races with `course_known_count` between 1 and 5.
- Only 146/292 have a valid six-character `course_known_mask`.
- The other 146/292 have no usable mask (blank/unknown), all dated 2026-12-05 through 2026-12-12. The 146 valid masks are from the later portion of the cohort.
- Therefore any missing-lane comparison is restricted to the later 146 rows and is not representative of the full 292-race partial-input sample without further evidence.

## Overlapping missing-lane aggregates
These groups overlap: a race missing two or more lanes appears in multiple lane rows. They must not be added together or interpreted as independent cohorts.

| Missing lane | Rows | Six-ticket hits | Hit rate | ROI |
|---|---:|---:|---:|---:|
| 1 | 78 | 4 | 5.13% | 23.57% |
| 2 | 82 | 6 | 7.32% | 32.42% |
| 3 | 78 | 5 | 6.41% | 14.19% |
| 4 | 64 | 8 | 12.50% | 54.09% |
| 5 | 68 | 7 | 10.29% | 21.57% |
| 6 | 87 | 9 | 10.34% | 40.63% |

These descriptive differences are too small-sample and confounded by co-missing lanes, time period, venue, and fallback-vs-raw-PL status. No lane-specific weighting or exclusion rule is justified.

## Data-quality interpretation
- The early partial-input cohort lacks the mask needed to reconstruct which lane/course slots were missing.
- Existing stored `course_known_count` alone is insufficient for lane-pattern diagnosis.
- The mask coverage gap is a measurement limitation, not evidence that particular missing lanes caused the historical PL degradation.

## Next test / required instrumentation
1. For every future shadow inference, persist a canonical six-character `course_known_mask` alongside `course_known_count`.
2. Persist raw PL output and baseline output separately even when fallback is selected.
3. Evaluate partial-input cases by exact mask only after adequate prospective sample accumulation; compare masks with same-race paired results and keep fallback-vs-raw selection visible.
4. Do not infer a missing-lane rule from the present 146 valid-mask rows.

## Decision
**HOLD.** No model-weight, feature, or ticket-selection change. Improve measurement coverage first. Production remains untouched.
