# Backup blend paired uncertainty check — 2026-12-25

## Scope and method
- 1,034 paired settled races from Dec 18–24, 2026, with both selected and stored-baseline ticket fields present.
- Current selected main three held fixed; k=1 and k=2 replace backup slots with stored baseline backups, deduplicating to six tickets.
- Gross returns only; refunds excluded.
- Paired race-level bootstrap with 10,000 resamples, fixed deterministic seed. Intervals are descriptive, not a prospective test; races are resampled independently and date-level dependence is not modeled.

## Observed totals
| Policy | Hits | Hit rate | Gross return | Gross ROI | ≥¥10k hits |
|---|---:|---:|---:|---:|---:|
| Current | 323/1,034 | 31.24% | ¥410,580 | 66.18% | 1 |
| k=1 | 324/1,034 | 31.33% | ¥430,640 | 69.41% | 3 |
| k=2 | 310/1,034 | 29.98% | ¥466,040 | 75.12% | 6 |

## Paired bootstrap 95% intervals for differences vs current
| Comparison | Hit-rate difference | Gross ROI difference |
|---|---:|---:|
| k=1 − current | −0.87 to +1.06 percentage points | −37.22 to +85.73 percentage points |
| k=2 − current | −2.71 to +0.19 percentage points | −50.84 to +179.96 percentage points |

## Interpretation
- k=1's observed +1 hit in 1,034 races is too small to distinguish from noise.
- k=2's observed ROI lead is highly payout-sensitive: its paired interval is extremely wide and includes substantial underperformance as well as outperformance.
- The intervals are wide because a small number of large payouts dominate returns. The high-payout hit counts (1, 3, 6) reinforce that concentration.
- This is not evidence that k=2 has a stable positive expected return. All three policies remain negative in aggregate.

## Prospective data status
- Main predictions.csv contains 180 predictions for Dec 25, but race_results.csv contains no Dec 25 settlements yet.
- The research shadow capture and evaluation files still contain only 113 races from Dec 24; the latest evaluation JSON reports new_rows_added: 0 and refunds_accounted: false.
- The shadow workflow is manual-dispatch, not scheduled. Therefore Dec 25 is not yet a prospective shadow comparison.

## Decision
No production adoption. Continue to treat k=1 as a near-neutral hit-rate challenger and k=2 as a high-variance payout challenger. A decision requires untouched future dates, refund-adjusted returns, and enough high-payout events to test concentration risk.
