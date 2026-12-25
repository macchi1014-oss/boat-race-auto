# Batch 206 — Main/backup component and cross-model hybrid audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: 446 complete-course paired races with PL and baseline tickets available, same reused settled cohort as Batches 204–205. Exploratory only; not an independent holdout.

## Component-level results
Each component is three tickets per race, ¥300 nominal stake:
| Component | Hits | Hit rate | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|
| PL main | 106 | 23.77% | ¥101,420 | 75.80% | -¥32,380 |
| PL backup | 32 | 7.17% | ¥75,250 | 56.24% | -¥58,550 |
| Baseline main | 34 | 7.62% | ¥55,550 | 41.52% | -¥78,250 |
| Baseline backup | 39 | 8.74% | ¥161,800 | 120.93% | +¥28,000 |

PL main carries most of the PL model's hit volume. Baseline backup carries disproportionate return in this cohort. This does not prove baseline backup is generally profitable: only 446 paired rows, and a few payouts can dominate.

## Four six-ticket combinations
Nominal ¥600 stake per race:
| Main + backup | Hits | Hit rate | Return | Nominal ROI | Net |
|---|---:|---:|---:|---:|---:|
| PL main + PL backup | 138 | 30.94% | ¥176,670 | 66.02% | -¥90,930 |
| PL main + baseline backup | 128 | 28.70% | ¥251,020 | 93.80% | -¥16,580 |
| Baseline main + PL backup | 61 | 13.68% | ¥120,700 | 45.10% | -¥146,900 |
| Baseline main + baseline backup | 73 | 16.37% | ¥217,350 | 81.22% | -¥50,250 |

The PL-main + baseline-backup mix is the strongest tested combination in this reused cohort: it retains much of PL's hit rate and recovers substantially more return than PL-only. It remains below break-even on nominal six-ticket staking.

## Duplicate-ticket sensitivity
The PL-main + baseline-backup mix contains 158 repeated tickets across 446 races (0.354 duplicate tickets per race on average). If exact duplicates are deduplicated and only unique tickets are staked at ¥100 each, aggregate stake is ¥251,800 rather than ¥267,600; return remains ¥251,020, giving 99.69% ROI and -¥780 net. This accounting sensitivity is not equivalent to a six-distinct-ticket strategy. Replacing duplicate tickets would require candidate ranks beyond the currently stored top-three lists and must be tested separately.

The two components both hit the winner in 17 races; their union hit 128 races. The mixed portfolio therefore trades 10 hits versus PL-only for a ¥74,350 higher return in this sample.

## Decision
**Promising research candidate; HOLD from deployment.** Carry PL main + baseline backup into a preregistered forward shadow test, with explicit duplicate handling and fixed stake accounting. Do not change production or claim profitability. The cohort is reused from prior audits, small, and payout-sensitive; an untouched chronological test is required.
