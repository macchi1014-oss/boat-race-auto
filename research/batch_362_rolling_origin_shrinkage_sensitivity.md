# Batch362: Rolling-origin replication and shrinkage sensitivity

## Data gate
- Probability shadow: `52146b94d63d6721706ca73acc75516d30d60ab2` (3,372 rows; latest date Dec29, 216 rows)
- Results: `d9e845e228fec934ce3f3c2339e0a628b3900bb9` (5,418 rows; latest date Dec28, 180 rows)
- No Dec29 result rows were available; no newer shadow/result data than Batch361.
- Exact join: date + stadium_number + race_number.
- Filter: 0/6 course-known and model top1 lane=1, actual outcome is whether winner's first lane was 1.
- Joined sample: 344 races, Dec5–28.

## Rolling-origin folds
All rates and venue counts are estimated only from each fold's training period. Holdout dates follow the training cutoff. Venue estimate uses (venue wins + k × global training rate)/(venue n + k).

| Fold | Train | Test | Test n | Raw Brier | Global Brier | Venue k=20 Brier |
|---|---|---|---:|---:|---:|---:|
| F1: train ≤ Dec14; test Dec15–20 | 166 | 64 | 64 | 0.29779 | 0.23748 | **0.23419** |
| F2: train ≤ Dec18; test Dec19–22 | 211 | 125 | 125 | 0.27597 | 0.21488 | **0.21155** |
| F3: train ≤ Dec20; test Dec21–28 | 230 | 114 | 114 | 0.26631 | 0.21643 | **0.21528** |

| Fold | Venue k=10 Brier | k=20 Brier | k=40 Brier |
|---|---:|---:|---:|
| F1 | **0.23289** | 0.23419 | 0.23542 |
| F2 | **0.21139** | 0.21155 | 0.21240 |
| F3 | 0.21716 | 0.21528 | **0.21495** |

Log-loss showed the same direction: raw model worse than global constant in all folds; venue shrinkage modestly better than global in all folds. The best prior strength varied by fold (k=10 in F1/F2, k=40 in F3), so no single k is established.

## Interpretation
1. The raw `top1_probability` is poorly calibrated for this conditional subset in all three chronological folds.
2. A simple global historical rate is a much stronger baseline than raw probabilities here.
3. Venue shrinkage improves on the global rate slightly in all three folds, but the absolute improvement is small.
4. The folds overlap in training/holdout dates and are not independent replications. Sample sizes are modest and outcomes are clustered by date/venue. Do not interpret these three rows as three independent confirmations.
5. This is conditional probability calibration only; it does not establish ticket hit rate, payout, or ROI and does not imply changing ticket selection.

## Decision
**HOLD.** No production calibration, venue weights, or ticket changes. Next useful test requires a later unseen cohort and/or more non-overlapping chronological windows. Keep Dec29 k=2 frozen tickets unchanged until actual results arrive.
