# Batch360: Historical 0/6 top1-lane1 calibration by venue

## Scope and method
- Shadow source: `data/predictions_probability_shadow.csv` on `research/multi-team-pilot`
- Result source: `data/race_results.csv` on `main`
- Dates: 2026-12-05 through 2026-12-28
- Filter: `course_known_count=0`, exact join on date + venue + race.
- Matched settled rows: 566 across 24 venues.
- This is descriptive stratification, not a causal venue effect or a calibrated forecast test.

For each venue, report:
- n: matched 0/6 races
- top1 lane1: number of races where model's top1 lane was lane 1
- rate: top1 lane1 / n
- mean top1 probability: mean stored top1 probability across all venue rows
- lane1 win among top1-lane1: actual first-place lane 1 frequency only among rows where model ranked lane 1 first.

## Venue results
| Venue | n | Top1 lane 1 | Rate | Mean top1 prob. | Lane 1 actual win among top1 lane 1 |
|---:|---:|---:|---:|---:|---:|
| 2 | 40 | 26 | 65.0% | 38.1% | 57.7% |
| 21 | 39 | 30 | 76.9% | 42.1% | 76.7% |
| 19 | 37 | 25 | 67.6% | 40.1% | 76.0% |
| 8 | 36 | 25 | 69.4% | 38.5% | 84.0% |
| 11 | 30 | 17 | 56.7% | 38.5% | 52.9% |
| 20 | 30 | 19 | 63.3% | 36.3% | 73.7% |
| 7 | 28 | 15 | 53.6% | 35.3% | 60.0% |
| 9 | 28 | 16 | 57.1% | 38.0% | 93.8% |
| 23 | 26 | 18 | 69.2% | 37.1% | 61.1% |
| 6 | 25 | 13 | 52.0% | 35.9% | 53.8% |
| 22 | 25 | 10 | 40.0% | 35.4% | 60.0% |
| 3 | 23 | 14 | 60.9% | 34.9% | 64.3% |
| 13 | 23 | 8 | 34.8% | 37.6% | 50.0% |
| 10 | 22 | 18 | 81.8% | 42.7% | 72.2% |
| 15 | 22 | 11 | 50.0% | 34.9% | 63.6% |
| 16 | 20 | 16 | 80.0% | 44.7% | 75.0% |
| 12 | 19 | 10 | 52.6% | 35.6% | 50.0% |
| 18 | 18 | 17 | 94.4% | 47.2% | 58.8% |
| 1 | 16 | 7 | 43.8% | 39.5% | 85.7% |
| 5 | 16 | 5 | 31.3% | 34.0% | 40.0% |
| 17 | 15 | 10 | 66.7% | 39.1% | 50.0% |
| 24 | 14 | 10 | 71.4% | 32.6% | 70.0% |
| 14 | 13 | 3 | 23.1% | 37.9% | 66.7% |
| 4 | 1 | 1 | 100.0% | 30.1% | 0.0% |

## Interpretation
- Venue 18 is an obvious concentration case: lane 1 ranked top1 in 17/18 races. Yet lane 1 actually won only 10/17 of those top1-lane1 cases (58.8%). This is a diagnostic flag, not enough evidence to add a venue-specific penalty.
- Venue 10 and 16 also show high top1-lane1 concentration (81.8% and 80.0%), with small samples.
- Venue 13 and 14 show relatively low lane1 top1 concentration, while actual lane1 wins among the top1-lane1 subsets are based on very small counts.
- Venue 4 has n=1 and must not be interpreted.
- Venue-level denominators are small (n=1–40); no venue-specific weights, calibration parameters, or ticket changes should be inferred from this table.
- A stronger next test would use chronological holdout: estimate venue-level lane1 calibration on earlier dates and evaluate on later dates, with shrinkage toward the global estimate and day-cluster uncertainty.

## Decision
**HOLD.** This audit identifies venue heterogeneity worth testing but does not justify venue-specific model adjustments. Keep the frozen Dec29 k=2 cohort untouched; its results remain a separate prospective evaluation. No production changes.
