# Batch273: Official period-statistics acquisition path and parser-risk audit

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: official link and layout verified; binary retrieval blocked

## New verified findings

1. The official download page's 2027 first-half link resolves to:
   https://www.boatrace.jp/static_extra/pc_static/download/data/kibetsu/fan2610.lzh
   The page explicitly lists 2027 first-half and 2026 first/second-half archives. The exact official link was clicked and resolved, but the web fetcher reports the archive inaccessible and the container download attempt failed. No archive bytes were obtained.

2. The official layout page states that the file layout changed starting with 2014 second-half:
   - current format changed residence field to branch;
   - a six-byte birthplace field was appended at the end.
   Therefore any parser must explicitly target the current post-2014-2 layout, not assume one universal historical record schema.

3. Official layout fields:
   - Registration number: 4 bytes.
   - Course 1–6 each have entry count (3), place rate (4), average ST (3), average ST rank (3).
   - Calculation period start/end are 8 bytes each.
   - The page documents the 2014 second-half format change.
   Official layout: https://www.boatrace.jp/owpc/pc/extra/data/layout.html

4. Independent implementation references exist:
   - A community Python workflow documents the LZH URL naming convention (fanYY10 for the first-half dataset and fanYY04 for second-half) and recommends a delay between requests.
   - A public browser parser accepts already-extracted official TXT files and emits JSON.
   These are useful cross-checks only; they are not substitutes for byte-level verification against an official archive.

## Data-timing interpretation

The official 2027 first-half archive is named fan2610, consistent with a calculation period ending 2026-10-31. It is temporally suitable for predictions from 2026-11-01 onward, subject to confirming the dates inside the archive itself. Do not use it for earlier prediction timestamps.

## Implementation gate

Do not implement a parser or add features until at least one official TXT file is obtained. On acquisition:
- identify archive member name and decompressed byte encoding;
- verify current-layout record byte length against the documented field offsets;
- test registration number uniqueness and numeric ranges;
- validate period start/end values against the archive name;
- compare several records against the independent parser as a secondary check;
- preserve zero-entry course values as missing, not genuine 0.00;
- maintain separate legacy-layout handling for periods before 2014-11-01 if historical training is later needed.

## Decision

HOLD. No model, feature, coefficients, tickets, or production code changed. The next step remains obtaining the archive bytes in an environment with working outbound access. The layout-change warning is now a mandatory parser requirement.
