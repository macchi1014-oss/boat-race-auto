# Batch 228 — One-slot backup blend replay

Date: 2026-12-27 (JST)
Source: research branch `data/backup_blend_live_shadow_evaluation.csv`; paired 334 races across Dec 24–26.
Research-only. No production code changed.

## Question

Can one alternative backup candidate improve the current selected three-backup set without replacing all three backups? The test retains all three fixed main tickets and uses the first candidate from `k1_backup` plus the first two distinct tickets from `selected_backup`, filling from the selected list in order. Every race retained exactly six distinct tickets (three fixed main + three backup); ¥600 total stake per race.

This is an offline replay of candidates already captured in the shadow dataset. It is not a forward test, and no selection rule was tuned on these 334 results.

## Results

| Policy | Hit rate | Gross ROI | Profit |
|---|---:|---:|---:|
| Current selected 3 backups | 32.93% (110/334) | 76.14% | -¥47,810 |
| One alternative + two current backups | 32.04% (107/334) | 87.63% | -¥24,790 |
| Full k1 backup set | 31.44% (105/334) | 83.90% | -¥32,270 |

The one-slot blend preserved most of the current hit rate (down 0.90 percentage points) while lifting gross ROI by 11.49 points. It gained 2 races that current missed but lost 5 races that current hit (105 both hit, 5 current-only, 2 blend-only, 222 neither).

All six tickets were distinct in every race. The alternative candidate was already present in the current selected backup list in 97/334 races; in those rows this substitution does not create a new ticket, so the observed policy change is concentrated in the remaining rows.

## Payout-cap and daily robustness

| Cohort | Current hit / ROI | One-slot blend hit / ROI | One-slot blend ROI capped at ¥5,000 |
|---|---:|---:|---:|
| Dec 24 (n=113) | 36.3% / 71.2% | 35.4% / 66.4% | 66.4% |
| Dec 25 (n=118) | 30.5% / 75.3% | 29.7% / 114.7% | 76.3% |
| Dec 26 (n=103) | 32.0% / 82.6% | 31.1% / 79.9% | 79.5% |
| All (n=334) | 32.93% / 76.14% | 32.04% / 87.63% | 73.96% |

The uncapped ROI advantage is largely concentrated on Dec 25. With a ¥5,000 per-hit cap, the blend is slightly worse overall (73.96% vs current 75.38%). Refunds are not accounted for in this dataset, so all ROI figures are gross.

## Decision

**HOLD — not a hit-rate improvement.** The one-slot blend is a useful candidate for a controlled forward shadow test because it reduces the gross loss in this short replay, but it loses three net hits and its capped ROI does not beat the current policy. Given the user's priority of hit-rate stability first, do not replace the current backup policy.

Next experiment: keep the one-slot blend as a shadow comparator only, run on new chronological race keys with fixed six-ticket portfolios, and compare hit rate, uncapped ROI, capped ROI (¥3,000/¥5,000), venue spread, and payout concentration. Require at least two independent forward blocks before adoption.

No actual betting is represented. No profitability claim is made.
