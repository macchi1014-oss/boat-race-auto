# Second/Third-Place Ordering Test Plan (2026-12-25)

## Purpose
Research only. Test whether a modest second/third-place reversal-aware score improves the three backup tickets while preserving the live model's first axis and exact three main tickets.

## Eligibility / provenance gate
- Use only rows from `second_third_ordering_live_shadow.csv` produced by the exact-input replay.
- Require all six parity flags true, exactly 120 ordered trifecta probabilities, probability mass within 1e-8 of 1.0, race snapshot lag 0-300 seconds, snapshot before close, and the frozen model version/hash.
- Join results by exact (date, stadium_number, race_number); require a settled, valid trifecta result.
- Do not use the legacy replay CSV or rows with incomplete provenance.
- If no exact-input replay is available, do not run the performance comparison.

## Frozen selections
- Freeze the replayed first-axis lane for each race.
- Freeze the exact replayed main three tickets. They remain unchanged in every arm.
- Keep six unique tickets and the same 600-yen total stake per race.
- Only the three backup tickets may change; they must have a first lane different from the frozen main axis.

## Pre-registered backup ranking
For each eligible backup trifecta a-b-c, define:
`score_lambda(a,b,c) = P(a,b,c) + lambda * P(a,c,b)`
where P is the exact-input 120-way Plackett-Luce probability.

- Primary candidate: lambda = 0.25.
- Baseline: lambda = 0.00 (ordinary probability ranking).
- Sensitivity only: lambda = 0.10 and 0.50; do not select a winner from sensitivity results.
- Rank all tickets whose first lane differs from the frozen axis by score, descending; deterministic tie-break by direct P, then lexical ticket; select the top three.
- Reject any arm with duplicate tickets or overlap with the frozen main three.

## Evaluation
- Paired race-by-race comparison on identical eligible races.
- Report main-only, backup-only, and total six-ticket hit rates separately.
- Calculate gross return from the official trifecta payout only when the winning ordered combination is among the six tickets; stake is 600 yen per eligible race. Separately flag invalid/refund/no-result races and do not silently count them as ordinary losses. The current results CSV does not expose ticket-specific returned-lane refunds, so ROI is gross and must not be presented as refund-adjusted net ROI.
- Report hits, hit-rate percentage points, return, gross ROI, profit, payout distribution, and count of payouts >= ¥10,000.
- Report date-level paired wins/losses/ties and leave-one-date-out sensitivity.
- Bootstrap by race and by date cluster; do not treat race-level bootstrap as independent-day evidence.
- Compare only the primary lambda against baseline for the decision. Sensitivity arms are descriptive.

## Chronological validation and decision
- Sort by race date. Use the earliest 60% of eligible dates as exploratory/train period and the latest 40% as untouched temporal holdout. Split by whole dates, never individual races.
- The primary lambda is fixed in advance; do not tune it using holdout results.
- Require the holdout to improve total six-ticket hit rate without materially worsening ROI/profit, and inspect whether any ROI lift is concentrated in a small number of large payouts.
- A result is a research finding only. No production selection change without a separate explicit approval and a longer prospective shadow.
