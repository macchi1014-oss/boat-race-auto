# Batch 249 — Prediction-time legacy score reserve test

Date: 2026-12-27 (JST)

## Research question
Can the model preserve one backup with a prediction-time score rule, rather than choosing the retained ticket using future official odds? This tests whether the lowest-scoring legacy backup among the original three can serve as a longshot reserve.

## Source data and eligibility
- Official odds snapshots: `data/official_trifecta_odds_snapshots.jsonl`, SHA `307de4337a9d1e4a24279fbabdbe86becc06e6b2`
- Predictions: `data/predictions.csv`, SHA `1bb60f7e21aa23348780f9b1ee5df783087c2414`
- Settled results: `data/race_results.csv`, SHA `40aec79876d589c180e15110240a5266eb0c04c9`

Eligibility exactly reproduces the locked official-odds audit: verified 120-combination odds, prediction timestamp <= odds capture < close, odds capture within 0–15 minutes of deadline, six original tickets, settled result. Naive timestamps are parsed as JST (+09:00). Eligible sample: 1,606 races across 22 dates (Dec 5–26). Exclusions: odds before prediction 1,602; missing prediction/result 11; outside 15-minute window 6.

## Frozen selection rules
All policies preserve the three original main tickets and add the two shortest-odds combinations not present in the original six. The one retained original backup differs:
1. **Rank-first baseline:** retain original backup[0] (Batch 247/248 reference).
2. **Weakest legacy-score reserve:** recompute each backup's legacy score using only prediction-time `evaluation_details`. For each lane, sum the stored weighted points across available metrics. Score each trifecta as 3×first-lane points + 2×second-lane points + 1×third-lane points. Retain the lowest-scoring of the three original backups.
3. **Strongest legacy-score diagnostic:** same calculation, retain the highest-scoring original backup. This is a diagnostic, not a longshot-reserve proposal.

No result or payout is used to choose the retained backup. Official odds are used only for the two added combinations, as in the locked prior experiment.

## Overall results

| Retained backup rule | Hits | Hit rate | ROI | Profit |
|---|---:|---:|---:|---:|
| Rank-first | 528 | 32.88% | 75.30% | -¥238,030 |
| Lowest legacy score | 517 | 32.19% | 75.31% | -¥237,950 |
| Highest legacy score (diagnostic) | 525 | 32.69% | 76.61% | -¥225,400 |

The lowest-score reserve differs from rank-first by only +¥80 total return and -0.69 percentage points hit rate. Paired date-cluster bootstrap (20,000 resamples, 22 date clusters), lowest-score vs rank-first:
- Uncapped ROI delta: +0.01pp; 95% interval [-6.89, +6.29]pp.
- ¥5,000 per-hit cap ROI delta: -0.43pp; interval [-4.07, +3.55]pp.
- ¥1,000 cap ROI delta: -1.01pp; interval [-2.52, +0.58]pp.

Thus there is no evidence that retaining the weakest legacy score improves the overall return.

## Longshot retention

| Winning payout threshold | Rank-first | Lowest-score reserve |
|---:|---:|---:|
| ¥5,000+ | 17 / 450 | 18 / 450 |
| ¥10,000+ | 5 / 243 | 6 / 243 |
| ¥20,000+ | 0 / 123 | 1 / 123 |

Paired transitions for the six-ticket set: both capture 483 winning combinations; rank-first only 45; lowest-score only 34; neither 1,044. The lowest-score rule gains one ¥20,000+ winner but gives up more ordinary hits than it gains.

## Chronological split

First 11 dates (n=768):
- Rank-first: 29.69% hit, 83.65% ROI.
- Lowest-score reserve: 29.43% hit, 82.52% ROI.

Last 11 dates (n=838):
- Rank-first: 35.80% hit, 67.65% ROI.
- Lowest-score reserve: 34.73% hit, 68.70% ROI.

The small return difference changes direction across the split and is not robust.

## Decision
**HOLD.** A prediction-time score is a cleaner and more causally valid reserve criterion than selecting the retained ticket by future odds, but the lowest-score rule did not materially improve performance. It slightly improved the count of high-payout winners while reducing total hits; the trade-off is not statistically resolved. Do not adopt it.

The highest-score diagnostic produced a somewhat higher pooled ROI, but the result is exploratory and does not support a longshot-reserve interpretation. It requires a separately pre-registered forward test before any consideration.

## Next step
Do not search more score cutoffs on this same holdout. Add a research-only field that stores each backup's full composite score and its rank at prediction time, then prospectively compare the frozen rank-first and lowest-score reserve policies on newly captured, settled races. Keep production tickets unchanged until a genuinely forward, adequately sized test shows stable hit-rate and ROI gains.
