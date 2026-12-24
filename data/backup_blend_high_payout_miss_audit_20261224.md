# 2026-12-24 backup-blend shadow: high-payout miss audit

Research-only diagnostic. No live prediction logic changed.

## Cohort and method

- 113 shadow races captured on 2026-12-24, matched to official result rows by date, venue, and race number.
- High payout threshold: trifecta payout >= ¥10,000.
- 24 races met the threshold; their winning-payout sum was ¥578,500.
- Checked exact trifecta-ticket hits for current selected and baseline-backup blend policies k=1/2/3.
- Separately checked whether the winning first-place lane appeared as the first lane in any of the six tickets (three fixed main + three relevant backup tickets). This is only axis coverage, not an exact hit.

## Findings

- Exact high-payout hits: 0/24 for current, k=1, k=2, and k=3.
- Winning first-place lane was represented as a ticket axis:
  - Current selected: 8/24.
  - Main + baseline backup: 9/24.
  - Both sets: 6/24.
- Thus 15/24 high-payout races had a winning first-place lane absent from the current six-ticket axis set; 15/24 also absent from the main + baseline-backup axis set.
- Winning first-place lanes across the 24 high-payout races: lane 1: 1, lane 2: 7, lane 3: 5, lane 4: 3, lane 5: 5, lane 6: 3.
- The three highest payouts were ¥58,610 (venue 11 R8, 6-2-1), ¥54,450 (venue 19 R5, 5-1-2), and ¥53,260 (venue 9 R10, 2-3-6); none of the four policies covered the exact combination.

## Interpretation

This one-day sample does not support choosing k=1/2/3. All policies missed every >=¥10,000 outcome, and the axis audit suggests the miss mechanism is not merely backup ordering: in a substantial share of these races, the winner's first-place lane was absent from the six-ticket axis set itself. The baseline backup axis set recovered only one additional high-payout first-place lane relative to current selected.

This is diagnostic, not evidence that widening axes will improve ROI. Expanding axis coverage under a fixed six-ticket budget requires removing other combinations and may reduce ordinary hit rate. The next experiment should therefore test a predeclared, fixed-budget axis-diversification rule on untouched future dates, with paired hit rate, ROI, high-payout recall, and drawdown reported together.

## Decision

No adoption. Keep current production predictions unchanged. Continue collecting untouched shadow dates; do not optimize a venue-specific rule from this single-day sample.
