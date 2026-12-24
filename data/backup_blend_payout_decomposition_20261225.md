# Backup blend payout decomposition — 2026-12-25

## Data boundary
- Main-branch predictions/results joined on exact date, venue, and race keys.
- Settled window: 2026-12-18 through 2026-12-24.
- 1,034 paired races where stored baseline main and backup tickets are present; 57 other settled races in this window have no baseline fields and are excluded.
- All rows were predicted before close; six distinct tickets per policy.
- Gross ROI uses ¥600 stake/race and excludes returned-lane refunds.
- Dec 25 has 180 prediction rows but no settled results yet. The live shadow file currently contains only 113 captured Dec 24 races; it does not yet contain Dec 25.

## Fixed-main decomposition
All four tested portfolios retain exactly the same current-selected main three tickets. Thus main hits and main returns do not change:
- Main hits: 245 / 1,034
- Main return: ¥223,060

| Policy | Backup-only hit races | Backup-only return | Total hit races | Total return |
|---|---:|---:|---:|---:|
| Current selected backups | 78 | ¥187,520 | 323 | ¥410,580 |
| k=1 baseline backup slot | 79 | ¥207,580 | 324 | ¥430,640 |
| k=2 baseline backup slots | 65 | ¥242,980 | 310 | ¥466,040 |
| k=3 baseline backup slots | 55 | ¥228,720 | 300 | ¥451,780 |

## Payout distribution
| Policy | Under ¥1,000 | ¥1,000–4,999 | ¥5,000–9,999 | ¥10,000–19,999 | ¥20,000+ |
|---|---:|---:|---:|---:|---:|
| Current selected | 192 | 123 | 7 | 1 | 0 |
| k=1 | 193 | 121 | 7 | 2 | 1 |
| k=2 | 189 | 108 | 7 | 4 | 2 |
| k=3 | 186 | 102 | 6 | 4 | 2 |

Top-five winning payouts account for 11.5% of current-selected return, 14.9% of k=1, 22.7% of k=2, and 23.4% of k=3.

## Interpretation
- Since main tickets are fixed, every difference comes from backup composition.
- k=1 adds one backup-only hit over current, with ¥20,060 more backup return. This is the most plausible hit-rate-preserving blend in this retrospective sample.
- k=2 has 13 fewer backup-only hit races than current, but ¥55,460 more backup return. Its ROI advantage is driven by a handful of larger payouts rather than broad hit-frequency improvement.
- k=3 loses 23 backup-only hits versus current and returns ¥41,200 more from backups; it is more concentrated still.
- k=2 and k=3 each capture six payouts of at least ¥10,000, compared with one for current selected. But these counts are small and the five largest payouts provide roughly 23% of their total return.
- This is not evidence that k=2 is a stable value policy. A small number of large payouts can reverse the ordering on a short window. The seven-day period is retrospective and includes a partial Dec 18 cohort.

## Decision
- No production adoption.
- Keep current selected, k=1, and k=2 frozen in prospective shadow evaluation; k=3 is lower priority because it gives up more hits without beating k=2 on return.
- Next validation must use untouched future dates, exact pre-close snapshots, fixed six-ticket portfolios, and official returned-lane refund corrections. Evaluate hit rate, ROI, high-payout recall, payout concentration, and drawdown together.
