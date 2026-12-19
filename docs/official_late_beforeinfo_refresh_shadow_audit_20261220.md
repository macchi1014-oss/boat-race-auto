# Official late-beforeinfo refresh shadow audit — 2026-12-20

## Current report snapshot
Source: `data/official_beforeinfo_12_20_shadow.json` and `data/official_beforeinfo_12_20_shadow_history.csv`.

This is a research-only, paired shadow comparison. It does not alter live predictions or represent real wagers.

- Saved predictions considered: 2,040
- Snapshot-matched predictions: 1,773
- Historical qualifying shadow events: 253
- New events in the latest run: 0
- Unique races with a shadow event: 253
- Settled unique races: 252
- Invalid baseline ticket sets: 0
- Missing daily race data: 0
- Shadow scorer unavailable: 0

The policy uses the first complete six-boat NORMAL official exhibition-ST/time snapshot captured after the saved prediction, with 12–20 minutes remaining before the deadline. The official snapshot overrides course and exhibition time in the existing scorer. Exhibition ST is only a completeness gate, not a model feature.

## Paired latest-shadow-per-race result
Six distinct tickets per race, hypothetical stake ¥600.

| Policy | Races | Hits | Hit rate | Stake | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Saved baseline | 252 | 39 | 15.476% | ¥151,200 | ¥55,000 | 36.376% | -¥96,200 |
| Late snapshot refresh | 252 | 36 | 14.286% | ¥151,200 | ¥66,200 | 43.783% | -¥85,000 |

Paired differences, late refresh minus baseline:
- Hit rate: -1.190 percentage points
- ROI: +7.407 percentage points
- Profit: +¥11,200
- Tickets changed in 235 races
- Main axis changed in 74 races

## Interpretation
The late official snapshot materially changes ticket composition, but the current sample shows fewer hits. The ROI improvement is payout-sensitive and both policies remain deeply unprofitable. This is not evidence that late refresh is ready for deployment.

The evidence supports a narrower hypothesis: late official course/exhibition context can alter selection and may improve return distribution in some races, but the current scorer does not reliably improve hit rate. A separate review should test whether the changes are concentrated in specific course-change patterns, exhibition-time outliers, or axis changes, using frozen rules and date-level holdouts.

## Limitations and safeguards
- Use latest shadow event per race to avoid repeated snapshots inflating the sample.
- This is not a record of real-time wagering.
- Do not tune the policy on this same sample and then claim forward validation.
- Do not add exhibition ST as a model feature based on this report; it was only a completeness gate.
- No production model, ticket, or stake logic was changed.
- Latest report records zero newly observed events in this run; continue checking for later forward events.
