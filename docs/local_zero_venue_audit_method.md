# Local Zero-Value Venue Audit Method

Date: 2026-12-17
Status: methodology established; bulk 46-person classification not yet completed.
Production prediction logic remains unchanged.

## Research target

The 2026-12-16 snapshot contains 67 entrant records where all three local fields are zero:
- local_win_rate = 0.0
- local_top_2_percent = 0.0
- local_top_3_percent = 0.0

Deduplicating by (venue_code, registration_number) gives 46 venue-racer pairs across 13 venues. Candidate list:
`data/local_zero_venue_audit_candidates_20261216.csv`

## Required classification

Use the three-year window relevant to the race-card local statistics and classify each venue-racer pair as:
- `no_starts_in_window`: zero qualifying starts at that venue in the window.
- `starts_no_top3`: one or more qualifying starts, and zero finishes in positions 1-3.
- `starts_with_top3_conflict`: official results show a top-3 finish despite all three displayed local values being zero; investigate window alignment, data definitions, and source discrepancies.
- `unknown`: evidence is insufficient.

Do not infer "first-time entrant" from zero local percentages alone. Distinguish no starts within the three-year window from no starts ever.

## Source hierarchy and access

1. Prefer BOAT RACE official downloadable race-result records. The official download page states that race-result files cover races held at all 24 venues:
   https://boatrace.jp/owpc/pc/extra/data/download.html
   The linked download index is:
   https://www1.mbrace.or.jp/od2/K/dindex.html
2. Venue official entrant-history pages can independently confirm explicit labels such as "3年間出走なし", "当地初出走", or past venue appearances. Record the exact evidence URL and wording.
3. A secondary database, 艇愛ボートレースDB, documents that its data is built from BOAT RACE official downloadable files and offers racer-result CSV endpoints. Its usage notes request only a few retrievals per day and cached use. Do not issue 46 uncached per-racer requests in a batch. If used, retrieve only a small validation sample, cache it, and respect its access guidance:
   https://boatrace-db.jp/about/data/
   Documented endpoint pattern: https://boatrace-db.jp/api/racer/NNNN/results/

## Window and denominator

The venue-local window in the verified Mikuni example was 2023-11-01 through 2026-10-31. Confirm the precise window for each race date/venue page before counting. Count only qualifying starts under the source's rules; do not treat withdrawals or non-starts as ordinary starts without checking official definitions.

## Validation plan

- First validate one known no-start case (Mikuni / racer 4352) and one known starts-with-no-top-3 case (Mikuni / racer 5461) against official result history.
- Then expand to a small cross-venue sample before processing all 46 pairs.
- Preserve raw values and evidence. Record start count, 1st/2nd/3rd counts, window start/end, source URL, retrieval date, and classification.
- If counts cannot be reproduced from accessible official data, retain `unknown`.
- Only after classifications are sufficiently supported, run a shadow comparison: baseline versus excluding local-rate features only for verified no-start pairs. Use time-separated evaluation and compare hit rate, ROI, sample size, and uncertainty.
- Do not change production weights or live predictions as part of this audit.

## Important limitation

The official public download index is discoverable, but automated bulk-download format and file parsing have not yet been validated in this audit. The secondary API endpoint is documented, but a direct response could not be retrieved through the current browser tool. No new racer-history classifications are claimed in this update.
