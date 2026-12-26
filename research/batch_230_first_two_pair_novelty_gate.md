# Batch 230: First-two-order novelty gate for backup replacement

## Objective
Test whether replacing one backup ticket only when it introduces a previously uncovered ordered first-two-place pattern improves structural coverage without sacrificing the strongest existing backup candidates.

## Source and evaluation
- Source: `data/backup_blend_live_shadow_evaluation.csv` on `research/multi-team-pilot`.
- 334 settled races, 2026-12-24 to 2026-12-26.
- Six-ticket policy: three fixed main tickets and three selected backups.
- Baseline: all six current tickets.
- Novelty gate: take the first-ranked `k1_backup` candidate only if its ordered first-two pair is absent from the existing six tickets; replace one backup slot and preserve the remaining current tickets. Candidate choice uses pre-race ticket structure only.
- One payout maximum per race; 600 yen total stake per race.
- Robustness check caps a winning payout at 5,000 yen.

## Results

| Policy | Hits | Hit rate | Uncapped ROI | ROI with ¥5,000 payout cap |
|---|---:|---:|---:|---:|
| Current six tickets | 110/334 | 32.93% | 76.14% | 75.38% |
| Novel first-two pair gate | 107/334 | 32.04% | 88.97% | 75.29% |

Paired transitions for the novelty-gated policy:
- Both hit: 106
- Current only: 4
- Alternative only: 1
- Neither: 223

Net effect: three fewer winning races. The uncapped ROI rises, but the capped ROI is 0.09 percentage points lower than baseline. This does not establish a stable improvement in ordinary payouts.

## Slot placement diagnostic
The candidate was also tested against retaining the first two current backups and replacing only the third backup slot when the candidate adds a new first-two pair relative to the retained five tickets:
- 107/334 hits; 32.04% hit rate
- 88.97% uncapped ROI
- 75.29% capped ROI
- 200 rows changed

This did not improve the conclusion. It confirms that simply relocating the swap to the lowest-ranked backup does not solve the hit-rate loss.

## Interpretation
The novelty gate is a useful structural filter, but it is not a sufficient quality signal. Adding a new first-two pair does not mean that pair is more probable or that the full trifecta candidate is better. On this sample, the rule still trades away net hits and has no capped-return edge.

## Decision
**HOLD — no production adoption.**
No production files or workflows were changed. The sample covers only three days and is not independent forward validation.

## Next experiment
A stronger next test should score candidates by probability mass rather than novelty alone: compare the candidate's model probability with the backup ticket it would replace, while separately tracking first-two-pair coverage. Freeze a minimum probability-retention threshold using training data, then evaluate chronologically on a later untouched holdout. Do not tune thresholds against payout outcomes.
