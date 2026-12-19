# Fixed-axis conditional pair export protocol — 2026-12-20

## Change
Added `fixed_axis_pair_candidate_export.py` as a research-only exporter. For prospective locking it reads the pre-race `data/predictions.csv` row (including the already-saved baseline first-place axis), the matching saved official snapshot, and the corresponding daily program JSON. It does not read the settled shadow history, winning combination, or payout when generating candidates. For each event it reconstructs the same inference input boundary (program + preview, with official snapshot overriding course and exhibition time).

For every event's saved-baseline first-place axis, it exports all 20 valid ordered second/third lane pairs. Pair ordering uses the current scorer's lane points and the existing 3:2:1 ticket objective reduced to `2 * second_lane_score + third_lane_score`, because the first-place axis is fixed. It uses the same five metric definitions, weights, and incomplete-metric exclusion rule as `main.predict_race`.

Output: `data/fixed_axis_pair_candidates.csv` (generated when the research script is run).

## Important scope distinction
- This exporter does not alter `main.py`, live forecasts, stake, or ticket selection.
- It is a candidate-generation artifact, not a validated prediction improvement.
- It expands conditional pair ranking to all six lanes; this is a research extension beyond the live scorer's current top-four lane truncation.
- The saved `baseline_main_candidates` first-place axis from the pre-race predictions CSV is used as the fixed axis. No result or payout fields enter candidate generation.
- Official exhibition ST remains a completeness gate in the upstream shadow selection only; it is not used as a score feature.
- The script should be run in the repository environment where the daily JSON and official snapshot JSONL files are present.

## Next evaluation
1. Run the exporter and verify exactly 20 rows per successfully reconstructed shadow event.
2. For each event, select the top six conditional tickets from pair rank 1–6 under the fixed baseline axis.
3. Compare those six against the saved baseline six-ticket policy on the same prospective, date-held-out cohort; report hits, ROI, and payout sensitivity.
4. Also compare a baseline-axis-only policy using the baseline's own same-axis tickets, with equal ticket counts, as a diagnostic.
5. Do not tune on the existing 252 retrospective settled races and do not deploy unless an independently frozen forward cohort supports the change.

## Commit
Research-only code addition. No live prediction or ticket logic changed.


## Prospective lock correction — 2026-12-20
The first automation run completed successfully but produced an empty lock file because its candidate generator incorrectly waited for rows in the settled shadow-history CSV. That source becomes available only after a race is settled, so it is unsuitable for a prospective lock. The generator has been corrected to read the pre-race `data/predictions.csv` instead; settled history remains confined to the separate evaluator. It will append a candidate set only when the matching official snapshot and daily program are present. This keeps outcomes out of candidate generation and avoids pretending that an empty run is a prediction.
