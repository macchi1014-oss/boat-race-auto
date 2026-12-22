# Term Development and First-Axis Portfolio Shadow Tests — 2026-12-22

Research-only. No production prediction or ticket logic was changed.

## 1. Multivariate term-development model

### Method
- Source: 4,141 complete six-boat race groups, 24,846 racer-feature rows, and 39,572 official term-development rows.
- Effective-date cutoff: only term records effective on or before each race date.
- Chronological split: train 18 dates (2026-11-25–2026-12-12), validation 4 dates (2026-12-13–2026-12-16), final holdout 5 dates (2026-12-17–2026-12-21; 703 races).
- Compared baseline pre-race racer features, term-only features, and baseline plus term features.
- Median imputation, scaling, and model weights were fitted on training dates only. Regularization was selected on validation dates only.
- Outcome: pairwise finish-order ranking, not exact trifecta prediction or ROI.

### Final holdout results

| Model | Winner top-1 | Winner top-3 | Pairwise accuracy | Pairwise logloss |
|---|---:|---:|---:|---:|
| Baseline only | 47.23% | 77.10% | 65.77% | 0.61665 |
| Term only | 22.62% | 55.62% | 53.13% | 0.69043 |
| Baseline + term | 44.38% | 77.81% | 65.37% | 0.61749 |

Adding term features to the baseline reduced holdout top-1 by 2.85 percentage points, raised top-3 by 0.71 points, reduced pairwise accuracy by 0.40 points, and worsened pairwise logloss by 0.00084. The validation comparison also did not favor the combined model.

**Decision:** do not add the term features to the model yet. The univariate ability-change signal did not translate into a robust multivariate gain over existing pre-race features. It may still be worth testing more carefully selected course-specific signals, but this model version is not adopted.

## 2. Paired six-ticket first-axis swap test

### Rule tested
Keep the current first axis when it is lane 1. Otherwise, use the score-ranked runner-up as the selected first axis, then rebuild exactly six distinct trifecta tickets: three with the selected axis first and three with another first axis. Same hypothetical budget: ¥600 per race.

This is a retrospective paired test. The rule was proposed after inspecting the earlier first-axis diagnostic, so it is not an untouched holdout.

### Results

| Strategy | Races | Hits | Hit rate | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|
| Existing six tickets | 3,888 | 690 | 17.75% | ¥1,640,870 | 70.34% | -¥691,930 |
| Axis-swap six tickets | 3,888 | 661 | 17.00% | ¥1,680,990 | 72.06% | -¥651,810 |

- 2,770 races changed axis and ticket set; 1,118 lane-1-axis races were unchanged.
- Existing tickets hit without the candidate: 88 races.
- Candidate tickets hit without the existing set: 59 races.
- Candidate netted 29 fewer hit races, but returned ¥40,120 more, lifting ROI by 1.72 points.
- On the non-lane-1-axis subset, hit rate fell from 15.23% to 14.19%, while ROI rose from 67.12% to 69.54%.
- Both strategies remain substantially below break-even.

**Decision:** do not adopt the switch rule. The first-place-axis diagnostic was not enough to predict exact trifecta performance: the rebuilt portfolio lost hits, and the modest ROI lift does not compensate for the lower hit rate or negative return. Keep this as a shadow-only comparison.

## 3. Overall

The term multivariate model did not beat the baseline on the final holdout, and the axis-swap portfolio traded hit rate for a small retrospective ROI lift while remaining unprofitable. Neither candidate is promoted. Continue prospective shadow capture and require a larger out-of-sample sample before considering any model change.

All results are hypothetical backtests; they are not actual wagers or a guarantee of future performance.
