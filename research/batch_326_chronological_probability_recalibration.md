# Batch 326 — chronological out-of-sample probability recalibration test

## Purpose
Test whether the Batch325 top-1 underconfidence can be corrected without looking ahead. This is a research-only probability calibration experiment. It does not alter ticket ranks, selected combinations, stakes, or live code.

## Frozen inputs
- `data/predictions_probability_shadow.csv` on main: SHA `ad7a2309b7b2b27a5fd9021850fb683a9ae7831b`
- `data/results_probability_shadow.csv` on main: SHA `0e4f14ab7c64a29727eacd750642c6ff88119af7`
- Exact race-key join: date + stadium_number + race_number.
- Available joined 0/6 and 6/6 records: 3,204 (0/6 561; 6/6 2,643), 23 dates (Dec5–27).
- Chronological expanding-window evaluation: first five dates used as initial training; each subsequent date is test-only, and the calibration fit for a test date uses only earlier dates. Test covers Dec10–27 (18 distinct dates).
- Fit separate logistic recalibration maps for 0/6 and 6/6, and separately for top-1 win probability and six-ticket exact-trifecta probability. Mapping: sigmoid(A + B × logit(raw probability)). Parameters are refit using only prior-date rows in the same course-count bucket.
- No probability threshold, ticket rank, or betting selection is changed.

## Out-of-sample results

### Top-1 win probability
| Bucket | Test races | Raw mean probability | Calibrated mean | Observed win rate | Raw Brier | Calibrated Brier | Raw log loss | Calibrated log loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0/6 | 437 | 37.86% | 50.28% | 50.80% | 0.24958 | 0.23362 | 0.69342 | 0.65948 |
| 6/6 | 2,124 | 48.12% | 59.84% | 59.27% | 0.23437 | 0.22180 | 0.66095 | 0.63482 |

Both buckets improve on both proper scoring metrics in this chronological test. Mean calibrated probability is close to the observed win rate. This supports further testing of top-1 calibration, but does not prove that ticket-selection performance or ROI improves.

### Six-ticket exact-trifecta probability
| Bucket | Test races | Raw mean probability | Calibrated mean | Observed hit rate | Raw Brier | Calibrated Brier | Raw log loss | Calibrated log loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0/6 | 437 | 25.83% | 27.90% | 29.75% | 0.20313 | 0.20303 | 0.59573 | 0.59469 |
| 6/6 | 2,124 | 32.68% | 33.22% | 32.67% | 0.21313 | 0.21302 | 0.61623 | 0.61589 |

Six-ticket recalibration produces only marginal score changes. Do not treat this as a meaningful operational gain.

## Important limitations
1. These are historical expanding-window test results from the existing shadow dataset, not a new prospective holdout. Repeated calendar dates and changing source coverage remain limitations.
2. Each test date is evaluated with a map trained only on earlier dates; no same-date outcomes are used in that date's fit. The first five dates are warm-up and are excluded from reported test metrics.
3. Calibration affects probability values only. Since the map is monotone within each bucket, it preserves within-bucket top-1 ordering; it cannot create a better racer ranking by itself.
4. Top-1 calibration target (winner of the race) and six-ticket calibration target (at least one exact trifecta hit) are different events and must remain separate.
5. This test did not calculate trifecta ROI for an alternate ticket selector because no ticket selection was changed.

## Decision
**Top-1 calibration: advance to another shadow-only prospective check.**
**Six-ticket calibration: no meaningful gain demonstrated; keep raw probability for now.**
Do not modify production. Next, freeze the top-1 calibration method and parameters using only data available before a new forward window, then evaluate calibration drift and whether any downstream ranking/ticket use adds value. Keep a raw-probability control. No production files, model weights, ticket selection, staking, or schedule changed.
