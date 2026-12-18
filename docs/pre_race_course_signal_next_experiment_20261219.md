# Pre-race course signal: next-step decision (2026-12-19)

## Findings from existing audits
1. The racer-specific course-direction finish profile did not improve chronological ranking:
   - Overall prior finish baseline: winner rank 1 = 26.99%; top-three ranked racers finishing top three = 61.87%.
   - Direction-specific profile with shrinkage: 26.81%; 61.57%.
   Decision: do not add direction-specific finish bonuses.

2. Course snapshot availability is a material bottleneck:
   - 2,772 races had a valid pre-deadline snapshot.
   - Six pre-race course numbers were available in 1,667 races (60.72% of snapshot races).
   - In the 0–10 minute bucket, course-value coverage was 80.28%; 1,482 races had all six course values.
   - In the 10–20 minute bucket, coverage fell to 23.30%; in 20–30 minutes it was 1.35%.
   Decision: the latest near-deadline observation is the useful capture window. Earlier snapshots should not be treated as equivalent course evidence.

3. A separate prior-course win-rate stratification is directionally promising but too small:
   - In 164 races with all six snapshot courses, course-specific prior win-rate ranking had winner top-1 20.73%, versus 16.46% for overall win-rate ranking.
   - The same subset's course-vs-actual mismatch was 2.95% of racer rows, versus 9.04% with entry-number fallback in 914 races.
   - This is not a ticket-hit or ROI result and 164 races are insufficient for adoption.

## Next experiment specification
- Keep live predictions unchanged.
- Build a frozen, race-level paired test using only pre-deadline snapshot course assignments and strictly prior-date racer/course performance.
- Compare three variants on identical race keys: (A) current baseline, (B) course-specific prior win-rate ranking, (C) course-specific prior win-rate plus a conservative, shrunk racer course-taking propensity. Do not use post-race actual course as an input.
- Report results separately for six-course-complete races and fallback/missing-course races.
- Evaluate winner top-1/top-2/top-4, top-three coverage, exact six-ticket hit rate, high-payout hit count, stake, return, and ROI.
- Use a chronological train/holdout split; freeze all thresholds on train dates and evaluate once on later dates. Require at least 500 complete-course holdout races before considering any production change; otherwise label it exploratory.
- Do not optimize a high-payout classifier from these results. Keep the traditional longshot coverage intact.

## Decision
The useful lead is not racer course-direction finish history. It is the *race-time course assignment combined with prior performance from that course*. Improve near-deadline capture and validate that signal on a larger untouched holdout before changing any tickets.
