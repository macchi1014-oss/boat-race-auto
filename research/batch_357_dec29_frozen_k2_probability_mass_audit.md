# Batch 357 — Dec 29 frozen k=2 probability-mass coverage audit

## Scope
For each of the 216 frozen races, matched the six frozen tickets to the stored 120-way PL trifecta probability distribution. This is a model-internal descriptive diagnostic, not an outcome-based performance test.

## Mean probability mass per race
- PL main 3 tickets: 15.452%
- Frozen k=2 backup 3 tickets: 9.122%
- Frozen combined 6 tickets: 24.574%
- First three stored baseline backup tickets: 7.865%
- Six highest-probability combinations in the full PL distribution: 28.094%

The frozen k=2 backup set captures 1.257 percentage points more model-assigned probability mass than the first three stored baseline backup tickets, on average. The combined frozen six-ticket set captures 24.574% versus 28.094% for the model's unconstrained top six. This gap is the probability-mass cost of maintaining the alternative backup construction rather than simply selecting the six highest PL probabilities.

## By race-number band
- 1–4R: main 14.090%, backup 8.709%, combined 22.798%, baseline backup 7.187%.
- 5–8R: main 17.076%, backup 9.666%, combined 26.742%, baseline backup 8.415%.
- 9–12R: main 15.191%, backup 8.991%, combined 24.182%, baseline backup 7.993%.

## Interpretation
The k=2 construction adds more PL-assigned probability mass than the baseline backup order in this frozen cohort, while the six-ticket set remains below the unconstrained PL top-six mass. The 9–12R band has lower combined model mass than 5–8R despite its stronger lane-1 top-rank concentration in Batch 355. This reinforces that lane-1 concentration alone is not a sufficient confidence measure.

These figures inherit the PL model's calibration quality and must not be described as actual hit rates or expected returns. The results file still has no Dec 29 settled outcomes, so outcome-based evaluation remains pending.

## Decision
Keep frozen tickets unchanged. Once results arrive, compare realized hits and returns, including whether the additional model-assigned mass in k=2 backups translates into incremental backup-only hits. Research branch only; no production changes.
