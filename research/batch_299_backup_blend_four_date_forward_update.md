# Batch 299 — Backup blend four-date prospective shadow update

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only; no live prediction or ticket changes.

## Current forward-shadow sample
The committed `data/backup_blend_live_shadow_evaluation.json` now reports:
- 591 captured race records;
- 112 new rows added by the latest evaluation refresh;
- 462 settled paired races evaluated across Dec 24–27;
- gross returns only; returned-lane refunds are not accounted for.

Do not interpret 112 new rows as 112 additional settled evaluations: the evaluated sample is 462, and 591 captured records exceed it by 129. The exact disposition of unmatched/unsettled records should be exposed by a future diagnostic.

## Frozen portfolio comparison
All policies use six distinct ¥100 tickets per race and identical paired settled race keys.

| Policy | Hits | Hit rate | Gross return | Gross ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Current selected | 150/462 | 32.47% | ¥209,370 | 75.53% | -¥67,830 |
| Baseline backup slot 1 | 145/462 | 31.39% | ¥234,310 | 84.53% | -¥42,890 |
| Baseline backup slots 1–2 | 135/462 | 29.22% | ¥220,250 | 79.46% | -¥56,950 |
| Baseline backup slots 1–3 | 119/462 | 25.76% | ¥194,990 | 70.34% | -¥82,210 |

## Paired daily view: current vs baseline backup slot 1

| Date | Races | Current hits | Slot-1 hits | Current gross return | Slot-1 gross return | Slot-1 return delta |
|---|---:|---:|---:|---:|---:|---:|
| Dec 24 | 113 | 41 | 40 | ¥48,260 | ¥45,010 | -¥3,250 |
| Dec 25 | 118 | 36 | 34 | ¥53,290 | ¥75,740 | +¥22,450 |
| Dec 26 | 103 | 33 | 31 | ¥51,040 | ¥47,380 | -¥3,660 |
| Dec 27 | 128 | 40 | 40 | ¥56,780 | ¥66,180 | +¥9,400 |

Slot 1 returned more than current on 2 of 4 days (Dec 25 and Dec 27), and less on 2 days (Dec 24 and Dec 26). Its aggregate gross return advantage is ¥24,940 (+9.00 ROI percentage points), but it has five fewer winning races. One date (Dec 25) contributes ¥22,450 of the aggregate return advantage, so the observed edge is concentrated.

## Interpretation
- Slot 1 is currently the strongest backup-blend challenger by gross ROI, but it is not a hit-rate improvement.
- Slots 1–2 have lower hit rate than both current and slot 1, and their gross ROI remains below slot 1.
- Slots 1–3 are worst on both hit rate and gross ROI in this forward sample.
- All four policies remain loss-making before refund adjustments.
- Refunds are not accounted for, so no policy can be assessed on final net return from this file alone.
- The four-date shadow sample is too short to establish a stable expected advantage.

## Decision
**HOLD — keep all policies in research-only shadow. No production adoption.**

Keep current selected as the production baseline. Keep slot 1 as the primary challenger, with slots 1–2 as a higher-variance secondary comparator. Do not change ticket counts, weights, or backup selection during the forward comparison.

## Next validation gates
1. Continue frozen, same-key prospective capture over additional untouched dates.
2. Report exact record accounting: captured, newly appended, matched to settled results, rejected, duplicate, and still pending/unsettled.
3. Add official returned-lane refund amounts and compare net ROI, not only gross ROI.
4. Compare hit rate, net ROI, daily consistency, payout concentration, and drawdown together.
5. Do not reconsider adoption until at least 20 untouched settled dates and a refund-adjusted evaluation are available.
