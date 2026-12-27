# Batch276: Racer history schema confirmation and API retrieval blocker

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: page-level schema confirmed; raw API fetch blocked in current execution environment

## Confirmed schema

The provider's public racer results page for registration 3674 exposes a historical results table with these columns:
- date
- venue
- grade
- meeting
- race number
- race title
- boat/lane number
- actual entry course
- start timing (ST)
- finish
- decision method
- exhibition time
- motor number
- boat number

The page also provides a full-history CSV download. This confirms that actual entry course and ST are present together in the provider's historical result representation. This is the critical schema needed to derive course-conditioned historical ST distributions.

## API and usage confirmation

The provider's data documentation lists `/api/racer/NNNN/results/` as a CSV endpoint and asks users to use the API rather than scrape pages. It permits personal/research use, asks for attribution when displaying data, recommends only a few requests per day with local caching, and prohibits verbatim redistribution of API contents.

The site states that source data are official daily race-result files, daily program files, and semiannual racer statistics. Its stated coverage now extends through 2026-12-26. These are provider claims; this project has not independently audited all rows.

## Retrieval blocker

Attempted to retrieve the documented CSV endpoint for racer 3674. The web fetcher rejected the API path as inaccessible, and the container downloader would not fetch it because the URL could not be opened by the web layer. Therefore no raw CSV bytes, header line, encoding, quoting rules, or row-level values were obtained in this run.

Do not report the API payload as successfully downloaded or parsed. Do not add ingestion code based solely on the HTML table rendering.

## Research implication

The feature is now technically plausible:
- actual course × racer × historical ST is available in the provider's published result table schema;
- rolling features can be derived from dated historical rows;
- only rows strictly earlier than the target race timestamp may contribute;
- use minimum sample counts and shrinkage to course/venue/population priors;
- candidate features: mean ST, median ST, standard deviation/IQR, fast-start frequency, top-start frequency, and recency-weighted trend.

## Next step

Obtain one CSV payload through an environment that can access the documented endpoint, then:
1. inspect header/encoding and parse a few rows;
2. cross-check date, venue, race, boat, actual course, and ST against official race results;
3. validate racer-ID joins and missing/duplicate handling;
4. only then build a cached low-frequency ingestion and shadow feature.
5. test chronologically on out-of-time races with Brier/log loss, first-place ranking, six-ticket hit rate, ROI.

## Decision

HOLD ingestion implementation pending raw CSV payload and official cross-check. No model, production code, ticket policy, or scoring weights changed.
