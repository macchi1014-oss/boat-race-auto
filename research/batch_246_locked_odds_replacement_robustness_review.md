# Batch 246 — Locked official-odds replacement robustness review

Date: 2026-12-27 (JST)

## Scope and source
Research-only secondary analysis of the already-generated `data/official_odds_locked_policy_audit.json` on `main` (blob SHA `e59e3d43c74e0a27b160f030023d745895dd3a81`). The policy is frozen: preserve the original three main tickets and replace exactly two backup tickets with the two shortest-odds combinations not already in the original six. Eligibility requires verified 120-combination odds, strict prediction-before-odds-before-close ordering, and odds captured no more than 15 minutes before deadline.

No model, live ticket, coefficient, or production workflow was changed.

## Overall paired results
Across 1,606 settled races on 22 date clusters:
- Baseline: 342/1,606 hits (21.30%), ROI 69.66%, profit -¥292,330.
- Replace two backups: 528/1,606 hits (32.88%), ROI 75.30%, profit -¥238,030.
- Difference: +11.58 percentage points hit rate, +5.64 percentage points ROI, +¥54,300 profit improvement (loss reduced, not profit).
- Date-cluster paired bootstrap, 20,000 iterations: ROI delta 95% interval [-5.46, +15.79] percentage points. The interval crosses zero; evidence is not conclusive.

## Chronological stability
Dates were sorted chronologically and split into the first 11 dates and the last 11 dates:
- Earlier 11 dates: n=768; baseline hit 17.06%, replacement 29.69%; baseline ROI 79.42%, replacement 83.65%; ROI delta +4.23pp; 7 dates positive and 4 negative on paired return.
- Later 11 dates: n=838; baseline hit 25.18%, replacement 35.80%; baseline ROI 60.72%, replacement 67.65%; ROI delta +6.92pp; 6 dates positive and 5 negative.

Both chronological halves show higher hit rate and a modest ROI lift. However, both remain below 100% ROI and each half has mixed daily results. The overall bootstrap interval remains the stronger uncertainty statement.

## Timing sensitivity
- Odds captured 0–5 minutes before deadline (n=439): baseline ROI 88.12%, replacement 84.37%; delta -3.75pp; hit rate rises 25.28% to 34.17%.
- 5–10 minutes (n=797): baseline ROI 66.17%, replacement 70.80%; delta +4.63pp; hit rate 20.70% to 32.87%.
- 10–15 minutes (n=370): baseline ROI 55.28%, replacement 74.22%; delta +18.94pp; hit rate 17.84% to 31.35%.

This is descriptive segmentation of the same locked test, not an independent basis to introduce a new timing cutoff. In particular, do not tune the policy to exclude the 0–5 minute group on this sample.

## Replacement-count sensitivity
- Replace one backup: hit rate 27.90%, ROI 72.67%, profit -¥263,330; bootstrap ROI delta CI [-3.47, +8.71]pp.
- Replace two backups: hit rate 32.88%, ROI 75.30%, profit -¥238,030; CI [-5.46, +15.79]pp.
- Replace three backups: hit rate 34.99%, ROI 77.22%, profit -¥219,510; CI [-5.64, +19.93]pp.

More replacements raise the pooled hit rate, but the evidence for an ROI gain remains uncertain. The high-payout capture audit for replacing two shows that among 243 races paying at least ¥10,000, baseline captured 9 while replacement captured 5; 0 newly captured and 4 previously captured winners were dropped. This is a meaningful downside for preserving longshot upside.

## Decision
**HOLD — research candidate only.** The strongest signal so far is hit-rate lift, not proven profitability. Keep the original live model and tickets unchanged. The candidate's pooled ROI remains 75.30%, the date-cluster interval includes zero, and replacing backups discards some high-payout coverage.

## Next validation
Extend the same locked evaluation with explicit payout-cap reporting and high-payout retention for replacement counts 1, 2, and 3, while retaining the chronological and date-cluster evaluation. Do not select a count or timing cutoff from the current holdout. Any adoption discussion requires a separate forward period and should preserve at least one legacy longshot backup unless a blind test shows otherwise.
