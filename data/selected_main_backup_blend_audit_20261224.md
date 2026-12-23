# Backup blend experiment with selected main held fixed — 2026-12-24

Research-only retrospective diagnostic. No production logic changed.

## Question

Can the current selected main three tickets be retained while blending the stored baseline backup list into the current selected backup list to recover higher-payout outcomes?

## Method

- Paired cohort: 698 races, Dec 18–22, matched by date, venue, and race number to stored results for Dec 18–21, plus official settlement for Dec 22.
- Hold the selected strategy's three main tickets fixed in every policy.
- Build three backup tickets by taking the first k baseline-backup tickets, then the first (3-k) current-selected backup tickets, deduplicating against the main list and each other. Fill any vacancies from the remaining ranked tickets of both lists.
- k=0 is current selected backup only; k=3 is stored baseline backup only.
- Six distinct ¥100 tickets per race. Refunds on Dec 22 accounted for per ticket.
- Hit means the winning combination appears in either the fixed main list or blended backup list; payout counted once per race.

## Results

| Baseline backup slots k | Hits / 698 | Hit rate | Return | ROI | Profit | High-payout hits (≥¥10,000) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 215 | 30.80% | ¥281,020 | 67.26% | -¥136,780 | 1 |
| 1 | 216 | 30.95% | ¥334,610 | 80.09% | -¥83,190 | 4 |
| 2 | 204 | 29.23% | ¥354,630 | 84.84% | -¥63,370 | 6 |
| 3 | 199 | 28.51% | ¥359,480 | 86.00% | -¥58,520 | 6 |

The main-list hits are unchanged at 159 for all four policies. The ROI gain comes from backup composition, not main-ticket changes. The k=1 blend has the highest overall hit rate; k=3 has the highest return and ROI, but gives up 16 hit races versus k=0. All four policies remain unprofitable.

## Chronological diagnostic split

This split was not pre-registered and is not a pristine holdout; both dates in the later segment have already been inspected in prior analyses.

| Segment | k | Races | Hits | Hit rate | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|
| Dec 18–20 | 0 | 410 | 115 | 28.05% | 61.33% | -¥95,130 |
| Dec 18–20 | 1 | 410 | 117 | 28.54% | 81.09% | -¥46,530 |
| Dec 18–20 | 2 | 410 | 107 | 26.10% | 76.08% | -¥58,850 |
| Dec 18–20 | 3 | 410 | 105 | 25.61% | 74.19% | -¥63,500 |
| Dec 21–22 | 0 | 288 | 100 | 34.72% | 75.76% | -¥41,650 |
| Dec 21–22 | 1 | 288 | 99 | 34.38% | 78.66% | -¥36,660 |
| Dec 21–22 | 2 | 288 | 97 | 33.68% | 97.37% | -¥4,520 |
| Dec 21–22 | 3 | 288 | 94 | 32.64% | 102.90% | +¥4,980 |

The best hit-rate choice differs from the best ROI choice, and the higher baseline-backup allocation improves ROI in the later two-day diagnostic while reducing hit rate. This may be payout concentration rather than a robust repeatable effect.

## Decision

**Research lead only; no adoption.** The experiment suggests a real trade-off: current backup ranks support hit frequency, while baseline backup ranks retain more high-payout outcomes. But the total cohort is only five days, the later segment is only two dates and already inspected, and the full-period policies are all negative. Do not select k=1, k=2, or k=3 as a live rule from this retrospective sample.

Next valid step: freeze a simple blend candidate (k=1 as hit-rate-oriented, k=2 as a compromise, k=3 as payout-oriented) and record it in shadow predictions on future dates without changing the live six tickets. Evaluate only after a sufficiently large untouched forward cohort, including daily drawdown and high-payout contribution.
