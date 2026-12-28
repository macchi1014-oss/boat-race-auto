# Batch366: Full partial-course cohort stratified by actual top-level model version

## Source and join
- Prediction source: `data/predictions_probability_shadow.csv`, research branch SHA `74a5efb99740f7b2880b1aaa37bf00c9da582de0`.
- Outcome source: `data/race_results.csv`, main branch SHA `d9e845e228fec934ce3f3c2339e0a628b3900bb9`.
- Filter: `course_known_count` 1–5 inclusive; exact date + venue + race join.
- All 301 prediction rows matched a settled result.
- Six listed top-level tickets (3 main + 3 backup), ¥100 each, fixed ¥600 per race.

## Critical schema correction
Batch365's attempted full-cohort comparison against `pl_inference_*` fields was invalid: those fields are blank on 292 of 301 partial-course rows. They are not a second prediction set for the entire cohort. The actual prediction set to score is the top-level `main_candidates` / `backup_candidates`, stratified by top-level `model_version`.
- 239 rows use `pairwise_plackett_luce_2025_v1`.
- 62 rows use `pairwise_plackett_luce_2025_v1_partial_course_fallback_base`.
- The nine Batch364/365 divergent rows are the only subset in which separately populated base-PL inference tickets allow a direct same-race two-output comparison.

## Cohort results by actual model version
| Top-level model version | Races | Hits | Return | Stake | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|
| Standard PL v1 | 239 | 17 | ¥54,860 | ¥143,400 | 38.26% | −¥88,540 |
| Partial-course fallback base | 62 | 5 | ¥5,760 | ¥37,200 | 15.48% | −¥31,440 |
| Combined | 301 | 22 | ¥60,620 | ¥180,600 | 33.57% | −¥119,980 |

- Standard PL partial rows by known-course count: 1:55, 2:45, 3:44, 4:58, 5:37.
- Fallback rows by known-course count: 1:16, 2:9, 3:12, 4:13, 5:12.
- Top1 probability is present for all 239 standard-PL rows; it is blank for all 62 fallback rows.

## Interpretation
- On this historical partial-course cohort, the standard PL version's six-ticket ROI (38.26%) exceeded the fallback version's (15.48%). Both are strongly below break-even.
- This is a model-version-stratified observational comparison, not a randomized A/B test. The two versions may be assigned to different input conditions and dates; differences cannot be attributed solely to model quality.
- The fallback probability fields are absent, so fallback probability calibration cannot be assessed from this file.
- Batch365's statement that fallback had 22 hits versus base PL 1 hit across all 301 rows was an invalid comparison because it treated mostly blank inference columns as a second ticket set. The valid top-level model-version comparison above supersedes that interpretation. The nine-row dual-output replay remains valid only for its nine selected rows.

## Decision
**HOLD.** Do not promote fallback. Next, inspect the code path and assignment rule that chooses standard PL vs partial-course fallback, then design a fair matched/chronological comparison. No production changes.
