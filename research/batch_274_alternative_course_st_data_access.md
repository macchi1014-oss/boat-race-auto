# Batch274: Alternative course-ST data access route

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: candidate source verified at page level; bulk/API and reuse terms unresolved

## Why this matters

The official LZH archive remains inaccessible to the current retrieval environment. A second route was identified: kyoteidb.com exposes racer-specific course statistics as readable pages, including course entry count, average ST, average start order, finish rates, and recent-six-month course splits.

## Verified pages and facts

- BOAT RACE official download page lists the 2027 first-half and 2026 first/second-half period-statistics LZH archives. The official 2027 first-half link resolves to fan2610.lzh, but the archive itself is inaccessible to the current web fetcher and container downloader.
- kyoteidb.com data-provenance page states that it stores official BOAT RACE racer period stats, race cards, and race results, and describes daily updates.
- Its verification page states that course-specific performance, average ST, and finishing-method totals were compared against official period statistics and official race-result/card originals; it reports 2,457,819 course-related values and zero unexplained mismatches in its declared scope, with 30 explained differences. This is the site's own verification claim, not an independent audit by this project.
- Example racer page: https://kyoteidb.com/racer/5489/course
  - It displays actual-course (not lane-number) splits.
  - Columns include starts, win/place rates, average ST, and average start order.
  - It also displays a recent-six-month course table and a course-to-course finishing-pattern table.
  - Page data is updated through 2026-12-25.
- Example source documentation:
  - https://kyoteidb.com/data/verification
  - https://boatrace-db.jp/about/data/

## Important limitations

- A page-level example is confirmed; no documented bulk API or stable machine-readable endpoint has yet been confirmed.
- Current page example is a very new racer with only 27 total starts, so the numbers are illustrative only and must not be used to infer feature performance.
- The database's course averages appear to be cumulative/recent-period summaries; a per-race historical point-in-time series is not yet confirmed. Current cumulative values cannot be backfilled into historical predictions without look-ahead leakage.
- Reuse terms, rate limits, and automated-access permission must be checked before production or repeated bulk retrieval.
- The official LZH remains the preferred reproducible source because it is an original distribution; the third-party database is a potential temporary validation/coverage source, not an automatic replacement.

## Next test

1. Inspect the site's public data/API documentation and terms for a supported bulk endpoint.
2. If only individual pages exist, do not scrape all racers until rate limits and reuse terms are clear.
3. Compare a small, lawful sample of page values against official LZH once the archive is accessible, or against independently parsed official race records with matching period boundaries.
4. Preserve point-in-time snapshots; never use a current aggregate in an earlier race prediction.
5. If no usable bulk route exists, build the course-ST feature from official race-result records in the project's own historical pipeline.

## Decision

HOLD model integration. This is a promising data-access lead, not a validated feature. No production model, scoring weights, ticket generation, or live prediction settings were changed.
