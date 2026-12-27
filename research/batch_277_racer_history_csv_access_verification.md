# Batch277: racer-history CSV and race JSON access verification

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: research only; no production/model changes.

## Objective
Verify whether the documented racer-history CSV can be retrieved and whether a single-race JSON endpoint can be independently inspected, before implementing course-conditioned historical ST features.

## Findings
1. The public racer results page for registration 3674 exposes a 全出走結果CSV download link. Its visible table contains date, venue, race, boat number, actual entry course, ST, finish, decision method, exhibition time, motor and boat numbers.
2. The CSV link resolves to https://boatrace-db.jp/api/racer/3674/results/, but the current web retrieval environment returns an internal access error. The link target is confirmed; CSV bytes, header, encoding, delimiter, and missing-value conventions remain unverified.
3. A documented single-race JSON route (/api/race/YYYYMMDD/NN/R/) is described by the provider, but direct retrieval of a test endpoint also returned an internal access error. The corresponding HTML race-detail route was likewise inaccessible from this environment.
4. Provider documentation states that the API uses official BOAT RACE competition results, programs, and semiannual racer statistics; access requires no API key. It requests only a few fetches per day, caching, attribution near displayed data, and no verbatim redistribution.
5. The provider's public HTML racer table is enough to establish that actual course and ST are represented together, but not enough to validate the downloadable CSV parser or bulk-ingestion route.

## Decision
- HOLD ingestion/parser implementation. Do not infer CSV schema from the HTML table.
- Keep the feature hypothesis alive: past-only racer × actual-course ST summaries may add information beyond the current nationwide average ST.
- Next required verification is a single low-frequency fetch of the CSV from a normal browser/runtime with response bytes available, then inspect header, encoding, sample rows, and consistency against 2–3 official race results.
- Before feature use, enforce strict temporal cutoff: only results completed before each prediction timestamp. Aggregate by racer registration number × actual entry course × rolling period; retain sample count and shrink low-count estimates.
- Do not use cumulative/current course statistics to backfill historical predictions; that would introduce look-ahead leakage.

## Sources
- Racer history page and visible table/CSV link: https://boatrace-db.jp/racer/results/regno/3674/year/2025/
- Provider API and data-use documentation: https://boatrace-db.jp/about/data/
- Provider terms: https://boatrace-db.jp/about/rules/

## Model impact
No code, features, coefficients, ticket selection, staking, or production workflow changed.
