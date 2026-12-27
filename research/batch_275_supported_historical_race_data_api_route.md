# Batch275: Supported historical race-data API route

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: documented API route found; endpoint schema and sample payload not yet validated

## Finding

A documented alternative to bulk-scraping individual racer pages exists at 艇愛ボートレースDB (boatrace-db.jp).

The provider documents these endpoints:
- `/api/meta/`: dataset coverage and last update
- `/api/race/YYYYMMDD/NN/R/`: one race result as JSON
- `/api/racer/NNNN/results/`: one racer's full race history as CSV
- `/api/racer/NNNN/`: racer profile and career summary

The provider states its source files are official BOAT RACE daily race-result downloads, daily race-program downloads, and twice-yearly racer period-stat downloads. It reports coverage from 1997-05-01 through 2026-12-25, with 1,566,029 races at its last stated update.

Race results include finish, decision method, start timing, exhibition time, race time, payout, popularity, and weather. Racer period stats include actual-course entry counts, place rates, and average ST.

## Usage constraints

The provider explicitly asks users to:
- Use its JSON API rather than scraping pages.
- Limit retrieval to a few times per day and cache responses.
- Attribute "データ提供：艇愛ボートレースDB" with a link where displayed.
- Not redistribute API contents verbatim to third parties.
- Cross-check values against organizer announcements.

These terms make a low-frequency research ingestion route plausible, subject to keeping raw API data internal and citing the provider if derived values are displayed.

## Key unresolved schema question

The public documentation identifies a per-racer full-results CSV endpoint, but this audit has not yet inspected an actual CSV payload. In particular, it is not yet confirmed whether each result row includes actual entry course (進入コース) alongside racer ID, race date, and ST. If it does, the project can derive course-specific rolling ST distributions strictly from prior race rows. If it does not, each row may need a join to the corresponding race result/program endpoint.

Do not assume that the current cumulative course averages are point-in-time historical values. Any feature must be reconstructed from dated rows strictly earlier than each prediction timestamp.

## Other route assessment

The legacy BRDBC cloud service can query official race results, race programs, and period stats, but its vendor states maintenance/support ended 2024-12-31 and points users to a separate commercial API. It is not selected as a dependency.

The official BOAT RACE download page still exposes daily race-result and program downloads, while its old PC result-viewing service ended 2025-03-05. A community 2018 downloader/parser project demonstrates the LZH-to-text-to-CSV workflow, but it is old and requires format revalidation before reuse.

## Next test

1. Fetch one racer-results CSV through the documented endpoint using a permitted low-frequency request.
2. Inspect header, row keys, actual-course availability, ST representation, and missing/exception records.
3. Cross-check a small number of dated rows against official race-result records.
4. If actual course is absent, test the one-race JSON endpoint for course/boat mapping and join keys.
5. Build historical rolling features only from rows timestamped before each race; retain count/shrinkage and missingness flags.
6. Run as a shadow feature and chronological evaluation; do not change production logic.

## Decision

HOLD model integration pending one-payload schema validation and official cross-check. This is a better documented route than scraping individual racer pages, but no data ingestion or model change has been made.
