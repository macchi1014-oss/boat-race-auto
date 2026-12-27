# Batch 323 — paired rank-baseline comparison by course-count bucket

## Scope and immutable inputs
This is a paired, race-key-level retrospective comparison using predictions and settled outcomes stored in `main`. Each model is evaluated on the exact same race, exact same winning trifecta, ¥100 per ticket, six tickets (¥600/race).
- Probability predictions: `data/predictions_probability_shadow.csv`, blob SHA `ad7a2309b7b2b27a5fd9021850fb683a9ae7831b`
- Live predictions with preserved rank baseline: `data/predictions.csv`, blob SHA `f697a89f4e443045e8f9dc19bf88bd3559be2836`
- Settled probability-shadow outcomes: `data/results_probability_shadow.csv`, blob SHA `0e4f14ab7c64a29727eacd750642c6ff88119af7`
- `main.py` selector source SHA: `fb4249eaa9437c7883ddfbad23abf6767a83a79d`
- Baseline rows were joined on date/venue/race and required exact `generated_at` equality with the probability prediction. 1,742/1,743 populated baseline rows matched generated_at; the remaining one row was excluded by exact equality.
- 1,537 races had probability prediction, populated baseline tickets, and a settled result; after requiring exact `generated_at` equality, 1,536 races remained in the paired analysis. Period: Dec18–27, 2026 (10 dates).
- Course count uses the stored pre-race `course_known_count`. 1–5 bucket is the production fallback branch and its tickets exactly equal rank baseline.

## Paired results
| Course count | Races | Model | Hits | Hit rate | Return | Stake | ROI | Profit |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| 0/6 | 208 | Probability | 65 | 31.25% | ¥95,820 | ¥124,800 | 76.78% | −¥28,980 |
| 0/6 | 208 | Rank baseline | 37 | 17.79% | ¥64,020 | ¥124,800 | 51.30% | −¥60,780 |
| 6/6 | 1,150 | Probability | 377 | 32.78% | ¥492,600 | ¥690,000 | 71.39% | −¥197,400 |
| 6/6 | 1,150 | Rank baseline | 189 | 16.43% | ¥482,910 | ¥690,000 | 69.99% | −¥207,090 |
| 1–5/6 | 178 | Current fallback | 35 | 19.66% | ¥58,250 | ¥106,800 | 54.54% | −¥48,550 |
| 1–5/6 | 178 | Rank baseline | 35 | 19.66% | ¥58,250 | ¥106,800 | 54.54% | −¥48,550 |

## Paired race outcomes
| Course count | Probability-only hit | Baseline-only hit | Both hit | Neither hit | Ticket sets changed |
|---|---:|---:|---:|---:|---:|
| 0/6 | 41 | 13 | 24 | 130 | 208 |
| 6/6 | 258 | 70 | 119 | 703 | 1,140 |
| 1–5/6 | 0 | 0 | 35 | 143 | 0 |

- 0/6: probability tickets produce 28 net additional hit races (41 vs 13); hit-rate advantage +13.46 percentage points; ROI advantage +25.48 points.
- 6/6: probability tickets produce 188 net additional hit races (258 vs 70); hit-rate advantage +16.35 points; ROI advantage +1.41 points.
- 1–5/6: current selector is literally the baseline ticket set, so this is a routing/control confirmation, not a model-vs-model experiment.

## Payout-cap sensitivity
Returns were recalculated with each race's payout capped at ¥10,000; stake unchanged.
| Course count | Probability ROI uncapped → cap | Baseline ROI uncapped → cap |
|---|---:|---:|
| 0/6 | 76.78% → 76.78% | 51.30% → 51.30% |
| 6/6 | 71.39% → 70.46% | 69.99% → 59.28% |

The 0/6 advantage is not explained by a single payout above ¥10,000. In 6/6, the probability model's capped ROI advantage widens because the baseline return is more affected by large payouts.

## Daily consistency (10 dates)
- 0/6: probability hit rate was higher on 8 dates and tied on 2; ROI was higher on 8 dates and lower on 2.
- 6/6: probability hit rate was higher on all 10 dates; ROI was higher on 6 dates and lower on 4.
- Both models remain below 100% aggregate ROI in both buckets. No bucket produced positive total profit.
- The 0/6 bucket is smaller and uneven by day (5–36 races/day); the 6/6 bucket is larger (85–144 races/day). Ten dates are still a short window.

## Interpretation
1. The paired evidence supports retaining the probability model in both 0/6 and 6/6 buckets for shadow comparison: it raises hit rate materially against the same-time rank baseline in both.
2. The 0/6 bucket shows the larger aggregate ROI improvement (+25.48 pp), and that edge survives the ¥10,000 payout cap. This is a useful signal, but not proof of stable positive expected value.
3. The 6/6 bucket's uncapped ROI gain is small (+1.41 pp); its capped comparison is more favorable (+11.18 pp). Payout distribution and additional dates matter before any selector decision.
4. The 1–5 fallback remains appropriate as a conservative control in this dataset: current tickets are identical to rank baseline, and the previous separate bucket audit showed poor historical results for this route. Do not alter it from this test.
5. This is retrospective shadow comparison, not a fully prospective blind test. Rows are only those with populated same-time baseline tickets and settled results; it is not the full 3,828-row probability prediction set. Exact-time matching and immutable blob hashes reduce, but do not eliminate, historical-data and cohort-selection limitations.

## Decision
**HOLD production selector unchanged; continue frozen shadow validation.** Do not switch the 0/6 or 6/6 routing on these ten dates alone. Accumulate another independent date window, preserve same-time baseline tickets, and repeat paired results, daily stability, and payout-cap checks. No production files, weights, ticket selection, staking, or schedule changed.
