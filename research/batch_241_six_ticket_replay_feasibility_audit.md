# Batch 241: Six-ticket replay feasibility audit

## Objective
Determine whether the Batch 240 course-conditioned exhibition/ST interaction can be replayed as a 3-main + 3-backup ticket policy on historical races without fabricating missing probabilities or candidate scores.

## Sources
- Research `data/predictions.csv`, SHA `d544651b05c59a3c238355cb80d112ed2d0e7960`
- Research `data/race_results.csv`, SHA `40aec79876d589c180e15110240a5266eb0c04c9`
- Research `data/predictions_probability_shadow.csv`, SHA `ae751b9be976554e013d5e0fa5f53336709cd048`
- Main `data/official_beforeinfo_asof_audit.json`, SHA `bf2b87816f249f2a299906450a84e34e0235b9d7`

## Join coverage
- Official beforeinfo audit rows: 713 races (Dec 4–26).
- Matching prediction + probability-shadow + settled-result rows: 536 races (Dec 5–22).
- Dec 4 has no probability-shadow rows.
- Dec 23–26 have settled results and audit rows but no corresponding prediction/probability-shadow rows in this research snapshot.
- The 536 matched historical probability-shadow rows do not contain saved 120-combination `pl_candidate_probabilities_json` payloads.
- Full 120-way probability capture exists only for 192 Dec 27 rows, which are unsettled and have incomplete course/exhibition inputs.

## Why valid six-ticket replay is blocked
- Historical predictions preserve six selected combinations and aggregate probability fields, not the probability of each alternative trifecta.
- Full 24-candidate legacy rankings are present only for Dec 27's 192 rows, not for the 536 settled historical matches.
- The feature changes first-lane probability mass. Without historical 120-way probabilities or complete candidate scores for all 120 combinations, a faithful reranked six-ticket set cannot be reconstructed.
- Guessing a multiplier or using winning outcomes to replace candidates would invalidate the test through unsupported assumptions or outcome leakage.

## Decision
- Six-ticket hit-rate / ROI effect: NOT EVALUABLE from current historical artifacts.
- Course-conditioned interaction: research candidate only, based on Batch 240's small held-out probability-score gain.
- Production adoption: HOLD.
- No production code, predictions, coefficients, workflows, or statistics changed.

## Next valid experiment
Capture full 120-way probabilities and all 24 legacy candidate scores on the same near-deadline prediction snapshot, with exact official snapshot timestamp and feature ranks. After settlement, run a frozen chronological replay:
1. Keep the existing six-ticket baseline.
2. Apply the training-fitted course-conditioned first-lane adjustment to all 120 trifecta probabilities.
3. Re-rank and select exactly 3 main + 3 backup tickets under a fixed duplicate/coverage rule.
4. Compare hit rate, uncapped ROI, ¥5,000 payout-capped ROI, daily/venue stability, and probability calibration on untouched later dates.

Until enough forward settled rows accumulate, the feature remains shadow-only.
