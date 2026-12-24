# Daily walk-forward axis-diversification audit (2026-12-25)

Research-only re-read of `data/second_gen_ticket_axis_walkforward.json`. This is a separate evaluation window from `second_gen_ticket_axis_forward_validation.json`; do not merge their aggregates.

## Protocol flags recorded in source

- Strict prior-calendar-date training only.
- Policy selected using prior settled races only.
- Policy frozen for the full target date.
- Pre-race ticket inputs only; payouts used as outcome labels.
- 2,071 unique source races, no duplicate race keys; 1,915 walk-forward target races over 26 dates (2026-11-26 through 2026-12-21).

## Aggregate paired comparison

| Policy | Hits / 1,915 | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Daily walk-forward selected | 379 | 19.79% | ¥806,610 | 70.20% | -¥342,390 |
| Baseline | 361 | 18.85% | ¥769,380 | 66.96% | -¥379,620 |
| Difference | +18 | +0.94 pp | +¥37,230 | +3.24 pp | +¥37,230 |

The daily selected policy chose three axes on all 26 target dates. Relative to baseline, selected policy had higher daily return on 14 dates, lower on 9, tied on 3. Hit count was higher on 11 dates, lower on 8, tied on 7.

## Recent subperiod diagnostic

For 2026-12-13 through 2026-12-21 (9 dates, 464 races):
- Selected policy return difference vs baseline: +¥12,480.
- Hit difference: +11.
- Daily return was higher on 7 dates and lower on 2.
- Daily hit count was higher on 6 dates, lower on 2, tied on 1.

This supports the idea that a diversified backup-axis portfolio can improve hit frequency and modestly improve gross ROI in this particular daily walk-forward dataset. However, the absolute ROI is still only 70.20% overall and 65.24% in the recent 464-race holdout in the companion audit; it remains materially loss-making. It is not a production-ready result.

## Why no adoption

A separate fixed train/test selection file, `data/second_gen_ticket_axis_forward_validation.json`, selected baseline on its training window and therefore retained baseline in the test. That is a different protocol/window and its test result did not establish an adoptable axis rule. The discrepancy is a reminder that policy selection is sensitive to training window and target-date protocol.

The 2026-12-24 live shadow is also not a clean forward confirmation of this specific axis-count policy: it compares backup blends and had zero exact hits among 24 high-payout races.

## Decision

Keep production unchanged. Treat three-axis backup diversification as a promising hit-rate/ROI research candidate only. Continue paired, untouched future-date testing, including high-payout recall, refunds, ROI, and drawdown; require results to survive multiple new dates before any adoption discussion.
