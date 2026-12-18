# Course-change outcome diagnostic (2026-12-19)

## Scope
Descriptive-only analysis of the same 688 complete-course races used in the frozen three-way course-signal ticket test (2026-11-25 to 2026-12-18). For each racer row, a course change means `snapshot_course_number != entry_number`. Outcomes are used only for retrospective description, not as prediction inputs.

There are 4,128 racer rows: 238 changed-course rows and 3,890 unchanged-course rows. At race level, 81 of 688 races (11.77%) contained at least one course change.

## Overall association
- Changed-course rows: 28 wins / 238 (11.76%); top-2 26.89%; top-3 41.60%.
- Unchanged-course rows: 660 wins / 3,890 (16.97%); top-2 33.73%; top-3 50.51%.

This aggregate difference is confounded by the course being entered and should not be interpreted as a penalty for changing course.

## Compare within the actual pre-race course
| Snapshot course | Changed n | Changed win % | Changed top-3 % | Unchanged n | Unchanged win % | Unchanged top-3 % |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 100.0 | 100.0 | 686 | 56.1 | 81.0 |
| 2 | 27 | 22.2 | 44.4 | 661 | 14.1 | 60.5 |
| 3 | 34 | 17.6 | 52.9 | 654 | 12.2 | 55.2 |
| 4 | 50 | 18.0 | 48.0 | 638 | 10.5 | 43.3 |
| 5 | 70 | 7.1 | 48.6 | 618 | 4.5 | 37.1 |
| 6 | 55 | 0.0 | 16.4 | 633 | 1.1 | 22.6 |

## Interpretation
The relationship is not a simple universal penalty or bonus. Within courses 2–5, changed-course rows have higher observed win rates in this sample, but course-2/3 samples are small and the top-3 pattern is mixed. Course 6 changes show no win-rate advantage. Course 1 has only two changed observations and is not interpretable.

A plausible next hypothesis is that the *direction and destination* of a course change, racer-specific behavior, and race context matter more than a binary changed/not-changed flag. This is only a hypothesis. Do not add a generic course-change bonus or penalty from these retrospective rates. Test direction-specific signals on strict prior-only features and a later untouched holdout before considering model use.

## Decision
No live model changes. Keep the existing course-order + prior racer course-specific win-rate policy in shadow only, preserve the longshot/backup path, and collect a larger forward sample.
