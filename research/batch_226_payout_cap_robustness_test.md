# Batch 226 — Payout-cap robustness and paired hit transitions

Date: 2026-12-27 (JST)
Source: main branch `data/official_beforeinfo_12_20_shadow_history.csv`; 15–20 minute paired cohort, n=199.
Research-only. No production code changed.

## Why this test

Batch224's +¥670 / 100.56% ROI was fragile under venue exclusion (Batch225). This batch measures whether the refreshed-backup policy has any signal beyond a handful of unusually large payouts by applying the same per-hit payout cap to both strategies. The cap is a diagnostic stress test, not a proposed betting rule.

## Paired hit transitions

| Outcome | Races |
|---|---:|
| Both baseline and hybrid hit | 32 |
| Baseline only | 10 |
| Hybrid only | 11 |
| Neither hit | 146 |

The hybrid gained one net hit (43 vs 42). This is a small difference: it added 11 hits but also lost 10 baseline hits.

## Capped-return stress test

Per-hit returned payout is capped at the listed amount for both strategies; stake remains ¥600 per race.

| Per-hit payout cap | Baseline ROI | Hybrid ROI | Difference |
|---:|---:|---:|---:|
| ¥1,000 | 30.64% | 31.54% | +0.90 pp |
| ¥2,000 | 44.49% | 45.63% | +1.14 pp |
| ¥3,000 | 51.17% | 54.67% | +3.50 pp |
| ¥5,000 | 56.88% | 63.73% | +6.85 pp |
| ¥10,000 | 57.46% | 72.69% | +15.23 pp |
| ¥20,000 | 57.46% | 84.90% | +27.44 pp |
| Uncapped | 57.46% | 100.56% | +43.10 pp |

This indicates that the advantage is not exclusively caused by the single largest payout: under a ¥5,000 cap, the hybrid still has a +6.85 percentage-point edge. However, both strategies remain deeply below break-even at conservative caps.

## Chronological and venue stress checks at ¥5,000 cap

| Cohort | n | Baseline hit / capped ROI | Hybrid hit / capped ROI |
|---|---:|---:|---:|
| Dec 8–17 | 96 | 18.75% / 49.39% | 19.79% / 44.44% |
| Dec 18–26 | 103 | 23.30% / 63.85% | 23.30% / 81.70% |
| Excluding venues 6, 18, 20 | 179 | 21.23% / 56.72% | 20.67% / 53.85% |
| All | 199 | 21.11% / 56.88% | 21.61% / 63.73% |

The capped advantage appears in the later chronological block but not the earlier block, and it disappears when venues 6, 18, and 20 are excluded. Therefore, it is still not venue-robust or temporally stable.

## Decision

**HOLD — weak positive signal under payout caps, but not a reliable edge.**

A useful nuance emerges: the backup refresh does not merely win because of one jackpot; there is a modest pooled advantage even at ¥5,000 per hit. But that advantage fails the venue-exclusion and early-period checks, and the net hit gain is only one race.

Keep the candidate in shadow research. Do not tune venue weights or payout rules to this sample. The next decisive test remains forward-only, with pre-declared metrics: hit-rate delta, capped ROI at ¥3,000/¥5,000, uncapped ROI, venue-stratified results, and performance across at least two independent chronological blocks.

No actual betting is represented. No profitability claim is made.
