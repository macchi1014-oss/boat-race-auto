# December 23 paired live-prediction audit (2026-12-25)

Research-only evaluation of the 2026-12-23 rows currently stored on `main` in `data/predictions.csv` and `data/race_results.csv`.

## Cohort integrity

- 168 prediction rows for 2026-12-23.
- 168 matching settled result rows joined by exact `date|stadium_number|race_number`.
- All 168 predictions were generated before their recorded `closed_at`.
- No missing or duplicate race keys in this paired cohort.
- Each strategy uses six distinct ¥100 tickets per race (¥600/race).
- Gross ROI; refund adjustments are not represented in the result CSV and are not included.

## Paired strategy results

Main three tickets are fixed to the current selected main set. Backup blend variants take the first k baseline-backup tickets, then fill remaining positions from selected-backup tickets, deduplicating and keeping six distinct tickets.

| Strategy | Hits / 168 | Hit rate | Return | ROI | Profit | ≥¥10k hits |
|---|---:|---:|---:|---:|---:|---:|
| Current selected 3+3 | 55 | 32.74% | ¥70,830 | 70.27% | -¥29,970 | 0 |
| Stored baseline 3+3 | 25 | 14.88% | ¥44,760 | 44.40% | -¥56,040 | 1 |
| Selected main + k=1 baseline backup | 54 | 32.14% | ¥56,260 | 55.81% | -¥44,540 | 0 |
| Selected main + k=2 baseline backup | 53 | 31.55% | ¥74,950 | 74.36% | -¥25,850 | 1 |
| Selected main + k=3 baseline backup | 52 | 30.95% | ¥69,820 | 69.27% | -¥30,980 | 1 |

## Interpretation

- Current selected tickets beat stored baseline by 30 hit races, +17.86 percentage points hit rate, +¥26,070 gross return, and +25.87 percentage points gross ROI on this date.
- Among backup blends, k=2 had the highest gross return and ROI, while current selected 3+3 had the most hits.
- All strategies were loss-making. High-payout capture was very limited: one ≥¥10,000 hit for baseline/k=2/k=3, and none for current selected or k=1.
- This is one new date (168 races), not sufficient to adopt a strategy or establish a stable edge. The result should be appended to the multi-date shadow series, but this file-based retrospective is not a replacement for the separate frozen shadow capture.
- No production logic was changed.

## Decision

No adoption. Keep current production unchanged. Add 2026-12-23 as a separate paired diagnostic date for selected-vs-baseline and backup-blend research. Continue untouched future-date validation and track hit rate separately from high-payout recall, gross/net ROI, refunds, and drawdown.
