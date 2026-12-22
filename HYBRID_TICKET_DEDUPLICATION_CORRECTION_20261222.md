# Hybrid Ticket Deduplication Correction — 2026-12-22

This addendum corrects the hybrid ROI denominator in `PAIRED_LIVE_VS_BASELINE_AUDIT_20261222.md`.

## Why a correction was needed

The initial hybrid calculation combined current main tickets with saved baseline backup tickets but charged six tickets (¥600) on every race. In **139 of 554 races**, one or more tickets overlapped between those two groups. Counting the duplicate ticket as a separate purchase overstated the hybrid stake and understated ROI.

The corrected calculation removes duplicate combinations before counting stake. Each distinct trifecta ticket costs ¥100. Hit rate remains race-based: a race is a hit if at least one distinct ticket matches the winning trifecta.

## Corrected same-race comparison

| Metric | Current six | Baseline six | Hybrid: current main + baseline backup |
|---|---:|---:|---:|
| Races | 554 | 554 | 554 |
| Distinct tickets | 3,324 | 3,324 | 3,145 |
| Average tickets/race | 6.00 | 6.00 | 5.68 |
| Hits | 157 | 86 | 144 |
| Hit rate | 28.34% | 15.52% | 25.99% |
| Stake | ¥332,400 | ¥332,400 | ¥314,500 |
| Return | ¥204,710 | ¥244,470 | ¥275,520 |
| ROI | 61.59% | 73.55% | **87.61%** |
| Net | -¥127,690 | -¥87,930 | -¥38,980 |

The hybrid is the best of these three on ROI and return, and reduces the loss, but it is still below break-even. It also uses fewer than six distinct tickets per race on average, so it is not a like-for-like six-ticket budget comparison.

## Date-wise corrected hybrid

| Date | Races | Distinct tickets | Hit rate | Stake | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-18 | 98 | 559 | 28.57% | ¥55,900 | ¥75,700 | 135.42% | +¥19,800 |
| 2026-12-19 | 144 | 813 | 24.31% | ¥81,300 | ¥51,550 | 63.41% | -¥29,750 |
| 2026-12-20 | 168 | 945 | 23.21% | ¥94,500 | ¥51,060 | 54.03% | -¥43,440 |
| 2026-12-21 | 144 | 828 | 29.17% | ¥82,800 | ¥97,210 | 117.40% | +¥14,410 |

The hybrid beat break-even on two dates and lost on two. Four dates do not establish stable positive returns.

## Decision

Keep this as a **shadow-only candidate**. It is the strongest hybrid in this small paired retrospective sample, but it must be tested prospectively with deduplicated ticket counts, a fixed budget rule, and more dates. No production logic or stake settings were changed.
