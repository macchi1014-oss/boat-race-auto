# Batch272: Official period-statistics archive format and retrieval feasibility

Date: 2026-12-27
Branch: research/multi-team-pilot
Status: source/layout verified; archive byte-level parsing not yet verified

## Findings

1. The official BOAT RACE download page lists the 2027 first-half racer period-statistics LZH archive, alongside 2026 first/second-half and older half-year datasets.
   - Index: https://www.boatrace.jp/owpc/pc/extra/data/download.html
   - 2027 first-half archive URL resolved from the official page link: https://www.boatrace.jp/static_extra/pc_static/download/data/kibetsu/fan2610.lzh
   - Official upload notice dated 2026-11-23: https://www.boatrace.jp/owpc/pc/site/news/2026/11/52576/

2. The official fixed-width layout documentation confirms the dataset contains:
   - Racer registration number (4 bytes), suitable as the join key.
   - Six per-course blocks, each with entry count, place rate, average start timing, and average start rank.
   - Calculation period start/end dates, year and half-year marker.
   - The page also documents per-course finishing-position and incident counts.
   - Layout: https://www.boatrace.jp/owpc/pc/extra/data/layout.html

3. The 2027 first-half archive was not downloadable in this execution environment. The official page resolved the exact archive URL, but both the web retrieval path and container download attempt failed before returning archive bytes. Therefore no claim is made that LZH extraction, encoding detection, record length, or parser behavior has been validated.

## Modeling implications

- The dataset supports a strong first shadow feature pair: actual-course average ST and average ST rank.
- Keep per-course entry count as reliability metadata; do not treat zero-count/zero-valued fields as true 0.00 ST.
- Use the documented calculation-period end date to enforce temporal validity. For each race, only use a period dataset whose calculation end date precedes the prediction timestamp.
- Join only on the 4-byte registration number; validate uniqueness, record lengths, missing IDs, and numeric field ranges before use.
- The per-course place rate and finish-position counts may support later feature work, but should not be added simultaneously with ST features in the first experiment.

## Decision

HOLD implementation. Source and schema are sufficiently promising to proceed once archive bytes can be obtained, but no feature code, model, coefficients, production branch, or prediction tickets were changed. Next technical gate is to acquire the archive in an environment with working outbound access, then validate decompression, character encoding, fixed-width byte offsets, row count, unique registration IDs, and joins against current racer data.
