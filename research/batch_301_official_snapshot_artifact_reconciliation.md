# Batch 301 — Official snapshot refresh artifact reconciliation

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only audit. No production model, live prediction, ticket selection, or staking changes.

## Scope and sources
Compared the same 12–20 minute official snapshot refresh experiment across:
- `research/batch_300_official_snapshot_payout_concentration_audit.md`
- `data/official_beforeinfo_12_20_shadow.json`
- `data/official_beforeinfo_12_20_shadow_history.csv`

The CSV was parsed directly from the committed file. Race keys are date + venue number + race number.

## Reconciliation results

| Field | Batch 300 report | JSON | CSV recomputation |
|---|---:|---:|---:|
| Historical shadow events / CSV rows | 315 | 315 | 315 |
| Unique race keys | not separately stated | 315 | 315 |
| Settled races | 314 | 314 | 314 |
| Ticket-changed races | 284 | 297 | 285 |
| Main-axis-changed races | 103 | 104 | 104 |

The race counts and settled counts reconcile. The ticket-change count does not: the Markdown says 284, the JSON says 297, and the CSV contains 285 rows with changed_ticket_count > 0. Main-axis changes are 104 in JSON and CSV, but 103 in the report.

The 12–20 minute refresh aggregate metrics themselves agree between the report and JSON:
- Baseline: 52/314 hits (16.56%), gross ROI 42.61%.
- Refresh: 48/314 hits (15.29%), gross ROI 68.26%.
- Gross return delta: +¥48,320; profit remains negative for both.

The payout-concentration conclusion also remains unchanged: excluding the two exceptional refresh-only payouts, refresh ROI falls to 36.59% versus baseline 42.88%, and refresh has six fewer hits in the trimmed sample.

## Interpretation
The aggregate prediction metrics are reproducible across the report and JSON, but the ticket-change diagnostic is not. The CSV independently supports 285 changed-ticket races and 104 main-axis changes. Until the generating script and exact run snapshot are reconciled, do not quote 284 or 297 as the authoritative ticket-change count.

This discrepancy does not alter the model decision: the refresh has lower hit rate, remains loss-making, and its apparent ROI advantage depends on two exceptional payouts.

## Decision
**HOLD — no production adoption.**

Keep the 12–20 minute refresh as a research-only data-timing experiment. Do not add its values to production scoring. Preserve the frozen test and repair the summary-generation/integrity path before citing the ticket-change diagnostics.

## Next gates
1. Trace the code that writes the Markdown, JSON, and CSV from one shared in-memory evaluation result.
2. Add a hard consistency assertion for row count, unique race keys, settled count, changed-ticket count, and main-axis changes.
3. Re-run the frozen evaluation from a pinned source commit and publish run ID, input hashes, and output hashes.
4. Continue separate untouched-date prospective validation; retain the 20-date and refund-adjusted ROI adoption gates.
