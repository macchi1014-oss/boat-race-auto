# 2026-12-22 official result recovery and prediction settlement

- Scope: all 144 predictions recorded for 2026-12-22 in `data/predictions.csv` on `research/multi-team-pilot`.
- Result source: BOAT RACE official payout list for 2026-12-22: https://www.boatrace.jp/owpc/pc/race/pay?hd=20261222
- Official page states 12 venues; 144 race result rows were transcribed and joined by stadium number and race number.
- All 144 prediction rows matched one official result row; no missing join keys.
- Evaluation: 3 main + 3 backup combinations, ¥100 each per combination (nominal ¥600/race).
- Main hits: 39/144 (27.08%); payout return ¥33,390.
- Backup hits: 19/144 (13.19%); payout return ¥42,920.
- Combined distinct race hits: 58/144 (40.28%); no race hit in both groups.
- Combined payout return: ¥76,310.
- Two races had a return boat: Shimonoseki 1R (lane 2) and Ashiya 6R (lane 1). The prediction tickets containing the returned lane were treated as refunded: ¥600 + ¥400 = ¥1,000.
- Effective stake after refunds: ¥85,400 (nominal ¥86,400).
- Combined ROI after refunds: 89.36%; net result: -¥9,090.
- Main effective stake: ¥42,700; ROI 78.20%.
- Backup effective stake: ¥42,700; ROI 100.52%.
- No model or production-code changes were made. This is a one-day recovered settlement, not evidence of a stable model improvement and not a reason to adopt a new rule.
- Important limitation: the result rows were transcribed from the official payout table; retain the official source link for audit. Do not treat the recovered results as pre-race inputs or use them for training features for this same date.
