# Course-ST daily stability audit (2026-12-20)

## Scope
- Source: `data/second_gen_course_st_reliability.csv`
- Paired `baseline` and `course_st_raw` rows by date, venue, and race.
- Restrict to 3–5 available course-ST boats (same 585-race retrospective subset used in prior audits).
- Six-ticket stake assumed ¥600 per race.
- This is a descriptive stability audit, not a new holdout. It does not change production.

## Daily results

| Date | Races | Baseline hits | Course-ST hits | Hit delta | Baseline ROI | Course-ST ROI |
|---|---:|---:|---:|---:|---:|---:|
| 11/26 | 4 | 1 | 0 | -1 | 52.1% | 0.0% |
| 11/27 | 11 | 2 | 3 | +1 | 44.7% | 70.0% |
| 11/28 | 22 | 4 | 3 | -1 | 42.8% | 25.5% |
| 11/29 | 56 | 11 | 15 | +4 | 43.6% | 48.5% |
| 11/30 | 54 | 6 | 8 | +2 | 74.0% | 78.8% |
| 12/01 | 41 | 8 | 7 | -1 | 49.1% | 47.5% |
| 12/02 | 40 | 8 | 10 | +2 | 52.0% | 63.8% |
| 12/03 | 34 | 3 | 2 | -1 | 77.9% | 64.9% |
| 12/04 | 17 | 5 | 5 | 0 | 141.8% | 141.8% |
| 12/05 | 14 | 4 | 4 | 0 | 34.0% | 85.4% |
| 12/06 | 17 | 6 | 7 | +1 | 79.2% | 167.7% |
| 12/07 | 18 | 4 | 5 | +1 | 60.3% | 95.3% |
| 12/08 | 24 | 2 | 2 | 0 | 26.3% | 28.1% |
| 12/09 | 18 | 5 | 5 | 0 | 48.9% | 48.9% |
| 12/10 | 19 | 7 | 7 | 0 | 61.4% | 61.4% |
| 12/11 | 18 | 3 | 3 | 0 | 170.5% | 170.5% |
| 12/12 | 20 | 4 | 5 | +1 | 50.8% | 73.8% |
| 12/13 | 57 | 12 | 14 | +2 | 72.4% | 74.5% |
| 12/14 | 20 | 3 | 4 | +1 | 29.9% | 46.8% |
| 12/15 | 13 | 1 | 1 | 0 | 23.8% | 23.8% |
| 12/16 | 22 | 2 | 2 | 0 | 13.3% | 13.3% |
| 12/17 | 11 | 1 | 2 | +1 | 33.2% | 47.0% |
| 12/18 | 17 | 1 | 3 | +2 | 4.8% | 35.2% |
| 12/19 | 18 | 5 | 5 | 0 | 86.4% | 86.4% |

## Stability summary
- 585 races over 24 dates.
- Course-ST hit count was higher on 11 dates, lower on 4, and unchanged on 9.
- Aggregate difference remains +14 hits (108 to 122), but the benefit was not present every day.
- The largest single-day contribution was 2026-11-29 (+4 hits in 56 races). Excluding that date, the previously reported net difference remains +10.
- Some daily ROI differences are driven by a small number of high-return tickets. For example, the 12/06 subgroup has only 17 races; its ROI should not be treated as stable evidence.
- Several dates have fewer than 20 eligible races, so daily percentages are highly noisy. Dates are also not independent because venues, racers, and race conditions recur.

## Interpretation
The daily pattern is compatible with a modest aggregate combination-coverage improvement, but not with a reliably positive day-by-day effect. The feature appears situational rather than universally helpful. This reinforces the decision to keep it research-only and wait for the frozen prospective holdout.

## Production status
No changes to `main.py`, live scores, ticket allocation, or user betting recommendations.
