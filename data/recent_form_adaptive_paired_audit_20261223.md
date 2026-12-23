# Recent-form vs adaptive-profile paired audit — 2026-12-23

Research-only; no production logic changed.

## Purpose

Compare two existing shadow candidates against the same baseline six-ticket sets, using only races where:
- both shadow evaluation files contain the same race key;
- baseline main and backup tickets are identical across the two files;
- winning combination and payout match.

This removes 65 rows where the two shadow streams had different baseline tickets, avoiding a misleading paired comparison.

## Data

- Adaptive profile: `data/adaptive_profile_live_shadow_evaluation.csv`
- Recent form: `data/racer_trend_live_shadow_evaluation.csv`
- Exact matched cohort: 2,479 races, Dec 4–21.
- Baseline tickets are identical across both streams in every included row.
- Six tickets per race, ¥100 each.
- Train diagnostic: Dec 4–14 (1,581 races).
- Later-date diagnostic: Dec 15–21 (898 races). The later period is chronological, but not a pristine untouched holdout because the candidate weights had already been chosen before this audit.

## Paired results

| Period | Strategy | Hits | Hit rate | ROI | Profit |
|---|---|---:|---:|---:|---:|
| Dec 4–14 | Baseline | 261/1,581 | 16.51% | 66.91% | -¥313,860 |
| Dec 4–14 | Adaptive profile | 260/1,581 | 16.45% | 69.13% | -¥292,880 |
| Dec 4–14 | Recent form | 265/1,581 | 16.76% | 74.29% | -¥243,900 |
| Dec 15–21 | Baseline | 125/898 | 13.92% | 57.20% | -¥230,620 |
| Dec 15–21 | Adaptive profile | 129/898 | 14.37% | 65.79% | -¥184,340 |
| Dec 15–21 | Recent form | 126/898 | 14.03% | 63.66% | -¥195,810 |
| All | Baseline | 386/2,479 | 15.57% | 63.39% | -¥544,480 |
| All | Adaptive profile | 389/2,479 | 15.69% | 67.92% | -¥477,220 |
| All | Recent form | 391/2,479 | 15.77% | 70.44% | -¥439,710 |

### Paired hit changes vs baseline

| Period | Candidate | Candidate-only hits | Baseline-only hits | Net hit change |
|---|---|---:|---:|---:|
| Dec 4–14 | Adaptive | 7 | 8 | -1 |
| Dec 4–14 | Recent form | 10 | 6 | +4 |
| Dec 15–21 | Adaptive | 8 | 4 | +4 |
| Dec 15–21 | Recent form | 9 | 8 | +1 |
| All | Adaptive | 15 | 12 | +3 |
| All | Recent form | 19 | 14 | +5 |

## Return concentration check

The ROI advantage is not explained solely by the three largest winning payouts in each candidate stream:
- Dec 15–21 adaptive, after removing its own top three winning payouts: ¥258,500 return, versus baseline return excluding its own top three wins of ¥223,580.
- Dec 15–21 recent form, same calculation: ¥247,030 versus ¥223,580.

This is a sensitivity check, not proof of positive expected value. All candidates remain loss-making.

## Interpretation

1. Recent-form scoring has the strongest aggregate result in this exact matched cohort: +5 net hits and +7.05 ROI points vs baseline.
2. On the later Dec 15–21 segment, adaptive profile has the better hit-rate gain (+4 net hits, +0.45pp) and ROI gain (+8.59pp). Recent form adds only +1 net hit (+0.11pp), though ROI is +6.46pp.
3. The two methods have limited complementarity: in the full matched cohort, adaptive-only hits vs recent form = 11; recent-form-only hits vs adaptive = 13. In the later segment, 8 vs 5. This is too little evidence to justify a six-ticket blended portfolio, and simple fixed ticket mixing previously degraded hit rate.
4. The overall positive ROI deltas do not mean the strategy is profitable. The later segment remains at 57–66% ROI.

## Decision

- Do not adopt either candidate in production.
- Keep the existing adaptive and recent-form shadow streams separate.
- For the next prospective comparison, freeze the existing weights and require at least 300 additional exact-baseline-matched races across at least 10 settled dates.
- Report hit rate, ROI, paired-only hits, daily consistency, and return concentration. Do not optimize a blend on this sample.
