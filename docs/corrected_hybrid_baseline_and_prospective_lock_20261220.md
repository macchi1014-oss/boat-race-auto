# Corrected baseline vs probability hybrid and prospective lock (2026-12-20)

## Important correction to the prior comparison
The earlier report `probability_baseline_hybrid_forward_research_20261220.md` treated `predictions.csv:main_candidates/backup_candidates` as the baseline for all 2,326 paired races. That was not strictly correct: from 2026-12-18 onward, the live selection code had already switched some races to the probability model. The CSV retains the original rank-model picks in `baseline_main_candidates` and `baseline_backup_candidates` for those rows. The comparison below uses those explicit baseline fields where present, and the legacy `main_candidates/backup_candidates` only where `selection_model` is blank (the earlier rank-model period). This corrects the baseline and hybrid totals.

## Paired sample
- Same 2,326 races from 2026-12-05 through 2026-12-19 with baseline prediction, probability shadow prediction, and settled result.
- Explicit saved baseline fields: 242 races (2026-12-18/19); legacy rank-model picks: 2,084 races with blank `selection_model`.
- Six unique tickets per race at ¥100 each; ¥600 assumed stake.
- Winning combination and payout are evaluation labels only.

## Corrected results

| Policy | Hits / 2,326 | Hit rate | ROI | High-payout hits / 372 |
|---|---:|---:|---:|---:|
| Corrected rank baseline six | 386 | 16.60% | 64.46% | 17 |
| Probability shadow six | 662 | 28.46% | 66.05% | 4 |
| Frozen hybrid 5+1 | 520 | 22.36% | 72.53% | 18 |

Hybrid construction:
1. Take the first five tickets from the baseline's saved main-then-backup ordering.
2. Add the first ticket from the probability model's saved main-then-backup ordering.
3. Deduplicate while preserving order.
4. Fill any remaining slot from the probability list first, then baseline list, until six unique tickets are present.

The corrected hybrid gains 5.76 percentage points in hit rate, 8.07 points in ROI, and one high-payout hit over the corrected baseline in this retrospective sample. It still has ROI below 100%, so it is not profitable.

## Chronological check

| Period | Policy | Races | Hit rate | ROI | High-payout hits |
|---|---|---:|---:|---:|---:|
| Dec 5-12 | Baseline | 1,175 | 17.45% | 59.54% | 3 / 182 |
| Dec 5-12 | Probability | 1,175 | 29.02% | 67.99% | 2 / 182 |
| Dec 5-12 | Hybrid 5+1 | 1,175 | 22.98% | 67.78% | 4 / 182 |
| Dec 13-19 | Baseline | 1,151 | 15.73% | 69.49% | 14 / 190 |
| Dec 13-19 | Probability | 1,151 | 27.89% | 64.06% | 2 / 190 |
| Dec 13-19 | Hybrid 5+1 | 1,151 | 21.72% | 77.39% | 14 / 190 |
| Dec 5-17 | Baseline | 2,027 | 16.77% | 62.25% | 12 / 326 |
| Dec 5-17 | Probability | 2,027 | 28.32% | 66.18% | 4 / 326 |
| Dec 5-17 | Hybrid 5+1 | 2,027 | 22.55% | 70.71% | 13 / 326 |

The hybrid is better than the corrected baseline in both chronological blocks, but these remain retrospective blocks from the same pipeline and period, not an untouched external test. The 5+1 policy was selected after examining the sample, so prospective confirmation is essential.

## Prospective registration: start 2026-12-20
At registration time, 168 paired predictions for 2026-12-20 were already saved before their close times; none of the 168 had a settled result in `race_results.csv`. All 168 had an explicit saved baseline candidate set and a probability-shadow candidate set. The live selected picks matched the probability shadow on all 168, while the saved baseline fields differed from the shadow on all 168. The course-known count was zero for all 168, so this is a clean baseline-vs-probability candidate pair for this date.

Freeze the following policy without further tuning:
- Baseline comparator: six saved rank-model tickets from `baseline_main_candidates` followed by `baseline_backup_candidates`.
- Probability comparator: six saved probability tickets from `predictions_probability_shadow.csv`.
- Hybrid: exact 5+1 construction above.
- Stakes: six unique tickets x ¥100 = ¥600 per race for each policy.
- Start date: 2026-12-20. Do not backfill dates before 2026-12-20 into the prospective primary result.
- Minimum endpoint: at least 300 newly settled eligible paired races across 15 or more distinct dates.
- A race is eligible only if both baseline and probability candidate lists were recorded before the closing time and all three policies can be reconstructed as six unique tickets.
- Keep every eligible race; do not remove venues, lanes, race-number bands, or losing days after seeing results.
- Primary metrics: exact six-ticket hit rate and ROI, paired per-race hit difference, paired return difference.
- Secondary metrics: high-payout capture (payout >= ¥10,000), unique-ticket count, daily stability, course-known count, and missing-input rates.
- Report all-race and high-payout outcomes separately. Do not use payout or result information to alter predictions or ticket construction.
- No mid-test tuning, model retraining, or rule changes. If a pipeline/model version changes, stop and start a separately labeled cohort.
- Deployment gate: prospective ROI must be assessed with uncertainty bounds and risk review; a positive hit-rate difference alone is not sufficient. ROI below 100% remains unprofitable.

## Current status
- 2026-12-20 eligible paired forecasts registered: 168.
- Settled prospective outcomes: 0 at the time of this audit.
- Remaining to minimum sample: at least 132 additional eligible settled races, with at least 15 distinct dates overall.
- No code or production logic changed by this research note.
