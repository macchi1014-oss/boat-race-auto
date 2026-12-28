# Batch363: Correction and reliability diagnosis for 0/6 lane-1 top1 probabilities

## Important correction
Earlier summaries used the phrase "overconfidence" for the 0/6 subset. That was incorrect. In the matched sample, the model's top1_probability is substantially **below** the observed win rate: the model is underestimating the probability that its lane-1 top pick wins. This artifact corrects that interpretation.

## Data
- Shadow branch: `research/multi-team-pilot`
- Shadow SHA: `74a5efb99740f7b2880b1aaa37bf00c9da582de0`
- Results SHA: `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- Exact join by date + stadium_number + race_number.
- Filter: course_known_count=0, top1_lane=1, settled outcome available.
- n=344 (Dec5–28). Dec29 results still absent.

## Reliability by predicted-probability bin
| Model probability bin | n | Mean model p | Actual lane-1 win rate |
|---|---:|---:|---:|
| 0.2–0.3 | 47 | 26.77% | 57.45% |
| 0.3–0.4 | 116 | 35.23% | 62.07% |
| 0.4–0.5 | 110 | 44.11% | 68.18% |
| 0.5–0.6 | 54 | 54.80% | 75.93% |
| 0.6–0.7 | 17 | 63.69% | 94.12% |

Pooled mean predicted probability: 41.39%.
Observed outcome frequency: 67.15% (231/344).
The underprediction direction appears in every bin with sufficient observations; bins are descriptive, not independent validation cohorts.

## Interpretation
- This is a conditional slice: model top pick is lane 1 and all six course fields are missing.
- Within this slice, top1_probability is systematically too low, not too high.
- The simple global training-rate and venue-shrinkage baselines in Batch361/362 outperform raw probability on Brier and log loss because they correct this conditional calibration offset.
- Do not extrapolate this correction to other predicted top lanes or course-known masks. Other groups have different sample sizes and calibration patterns.
- This does not demonstrate better ticket hit rate or ROI.

## Decision
**HOLD.** The research hypothesis should be phrased as "conditional underestimation / calibration offset for 0/6 lane-1 top1 predictions." Continue out-of-time tests before any production adjustment. No model, ticket-selection, or stake changes.
