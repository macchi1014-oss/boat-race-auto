# Venue concentration check for course-ST availability groups (2026-12-20)

## Scope
Research-only paired comparison from `data/second_gen_course_st_reliability.csv`, focusing on 585 races with 3-5 course-ST boat records available. Baseline and course-ST raw policies use the same six-ticket, 600-yen-per-race assumption. This is retrospective exploratory analysis, not an untouched prospective holdout.

## Overall paired result

| Measure | Baseline | Course-ST raw |
|---|---:|---:|
| Races | 585 | 585 |
| Six-ticket hits | 108 | 122 |
| Hit rate | 18.46% | 20.85% |
| Return | 205,400 yen | 233,410 yen |
| ROI | 58.52% | 66.50% |

Predicted combinations changed in 522 of 585 races. Across 23 represented venues, hit counts improved in 11, worsened in 3, and were unchanged in 9.

## Venue concentration

Largest positive venue-level contributions:
- Venue 15: 32 races; hits 7 -> 10; return delta +11,400 yen.
- Venue 3: 35 races; hits 4 -> 5; return delta +11,720 yen.

Other venues contributed smaller gains, while several lost return. Venue samples are small (13-48 races each); none supports a venue-specific deployment rule. Venues 15 and 3 together account for 23,120 yen of the 28,010-yen net return increase, so aggregate ROI is partly concentrated.

## Time-period check

| Month | Races | Baseline hits | Course-ST hits | Baseline ROI | Course-ST ROI |
|---|---:|---:|---:|---:|---:|
| Nov 2026 | 147 | 24 | 29 | 55.0% | 56.5% |
| Dec 2026 | 438 | 84 | 93 | 59.7% | 69.9% |

The hit-count advantage appears in both months, but December contains most observations and the months are from the same limited historical sample, not independent confirmation.

## Interpretation and limits

- The gain is spread across multiple venues rather than being exclusively a one-venue artifact.
- Availability count is not a direct measure of signal quality. It may reflect which entrants have usable prior records; missingness and participant composition can confound the result.
- For payouts >=10,000 yen (326 races), first-axis accuracy was 17.18% baseline vs 16.26% course-ST raw, and six-ticket hit rate was 4.60% vs 4.29%. This feature has not solved the high-payout axis problem.
- The result may reflect improved second/third-position combinations rather than better first-axis selection. It is not evidence of improved longshot winner detection.

## Decision

1. Keep availability-conditioned course-ST use research-only; do not change `main.py`.
2. Do not create venue-specific weights from these small samples.
3. Next decompose paired ticket changes into first-axis unchanged/changed, second/third changes, and winner inclusion; then run a frozen forward-only test on a later untouched date block.
4. Preserve missing values as unknown; never penalize a racer because historical course-ST data are absent.
