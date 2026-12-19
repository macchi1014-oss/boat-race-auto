# Frozen probability-model hybrid ticket comparison (2026-12-20)

## Scope and pairing
- Sources: `data/predictions.csv`, `data/predictions_probability_shadow.csv`, `data/race_results.csv`, `data/results_probability_shadow.csv`.
- Compared the same 2,326 settled races from 2026-12-05 through 2026-12-19, where both baseline and probability-shadow predictions and the settlement result were present.
- All policies use six unique trifecta tickets per race at ¥100 each (¥600 total).
- Payout is used only as the settlement label. Candidate lists are pre-race predictions.
- Probability model version: `pairwise_plackett_luce_2025_v1`, trained on 2025-01-01 through 2025-12-31 (54,815 training races; 822,225 pair rows).
- Research-only retrospective policy search. No live prediction logic or `main.py` changed.

## Direct model comparison

| Policy | Hits / 2,326 | Hit rate | ROI | High-payout races hit / 372 |
|---|---:|---:|---:|---:|
| Baseline six tickets | 415 | 17.84% | 62.42% | 13 |
| Probability shadow six tickets | 662 | 28.46% | 66.05% | 4 |

The probability model substantially raises ordinary exact-ticket hit rate and modestly raises ROI in this sample, but it captures fewer high-payout races. It should not replace the baseline as a universal policy.

## Hybrid six-ticket policies

Ticket ordering is the saved pre-race order: baseline main candidates followed by baseline backup candidates; probability main candidates followed by probability backup candidates. The hybrid first takes the specified number from the baseline list and the remainder from the probability list, removes duplicates, then fills any vacant slots from the probability list first (unless noted). Exactly six unique tickets are retained.

| Hybrid policy | Hits | Hit rate | ROI | High-payout hits |
|---|---:|---:|---:|---:|
| 5 baseline + 1 probability, then probability-first fill | 539 | 23.17% | 70.11% | 14 / 372 |
| 3 baseline + 3 probability, then probability-first fill | 663 | 28.50% | 70.89% | 8 / 372 |

The 5+1 policy is the more conservative compromise in this sample: versus baseline it adds 5.33 percentage points of hit rate, 7.69 points of ROI, and one high-payout hit. The 3+3 policy maximizes hit rate and has slightly higher ROI, but gives up five of the baseline's thirteen high-payout hits.

## Chronological stability check

| Period | Policy | Races | Hit rate | ROI | High-payout hits |
|---|---|---:|---:|---:|---:|
| Dec 5-12 | Baseline | 1,175 | 17.45% | 59.54% | 3 / 182 |
| Dec 5-12 | Probability | 1,175 | 29.02% | 67.99% | 2 / 182 |
| Dec 5-12 | Hybrid 5+1 | 1,175 | 22.98% | 67.78% | 4 / 182 |
| Dec 5-12 | Hybrid 3+3 | 1,175 | 29.19% | 70.43% | 3 / 182 |
| Dec 13-19 | Baseline | 1,151 | 18.25% | 65.37% | 10 / 190 |
| Dec 13-19 | Probability | 1,151 | 27.89% | 64.06% | 2 / 190 |
| Dec 13-19 | Hybrid 5+1 | 1,151 | 23.37% | 72.48% | 10 / 190 |
| Dec 13-19 | Hybrid 3+3 | 1,151 | 27.80% | 71.36% | 5 / 190 |

The 5+1 hybrid is notably more balanced across the two chronological blocks: its hit rate and ROI exceed the baseline in both blocks, and in the later block it matches the baseline's high-payout hits (10). The 3+3 hybrid also improves ordinary hit rate and ROI in both blocks, but its high-payout capture is weaker in the later block.

## Interpretation and caveats
1. This is a useful shadow result, not a validated deployment result. The 5+1 and 3+3 allocations were selected after examining this same 15-day sample; trying multiple splits introduces selection bias.
2. The two blocks are not independent external holdouts. They share the same frozen models, data pipeline, venues, and calendar period.
3. ROI remains below 100% for every policy. None is profitable under the simulated ¥600 per-race stake.
4. High-payout sample counts (372 total) are modest; one or two hits can materially move ROI.
5. The probability model is trained on 2025 data and has a frozen 26-feature specification. Input coverage, calibration, and inference parity still require separate validation before any production change.
6. The model's value appears complementary: it improves ordinary exact-ticket coverage, while the baseline still contributes important longshot coverage.

## Decision / next validation
- Keep both models in shadow; do not replace `main.py` or the live ticket policy.
- Register a prospective, frozen comparison before collecting the next block: baseline six, probability six, and the predeclared 5+1 hybrid.
- Evaluate at least 300 newly settled paired races across 15+ distinct dates, with no backfilling or policy retuning.
- Primary outcomes: exact six-ticket hit rate and ROI. Report high-payout capture (>= ¥10,000) separately, plus daily stability and unique ticket counts.
- Require a separate deployment review; no policy should be called profitable unless prospective ROI exceeds 100% with adequate uncertainty bounds.
