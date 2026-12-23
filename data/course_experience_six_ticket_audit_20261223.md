# Course-experience six-ticket chronological audit — 2026-12-23

Research only. No live model or production ticket logic changed.

## Question

Does adding a small, historically learned course-experience correction to a frozen top-four ticket construction improve six-ticket outcomes, when compared race-by-race with the same construction without course correction?

## Method and cohort

Source: `course_experience_six_ticket_validation.csv`.

- 1,764 paired races, Nov 25–Dec 14.
- Only whole prior calendar dates are used to select the course weight.
- Weight selected on training dates only: 0.5.
- Train: Nov 25–Dec 8, 1,500 races.
- Chronological holdout: Dec 9–14, 264 races.
- The baseline and candidate use the same six-ticket budget (¥600 per race).
- This is a controlled research ticket generator, not the production ticket generator.

## Results

| Period | Method | Hits | Hit rate | ROI | Profit |
|---|---|---:|---:|---:|---:|
| Train | No course correction | 318/1,500 | 21.20% | 74.02% | -¥233,810 |
| Train | Course weight 0.5 | 342/1,500 | 22.80% | 76.01% | -¥215,930 |
| Holdout | No course correction | 67/264 | 25.38% | 66.25% | -¥53,460 |
| Holdout | Course weight 0.5 | 75/264 | 28.41% | 72.74% | -¥43,180 |

Holdout paired hit changes:
- Candidate-only hits: 19
- Baseline-only hits: 11
- Net: +8 hits (+3.03 percentage points)
- Return difference: +¥10,280 (+6.49 ROI points)

The course adjustment also improved training results, but the holdout is only six dates and 264 races.

## Daily holdout consistency

| Date | Baseline hits | Candidate hits | Return difference |
|---|---:|---:|---:|
| Dec 9 | 8 | 5 | -¥2,510 |
| Dec 10 | 10 | 7 | -¥2,650 |
| Dec 11 | 4 | 6 | +¥8,120 |
| Dec 12 | 6 | 10 | +¥8,360 |
| Dec 13 | 28 | 35 | +¥2,260 |
| Dec 14 | 11 | 12 | -¥3,300 |

Candidate won on 3 of 6 days, lost on 3. The aggregate gain is therefore not a consistent daily advantage.

## Decision

Promising enough to retain as a frozen research candidate, but not enough to adopt:
- It adds 8 net hits in the 264-race holdout and improves ROI by 6.49 points.
- It remains loss-making at 72.74% ROI.
- Daily results are mixed, and the holdout is short.
- Ticket generation differs from production.

Next validation: freeze weight 0.5 and run against at least 300 further races across 10 or more new settled dates, with no retuning. Compare on identical race keys and preserve the six-ticket budget. Production remains unchanged.
