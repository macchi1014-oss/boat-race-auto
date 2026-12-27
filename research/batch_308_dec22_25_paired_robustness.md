# Batch 308 — Dec22–25 paired robustness and payout-cap sensitivity

## Decision

The selected ticket set's hit-rate advantage is consistent across all four dates and remains visible after capping race-level returns at ¥10,000. This reduces the likelihood that the observed ROI gap is explained only by one extraordinary payout. However, the selected set remains unprofitable in this sample, the window is only four dates, and one date (Dec25) has lower selected ROI than baseline. Continue shadow validation; do not promote or alter production.

## Inputs

Same immutable source set and reconstruction method as Batch307:
- Predictions CSV SHA: `a153ae8029811d4ba244c99a67b5f156bd86cd1c`
- Results CSV SHA: `fbf977225009e0bb803b47fe58630637b07d385b`
- Snapshot blob SHAs:
  - Dec22 `895156ded43bbcdee5ff18523bc6a8594f47ae38`
  - Dec23 `69620ae638664d9dca292574a49eafdc04b34f5a`
  - Dec24 `38fae4c7f34d91332e5cd7e5c88bb219f2abbc2a`
  - Dec25 `f08941dac0ab77bcfae88c22aa2710d4020eaa29`

The comparison includes 647 settled races. Dec22 uses the CSV's baseline and selected tickets; Dec23–25 use the latest pre-deadline race snapshot, reconstructing baseline tickets from the stored evaluation details and the audited scoring/ticket-generation code. The Dec22 reconstruction equality check passed for all 144 unique races.

## Paired race outcomes

| Outcome | Races |
|---|---:|
| Selected tickets hit, baseline missed | 143 |
| Baseline hit, selected missed | 30 |
| Both hit | 78 |
| Neither hit | 396 |

Selected hit in 221/647 races (34.16%); baseline hit in 108/647 (16.69%). Selected-only wins outnumber baseline-only wins by 143 to 30. These are exact ordered-trifecta hits.

## Daily consistency

| Date | Races | Baseline hit rate | Selected hit rate | Baseline ROI | Selected ROI |
|---|---:|---:|---:|---:|---:|
| Dec22 | 144 | 20.83% | 40.28% | 52.12% | 88.32% |
| Dec23 | 168 | 14.88% | 32.74% | 44.40% | 70.27% |
| Dec24 | 168 | 13.69% | 33.33% | 33.94% | 61.65% |
| Dec25 | 167 | 17.96% | 31.14% | 75.05% | 68.90% |

Selected hit rate was higher on all four dates. Selected ROI was higher on three dates and lower on Dec25.

## Payout-cap sensitivity

Each race has six ¥100 tickets and a ¥600 stake. For this sensitivity check, the total return credited to each race is capped at the stated amount; the cap is applied per race, not per ticket.

| Per-race return cap | Baseline ROI | Selected ROI | Selected advantage |
|---|---:|---:|---:|
| ¥10,000 | 43.99% | 70.04% | +26.05 pp |
| ¥20,000 | 48.51% | 71.70% | +23.19 pp |
| ¥50,000 | 51.31% | 71.70% | +20.39 pp |
| Uncapped | 51.31% | 71.70% | +20.39 pp |

At a ¥10,000 cap, selected return is ¥271,880 against ¥170,750 baseline, with both still below the ¥388,200 total stake. The direction of the ROI difference therefore persists after removing the influence of very large single-race payouts.

## Limits and next step

- Four dates are not enough to establish stable expected value or generalization across venues and changing conditions.
- The 647-race comparison is retrospective, not a blind prospective test.
- Selected ROI is still only 71.70% uncapped and 70.04% with a ¥10,000 cap; no real-money adoption is justified.
- Dec25 is a counterexample on ROI despite higher hit rate, reinforcing the need to evaluate payout quality as well as hit frequency.
- Continue with a frozen configuration and collect a longer untouched prospective window with complete participant identity snapshots. Report hit rate, uncapped and capped ROI, per-day stability, and calibration separately. Do not retune on this holdout.
- No production code, model weights, ticket selection, staking, or scheduling changed.
