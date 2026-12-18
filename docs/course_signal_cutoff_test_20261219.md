# Course signal cutoff test: 10 / 5 / 1 minute (2026-12-19)

## Method
- Source files: `data/racer_history.csv`, `data/second_gen_hierarchical_st_combo.csv` (`base_only` rows).
- Target race course snapshot was eligible only if all six racers had unique course numbers 1–6 and each snapshot was recorded at least the stated number of minutes before deadline.
- Cutoff 0 means any valid pre-deadline snapshot.
- Chronological date split across the 1,934 paired races: training dates 2026-11-25 to 2026-12-10 (1,551 races), holdout dates 2026-12-11 to 2026-12-18 (383 races).
- For each cutoff, weights were selected only on complete-course training races by hit rate, ROI as tie-break. Holdout was not used for tuning.
- Each evaluated policy generated six trifecta tickets (assumed ¥600/race). Course-specific win rates used only racer history from earlier calendar dates and Bayesian shrinkage.
- Incomplete/too-late course snapshots fall back to baseline and are not included in the complete-course subgroup comparison below.

## Complete-course holdout results

| Snapshot cutoff | Complete holdout races | Coverage of all 383 holdout races | Baseline hit rate | Course model hit rate | Baseline ROI | Course model ROI | High-payout hits: baseline → model |
|---|---:|---:|---:|---:|---:|---:|---:|
| Any pre-deadline (0 min) | 317 | 82.8% | 22.40% | 34.07% | 70.96% | 103.90% | 2 → 2 |
| At least 1 min before | 247 | 64.5% | 20.24% | 30.77% | 72.35% | 97.02% | 2 → 2 |
| At least 5 min before | 47 | 12.3% | 17.02% | 38.30% | 76.24% | 125.32% | 1 → 1 |
| At least 10 min before | 14 | 3.7% | 28.57% | 35.71% | 212.86% | 97.26% | 1 → 0 |

## Training-selected weights
- 0 min: course-order weight 0.4, racer course-rate weight 0.2; train n=371.
- 1 min: 0.4 and 0.2; train n=290.
- 5 min: 0.5 and 0.2; train n=119.
- 10 min: 0.5 and 0.2; train n=38.

## Interpretation
1. The 1-minute cutoff retains a meaningful sample (247 holdout races, 64.5% coverage) and still improves hit rate by 10.53 percentage points over the same six-ticket baseline. ROI improves from 72.35% to 97.02%, but remains below break-even.
2. The 5-minute result looks strong but has only 47 holdout races and cannot support a stable conclusion.
3. The 10-minute result has only 14 holdout races; the ROI and high-payout results are unstable and the course model is worse on ROI. Do not claim 10-minute predictive value from this sample.
4. High-payout hit counts do not improve at 0- or 1-minute cutoffs. Preserve the existing longshot/backup pathway.
5. These are reconstructed six-ticket shadow tests, not a replay of the live ticket selector, and all ROI figures assume ¥100 per ticket. No odds-aware optimization was applied.

## Decision
- The most useful next evidence target is a larger sample of full six-racer snapshots captured at least 1 minute before deadline.
- Keep 0/1-minute course model in shadow only. Do not adopt 5/10-minute weights due small samples.
- Continue measuring high-payout capture separately and do not replace the existing longshot coverage.
- No production prediction, ticket, stake, or `main.py` changes were made.
