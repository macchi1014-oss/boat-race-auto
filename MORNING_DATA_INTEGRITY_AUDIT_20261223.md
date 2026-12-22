# Morning Data Integrity Audit — 2026-12-23

Scope: research branch `research/multi-team-pilot` only. No production code, main branch, or PR merge was changed.

## Work performed

Re-fetched and parsed `data/first_axis_switch_forward_audit.csv` from the research branch. Recomputed key integrity checks directly from the file.

## Integrity results

- Rows: 1,684
- Duplicate (date, stadium_number, race_number) keys: 0
- Rows with generated_at >= closed_at: 0
- Dates represented: 2026-12-08 through 2026-12-21 (14 dates)
- Row counts by date:
  - Dec 8: 132; Dec 9: 120; Dec 10: 144; Dec 11: 156
  - Dec 12: 168; Dec 13: 204; Dec 14: 168; Dec 15: 156
  - Dec 16: 168; Dec 17: 156
  - Dec 18: 66; Dec 19: 18; Dec 20: 10; Dec 21: 18

The first ten dates total 1,572 rows and are the complete-day cohort used in the prior audit. The last four dates are partial snapshots and must not be pooled into a full-day comparison.

## Trigger cohort coverage check

There are 169 triggered rows in the full 1,684-row file (the previous complete-day cohort had 159). Triggered counts by venue range from 4 to 12; no venue has a large enough triggered sample to support a venue-specific rule. This reinforces the decision not to infer venue-level effects from this dataset.

## Data-source note

Current public documentation for the successor Boatrace Open API says it provides programs, previews, and results, with daily data updated about every 10 minutes; historical files before the current rolling window are served by the archive. The predecessor results-only API is explicitly deprecated, though it remains operational. The current API documentation also warns that past preview values are final re-fetch values and may differ from what was visible before the race, and that same-day files are mutable. Therefore:
- Use successor API/archive for new ingestion work rather than building new dependencies on the deprecated results-only endpoint.
- Keep prediction-time snapshots as the source of truth for what was actually available before closing; do not substitute retrospectively refreshed preview values in leakage-sensitive tests.
- Treat same-day records as provisional and only freeze settled historical cohorts after the provider's daily refresh.

## Not completed in this run

- No `term_ability_change` script or dataset was found at the guessed root/data paths. Its actual repository path still needs locating before a valid effective-date-aware holdout audit can be run.
- No video was opened or analyzed.
- No production logic was changed.

## Next work

1. Locate the actual term-ability code/data paths in the branch tree, then validate effective dates and strict prior-date-only feature construction.
2. Build a reproducible train/holdout manifest keyed by date/venue/race and compare term-ability features against the contemporaneous base prediction on identical settled races.
3. Continue the frozen fixed-axis prospective lock without tuning; keep partial dates separate.

## Team-count clarification from repository configuration

The draft PR #44 is still open, draft, and unmerged. Its description and `.github/workflows/research-team-parallel-pilot.yml` define **four** isolated specialist jobs with `max-parallel: 4`: racer/recent-form, race-flow, first-axis reliability, and risk/robustness. This is a GitHub Actions research workflow, not the same thing as the three scheduled ChatGPT task slots discussed in chat. Therefore the earlier shorthand “three scheduled tasks plus conversational integration” must not be used to describe the repository's four-team pilot. The four-team workflow is a deterministic Python research matrix, not four autonomous LLM agents. No run status was inferred from configuration alone.
