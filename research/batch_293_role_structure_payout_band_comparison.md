# Batch 293 — Role-specific ticket structure: payout-band comparison

## Purpose
Compare the three already-frozen role-specific ticket-ordering variants on the same 461-race holdout (2026-12-18 through 2026-12-27). This is a diagnostic readout, not a new model selection exercise. Payout bands are defined by the actual winning trifecta payout, not by predicted odds.

## Holdout summary
All variants use six hypothetical ¥100 tickets per race (¥600 stake). Same 461-race paired holdout and same baseline reference.

| Policy | Hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|
| Baseline | 85 | 18.44% | ¥157,550 | 56.96% | -¥119,050 |
| Role-specific (0.5/0.5/1.0) | 101 | 21.91% | ¥157,590 | 56.97% | -¥119,010 |
| Fixed first-lane allocation (0/0.5/1.0) | 95 | 20.61% | ¥158,680 | 57.37% | -¥117,920 |
| Pair-direction constrained (0/0.5/0.75) | 87 | 18.87% | ¥159,980 | 57.84% | -¥116,620 |

## Actual payout-band decomposition

| Policy | Actual winning payout band | Races | Baseline hits | Candidate hits | Baseline return | Candidate return |
|---|---|---:|---:|---:|---:|---:|
| Role-specific | ¥10,000+ | 75 | 2 | 1 | ¥34,790 | ¥12,240 |
| Role-specific | Under ¥10,000 | 386 | 83 | 100 | ¥122,760 | ¥145,350 |
| Fixed first-lane | ¥10,000+ | 75 | 2 | 1 | ¥34,790 | ¥17,580 |
| Fixed first-lane | Under ¥10,000 | 386 | 83 | 94 | ¥122,760 | ¥141,100 |
| Pair-direction constrained | ¥10,000+ | 75 | 2 | 2 | ¥34,790 | ¥34,790 |
| Pair-direction constrained | Under ¥10,000 | 386 | 83 | 85 | ¥122,760 | ¥125,190 |

## Interpretation
- Role-specific ordering has the strongest hit-rate lift (+16 hits vs baseline), but its gain is concentrated below ¥10,000 (+17 hits) while it misses one of the two ¥10,000+ outcomes captured by baseline. High-payout return falls by ¥22,550.
- Fixed first-lane allocation moderates the hit-rate lift (+10 hits) but still misses one ¥10,000+ outcome. Its under-¥10,000 band adds 11 hits; total return is only ¥1,130 above baseline.
- Pair-direction constraint nearly returns to baseline hit rate (+2 hits), but preserves both ¥10,000+ hits and all of that band’s return. It adds ¥2,430 return under ¥10,000 and has the highest total return among the three candidates, though still far below break-even.
- These results clarify the trade-off: preserving pair-direction structure appears to protect the high-payout tail, while more aggressive role-specific reordering increases ordinary-payout hits. The current six-ticket policy cannot claim both improvements at once.

## Limits
- Only 461 holdout races across 10 dates; payout-band counts are small, especially the 75 races in the ¥10,000+ band.
- The role weights were selected using training dates only, but the holdout is one short chronological period. Band breakdown is descriptive and not an independent confirmation.
- All policies have ROI below 58%; none is profitable in this cohort.
- This is a retrospective shadow comparison, not live prospective validation. The high-payout band is an outcome-defined diagnostic slice, not a feature available at prediction time.

## Decision
**HOLD — no production adoption.** Do not choose pair-direction just because it preserves two high-payout hits in this small sample, and do not choose role-specific solely for its higher hit rate. Keep all three as research references. The next useful experiment is a pre-specified hybrid that reserves a baseline-like high-payout-diversity ticket while applying role-specific ordering to the remaining slots; it must be evaluated on a fresh forward cohort with frozen rules before any adoption discussion.
