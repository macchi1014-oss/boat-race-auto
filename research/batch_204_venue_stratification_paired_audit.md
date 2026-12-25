# Batch 204 — Venue-stratified paired audit (complete-course rows)

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: current settled PL shadow rows with all six courses known and both PL and legacy baseline ticket sets available. Exploratory diagnostic; not a new forward test.

## Paired cohort
- 446 same-race pairs across 21 venue IDs in the available matched results.
- Fixed six-ticket portfolio stake: ¥600 per race for each model.
- PL: 138/446 hits (30.94%), return ¥176,670, ROI 66.02%, net -¥90,930.
- Baseline: 73/446 hits (16.37%), return ¥217,350, ROI 81.22%, net -¥50,250.
- Ticket overlap: PL-only 94, baseline-only 29, both 44, neither 279.
- PL has a materially higher hit count, but baseline's total return is higher in this limited paired subset. Neither portfolio is profitable.

## Venue stratification / payout concentration
The largest venue-level baseline returns in the paired cohort:
- Venue 06: 20 races, PL return ¥5,670 vs baseline ¥59,210.
- Venue 13: 35 races, PL return ¥12,860 vs baseline ¥40,830.
- Venue 24: 32 races, PL return ¥10,260 vs baseline ¥19,250.
These small venue samples are payout-sensitive. Venue 06 alone contributes ¥59,210 (27.2%) of the baseline's ¥217,350 total return.

Sensitivity check:
- Excluding venue 06, 426 races remain: PL ROI 66.90%, baseline ROI 61.87%; PL return ¥171,000 vs baseline ¥158,140.
- Thus the aggregate baseline ROI lead reverses when one 20-race venue segment is removed. This is evidence of payout concentration, not evidence for excluding venue 06 or changing venue weights.

## Why no venue rule is justified
- Only venue 16 has more than 40 complete-course paired rows (41); the next largest is venue 13 with 35. Most venue samples are substantially smaller.
- Apparent venue winners/losers are vulnerable to single large payouts, selection effects, and small samples.
- The paired cohort is only 446 of the 1,939 complete-course PL settled rows; baseline candidate availability is sparse and uneven by venue.
- No pre-registered time split or independent forward holdout has tested venue-specific switching.

## Decision
**HOLD / no venue-specific weights, exclusions, or model switching.** The paired audit confirms the usual trade-off: PL finds more six-ticket hits, while the legacy baseline's ROI edge in this subset is dominated by payout concentration in a small venue sample. Re-test only with broader paired coverage and a chronological untouched holdout. Production remains unchanged.
