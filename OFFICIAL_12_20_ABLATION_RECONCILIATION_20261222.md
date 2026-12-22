# Official 12–20 Minute Ablation — Corrected Paired Recalculation (2026-12-22)

## Correction notice

This replaces the earlier interpretation of this report. The prior CSV/JSON count discrepancy was due to reading a stale checked-in CSV instead of the latest workflow output. A later CI run regenerated all rows from archived snapshots and saved the outputs as artifact `official-beforeinfo-ablation-output` (artifact ID `17559378358`, seven-day retention).

A further audit found that earlier history rows retained treatment picks produced before the preview-field leakage fix. Recomputing only the control arm was insufficient. The generator has now been corrected to rebuild **all four paired arms for every historical row** from the same clean race input and exact saved snapshot. All 19 ablation/capture tests passed on the corrected revision.

## Verified data integrity

- Saved prediction races: 2,328
- Unique ablation races: 344
- Settled races: 343
- All four ablation arms recomputed: 344
- Missing race data: 0
- Scorer unavailable: 0
- Recompute unavailable: 0
- Paired variant coverage: 344
- Evaluation window: 12–20 minutes before deadline
- Six distinct trifecta tickets per race; hypothetical stake ¥600

## Corrected results

| Variant | Races | Hits | Hit rate | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|
| Saved live baseline (descriptive only) | 343 | 59 | 17.20% | ¥88,710 | 43.11% | -¥117,090 |
| Recomputed control (no official fields) | 343 | 50 | 14.58% | ¥85,880 | 41.73% | -¥119,920 |
| Exhibition time only | 343 | 54 | 15.74% | ¥153,730 | 74.70% | -¥52,070 |
| Course number only | 343 | 50 | 14.58% | ¥85,880 | 41.73% | -¥119,920 |
| Both fields | 343 | 54 | 15.74% | ¥153,730 | 74.70% | -¥52,070 |

The saved live baseline is reported separately because it follows the original live input path; causal feature comparisons use the recomputed control against the treatments.

## Paired ticket-set changes

- Recomputed control vs exhibition-only: 335 of 343 ticket sets changed; 8 were identical.
- Both variants hit in 31 races.
- Control-only hits: 19.
- Exhibition-only hits: 23.
- Net hit difference: +4 for exhibition-only.
- Exhibition-only returned ¥67,850 more than recomputed control on the same 343 races.
- The three largest exhibition-only returns accounted for 49.8% of its total return.

This is a promising signal for continued shadow testing, but the ROI remains below break-even and is materially payout-concentrated.

## Interpretation limits

- Course-only exactly matches recomputed control across all 343 settled races; both exactly matches exhibition-only. This is expected because the current scorer does not use `course_number` as a scoring metric.
- The earlier course-only result that differed from control is superseded; it came from stale treatment picks and must not be interpreted.
- The exhibition-only improvement is a retrospective paired result, not proof of future profitability or a reason to alter live predictions.
- Exhibition start timing is not used as a model feature.
- No production prediction logic, live scoring, or staking policy changed.

## Next step

Continue a prospective, frozen shadow comparison for exhibition time, with payout concentration and daily dispersion reported alongside hit rate and ROI. Do not promote the feature until a materially larger out-of-sample sample demonstrates stable improvement.
