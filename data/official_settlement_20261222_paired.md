# 2026-12-22 official result paired comparison

## Method
- 144 predictions from the frozen `data/predictions.csv` snapshot (generated 07:01:02 JST).
- Official trifecta combinations and payouts transcribed from the BOAT RACE official payout page.
- Same 144 races evaluated pairwise: selected tickets (`main_candidates` + `backup_candidates`) versus the stored baseline candidates (`baseline_main_candidates` + `baseline_backup_candidates`).
- Six tickets per race, ¥100 each. Return-boat refunds applied ticket-by-ticket for every combination containing the returned lane.
- Returned boats verified: Shimonoseki 1R lane 2; Ashiya 6R lane 1.
- This is a single-day retrospective paired test, not a forward multi-day validation.

## Results
| Metric | Selected | Baseline |
|---|---:|---:|
| Distinct race hits | 58/144 (40.28%) | 30/144 (20.83%) |
| Main hits | 39 | 17 |
| Backup hits | 19 | 13 |
| Return | ¥76,310 | ¥45,030 |
| Refund | ¥1,000 | ¥400 |
| Effective stake | ¥85,400 | ¥86,000 |
| ROI | 89.36% | 52.36% |
| Profit | ¥-9,090 | ¥-40,970 |

## Interpretation
- Selected minus baseline: 28 distinct race hits, ¥31,280 return, 37.00 percentage points ROI, and ¥31,880 profit.
- The selected model is ahead the stored baseline on this date; both are below break-even by ROI.
- Venue breakdown is retained in the companion JSON report; venue samples are only 12 races each and should not be used to create venue-specific rules.
- No same-day outcomes were used as features; no production files or code were changed.

## Sources
- Official BOAT RACE payout table: https://www.boatrace.jp/owpc/pc/race/pay?hd=20261222
- Shimonoseki 1R return lane 2: https://boaters-boatrace.com/race/shimonoseki/2026-12-22/1R/race-result
- Ashiya 6R return lane 1: https://boaters-boatrace.com/race/ashiya/2026-12-22/6R/race-result
