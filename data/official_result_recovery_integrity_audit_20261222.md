# 2026-12-22 recovered-result integrity audit

## Scope
Research-only integrity check of the 144 prediction rows for 2026-12-22 in `data/predictions.csv` on `research/multi-team-pilot`. No prediction inputs or model logic were changed.

## Prediction-row checks
- Rows for 2026-12-22: 144.
- Unique (date, stadium_number, race_number) keys: 144; duplicate keys: 0.
- Venue coverage: 12 venues, exactly 12 races each (stadium codes 1, 2, 6, 7, 8, 9, 11, 16, 19, 20, 21, 23).
- Each row contains exactly 3 main and 3 backup combinations.
- All six combinations are distinct within each race; no duplicate ticket within either group and no main/backup overlap.
- All rows use selection_model `pairwise_plackett_luce_2025_v1`.
- All 144 predictions share generated_at `2026-12-22 07:01:02`.

## Refund verification
The official BOAT RACE payout page marks Shimonoseki 1R and Ashiya 6R as return-boat races. Independent race-result pages identify the returned boats as:
- Shimonoseki 1R: lane 2 returned; actual finish 1-4-6; trifecta payout ¥1,470.
- Ashiya 6R: lane 1 returned; actual finish 4-2-5; trifecta payout ¥700.

The returned lanes and the 3-ticket / 2-ticket refund treatment used in the prior settlement report are consistent with the six stored predictions in those races (Shimonoseki: all six include lane 2; Ashiya: four include lane 1). Therefore effective stake reduction of ¥1,000 is supported.

## Settlement status
The prior settlement figures remain unchanged: 39 main hits, 19 backup hits, 58 distinct race hits; total return ¥76,310; nominal stake ¥86,400; refunds ¥1,000; effective stake ¥85,400; ROI 89.36%; net -¥9,090.

## Limitations and decision
This validates row integrity, ticket structure, and the two refund adjustments. It does not independently re-transcribe and re-score all 144 official result combinations, and one day's result is not evidence of durable prediction improvement. Keep this as a research-only evaluation; do not update production `race_results.csv`, training inputs, or production logic from this audit alone.

## Sources
- Official BOAT RACE payout list: https://www.boatrace.jp/owpc/pc/race/pay?hd=20261222
- Shimonoseki 1R result and returned lane 2: https://boaters-boatrace.com/race/shimonoseki/2026-12-22/1R/race-result
- Ashiya 6R result and returned lane 1: https://boaters-boatrace.com/race/ashiya/2026-12-22/6R/race-result
