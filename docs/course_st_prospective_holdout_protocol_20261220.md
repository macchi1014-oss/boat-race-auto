# Frozen prospective validation protocol for course-ST (registered 2026-12-20)

## Purpose
Prospectively test whether adding raw course-specific start-timing information improves the existing six-ticket prediction set. This protocol is written before any post-2026-12-19 evaluation outcomes are available in the research source.

## Frozen rule
- Eligible race: exactly 3, 4, or 5 boats have valid numeric course-ST values at prediction time (`feature_available_boats` = 3–5).
- Treatment: use the already-defined `course_st_raw` candidate set without further score, threshold, venue, lane, date, or payout tuning.
- Comparator: `baseline` candidate set for the same race.
- Ineligible race: 0–2 or 6 available boats; retain baseline only and exclude from the primary treatment-effect estimate.
- Ticket set: three main + three backup trifecta combinations, each treated as 100 yen (600 yen total per race).
- Do not change the first-axis policy separately. Record first-axis accuracy as a secondary diagnostic.
- Do not use race outcomes, payouts, or same-day results to decide eligibility or alter the rule.

## Prospective holdout window
- Start: 2026-12-20.
- End: not preselected; evaluate only after at least 300 eligible settled races have accumulated, preferably across at least 15 distinct race dates.
- If the collection system does not preserve both baseline and treatment predictions before results, the race is not a valid paired holdout observation.
- Do not backfill this holdout with any race dated 2026-12-19 or earlier.

## Primary metrics
1. Paired six-ticket hit-rate difference (course-ST minus baseline).
2. ROI difference using identical 600-yen stake per race.
3. Added winning-ticket coverage and lost winning-ticket coverage.
4. Number of eligible races and distinct dates.

## Secondary diagnostics
- First-axis accuracy.
- Performance by available-boat count (3, 4, 5), venue, and winning first boat; these are diagnostic only and cannot be used to revise the frozen rule during the holdout.
- High-payout segment (payout >= 10,000 yen): report first-axis accuracy, hit rate, and ROI separately. Do not infer a high-payout benefit from ordinary hit-rate gains.

## Decision guardrails
- No production deployment based on the retrospective 585-race analysis.
- Do not declare success from hit rate alone. ROI must be reported and remains unprofitable if below 100%.
- Require at least 300 eligible paired races and positive paired hit-rate difference; report uncertainty and all exclusions.
- Even if hit rate improves, deployment requires a separate risk/ROI review because the retrospective ROI was below 100%.
- If the prospective data cannot be paired or the feature availability is not captured before the start, mark the test inconclusive rather than reconstructing from post-race information.

## Data availability at registration
The current source `data/second_gen_course_st_reliability.csv` ends on 2026-12-19. Therefore no post-registration holdout outcomes were present at the time this protocol was registered. No fresh holdout result is claimed in this document.

## Production status
Research-only. `main.py` and production prediction behavior are unchanged.
