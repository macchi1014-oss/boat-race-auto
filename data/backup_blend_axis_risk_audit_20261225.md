# Backup blend axis-risk audit — 2026-12-25

## Scope
- Paired settled predictions/results, Dec 18–24, 2026.
- 1,034 races with stored baseline main and backup tickets.
- Six distinct tickets per policy; current main three are held fixed.
- Gross payouts; refunds excluded.

## Winning-axis coverage
A race is counted as axis-covered when at least one of the six tickets starts with the actual winning first-place lane.

| Policy | Winning first-place lane covered |
|---|---:|
| Current selected | 882 / 1,034 (85.3%) |
| k=1 | 878 / 1,034 (84.9%) |
| k=2 | 855 / 1,034 (82.7%) |
| k=3 | 808 / 1,034 (78.1%) |

As more baseline backup slots are used, exact hit return improves in this retrospective window, but the winning first-place lane is represented less often. This is a real coverage trade-off, not a pure improvement.

## Exact-hit overlap
- Current selected hits: 323.
- Additional hits not covered by current selected: k=1 adds 13, k=2 adds 10, k=3 adds 3.
- The current portfolio hit set is not fully nested inside each blended portfolio because replacing and deduplicating backup tickets changes the final three backup combinations.

## High-payout rescues
Among the six races with payout ≥¥10,000 hit by k=2 or k=3, five were not hit by current selected:
- Dec 18, venue 13 R6: 4-6-1, ¥21,410.
- Dec 18, venue 13 R8: 3-6-5, ¥12,280.
- Dec 18, venue 24 R4: 2-3-1, ¥10,150.
- Dec 19, venue 17 R2: 2-6-1, ¥15,700.
- Dec 21, venue 6 R10: 6-2-4, ¥38,700.
- Dec 23, venue 15 R6: 1-5-4, ¥17,580 (also hit by current selected, not a rescue).

These examples show the benefit of alternate first axes and broader combinations, but they are only a handful of events. They do not establish a stable rule.

## Interpretation and decision
- k=2's higher gross ROI comes with a 2.6 percentage-point reduction in winning-axis coverage versus current selected.
- k=3 reduces winning-axis coverage by about 7.2 points versus current.
- The payout gain is concentrated: k=2's top five winning payouts account for 22.7% of total return; k=3's account for 23.4%.
- Therefore k=2 should not be interpreted as an across-the-board better backup strategy. It is a higher-variance portfolio that trades away coverage for a chance to capture larger alternative-axis outcomes.
- **No production adoption.** Keep current and k=1/k=2 as frozen shadow candidates; prioritize monitoring first-axis coverage, exact hits, ≥¥10,000 recall, payout concentration, and drawdown on untouched future dates.
