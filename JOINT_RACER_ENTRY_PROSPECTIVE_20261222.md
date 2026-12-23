# Joint racer-entry course model: new-date shadow evaluation (2026-12-23)

## Scope
This is the first evaluation after the previously reported Dec 17–21 holdout, using the frozen joint racer-entry model with k=8. It is a one-day temporal extension, not enough evidence for production adoption.

## Data integrity and split
- Source: `data/racer_history.csv` from the repository `main` branch, read-only.
- Training history: all valid rows strictly before 2026-12-22 (25,839 observations).
- Evaluation date: 2026-12-22 only.
- Target: 864 racer observations across 144 races; all 864 have valid preview course and actual course values.
- Course changes: 62 / 864 (7.18%).
- Target snapshots have captured timestamps from 2026-12-22 09:45:53 through 22:48:41 +09:00.
- No Dec 22 rows were included in the training counts. Dec 23 currently has only 12 rows and is not scored.

## Frozen model
- Baseline: venue + entry six-course distribution, Dirichlet 0.5 smoothing.
- Candidate: racer + entry six-course distribution shrunk toward the venue + entry prior:
  `P(course=j) = (racer_entry_count_j + 8 * venue_entry_probability_j) / (racer_entry_sample_count + 8)`.
- k=8 was locked from the earlier training/selection process. No parameter retuning was performed for Dec 22.
- Each Dec 22 observation was scored before adding any Dec 22 outcomes to the history.

## Results: all 864 observations
| Metric | Baseline | Candidate | Difference |
|---|---:|---:|---:|
| Top-1 accuracy | 91.204% | 91.204% | 0.000 pp |
| Top-2 accuracy | 96.296% | 96.644% | +0.347 pp |
| Logloss | 0.382680 | 0.370724 | -0.011956 |
| Brier | 0.162995 | 0.158737 | -0.004259 |

The candidate improves both proper scoring rules and top-2 accuracy, while top-1 is unchanged.

## Course-change subset: 62 observations
| Metric | Baseline | Candidate | Difference |
|---|---:|---:|---:|
| Top-1 accuracy | 30.645% | 30.645% | 0.000 pp |
| Top-2 accuracy | 67.742% | 72.581% | +4.839 pp |
| Logloss | 2.388124 | 2.446036 | +0.057912 |
| Brier | 1.150624 | 1.162398 | +0.011775 |

Important mixed result: the candidate places the actual course in its top two more often, but its probability estimates are worse on both logloss and Brier for changed boats. This means the top-two gain must not be treated as a clean probability-quality improvement.

## Sample-count caution
| Prior racer-entry samples | All n | All logloss delta | Changed n | Changed top-2 delta | Changed logloss delta | Changed Brier delta |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 36 | 0.000000 | 3 | 0.00 pp | 0.000000 | 0.000000 |
| 1 | 151 | -0.019235 | 8 | 0.00 pp | +0.068358 | +0.019938 |
| 2–4 | 565 | -0.017050 | 46 | +8.70 pp | +0.013395 | +0.007892 |
| 5+ | 112 | +0.019709 | 5 | -20.00 pp | +0.485507 | +0.041495 |

Changed-boat subgroup sizes are small. The 5+ group has only five changed observations and is not a basis for changing the model.

## Decision
- Keep k=8 frozen in shadow mode; do not promote to production.
- Do not introduce subgroup-specific k or venue/entry overrides based on this one day.
- The overall course-distribution score improved, but changed-boat probability calibration did not. Continue to report top-k ranking and proper scoring rules separately.
- Capture and score additional genuinely new dates with the same frozen procedure. A multi-day forward sample is required before considering adoption.
