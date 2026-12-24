# Backup blend day-sensitivity audit — 2026-12-25

## Scope
- Recomputed from main predictions/results: Dec 18–24, 2026.
- 1,034 settled races with both current selected and stored baseline tickets present.
- Main three held fixed; k=1/k=2 substitute baseline backup slots, preserving six unique tickets.
- Gross returns only; refunds excluded.

## Daily paired outcomes
| Date | Races | Current ROI | k=1 ROI | k=2 ROI |
|---|---:|---:|---:|---:|
| Dec 18 | 98 | 69.39% | 130.78% | 128.98% |
| Dec 19 | 144 | 49.99% | 49.99% | 63.16% |
| Dec 20 | 168 | 66.35% | 63.17% | 56.29% |
| Dec 21 | 144 | 62.31% | 71.39% | 111.44% |
| Dec 22 | 144 | 84.38% | 78.50% | 55.63% |
| Dec 23 | 168 | 70.27% | 55.81% | 74.36% |
| Dec 24 | 168 | 61.65% | 60.63% | 59.13% |

## Leave-one-date-out sensitivity
Recalculate the aggregate after removing each full date:
| Removed date | k=1 ROI delta vs current | k=2 ROI delta vs current |
|---|---:|---:|
| Dec 18 | −2.85 pp | +3.64 pp |
| Dec 19 | +3.76 pp | +8.25 pp |
| Dec 20 | +4.47 pp | +12.62 pp |
| Dec 21 | +2.28 pp | +2.43 pp |
| Dec 22 | +4.70 pp | +15.03 pp |
| Dec 23 | +6.66 pp | +9.88 pp |
| Dec 24 | +4.06 pp | +11.16 pp |

## Findings
- k=1's aggregate ROI lead is fragile: removing Dec 18 reverses it. Its apparent edge is largely driven by one unusually favorable day.
- k=2 remains above current in all seven leave-one-date-out calculations, but the advantage shrinks from +8.94 pp overall to +2.43 pp when Dec 21 is removed, and +3.64 pp when Dec 18 is removed. The result is therefore sensitive to a few high-return days, even though it does not depend on only one date.
- k=2 did not outperform current every day: it was notably worse on Dec 20 and Dec 22. It also has lower aggregate hit rate (29.98% vs 31.24%).
- k=1's hit-rate difference is negligible (324 vs 323 hits); k=2 has fewer hits (310).
- These are seven dates only. Leave-one-date-out is a sensitivity check, not independent future validation. Gross ROI omits returned-lane refunds.

## Decision
No production adoption. k=1 is not a robust improvement; k=2 is the more credible high-payout challenger but still a higher-variance, loss-making strategy. Keep both as research-only candidates and require untouched future dates with refund-adjusted accounting before deciding.

## Data capture status
At the time of this audit, main predictions include 180 rows for Dec 25, but race_results has no Dec 25 results. The research shadow file still contains 113 Dec 24 races only; its evaluator reports zero new rows and does not account for refunds. The shadow workflow is manual-dispatch, not scheduled.
