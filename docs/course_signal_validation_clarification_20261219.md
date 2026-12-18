# Course-aware validation clarification and next action (2026-12-19)

## Important distinction
Two previously reported course experiments measure different signals and must not be merged:

### A. Prior course-specific win-rate diagnostic
Artifact: `data/second_gen_prior_course_snapshot_stratification.json`
- 1,082 races total; 164 races with all six pre-deadline course values.
- In the 164-race complete-course subset, ranking by Bayesian-shrunk prior win rate on the predicted course had winner top-1 20.73%, versus 16.46% for prior overall win rate.
- This is a retrospective feature-ranking diagnostic. It does not report exact trifecta hits or ROI and is too small for adoption.

### B. Course-order hybrid rerank
Script: `second_gen_course_hybrid_forward_validation.py`
Artifact: `data/second_gen_course_hybrid_forward_validation.json`
- 273 complete-course holdout races.
- The course component is simply the six pre-race course numbers sorted into course order (1st course gets rank 1, etc.).
- It does **not** use each racer's historical course-specific win rate.
- Holdout winner top-1 increased from 33.70% to 54.95%, top-2 from 57.14% to 69.96%, top-4 from 86.81% to 95.24%, with a train-selected course-order weight of 0.8.
- This is a useful course-position signal, but not evidence that racer-specific course ability improves predictions. It is ranking-only, not trifecta/ROI validation.

## Decision
- Keep both signals separate.
- Do not claim a validated course-specific win-rate model or apply either change to production.
- The course-order result is promising enough for a new exact-ticket shadow test, but the 273-race holdout is still small and course-complete cases are a selected subset.
- The next experiment should create paired six-ticket predictions for (1) current baseline, (2) course-order rerank only, and (3) course-order plus shrunk prior course-specific win rate. The feature for each target race must be computed strictly from earlier calendar dates; actual course and result data from the target race may only be labels.
- Freeze all weights on earlier dates, test on later whole dates, and report exact trifecta hit rate, high-payout hits, investment, return, and ROI separately for complete-course and missing-course races.
- Require at least 500 complete-course holdout races before considering production adoption. If fewer are available, retain shadow-only status and keep accumulating snapshots.

## Production status
No live model, ticket construction, stake, or main.py changes were made.
