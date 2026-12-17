# Local Win Rate Zero Audit — Official Cross-Check

Date: 2026-12-17
Status: official value cross-checked; interpretation remains unresolved.
Scope: data-quality research only. No production code or model weights changed.

## Official cross-check: Mikuni 2026-12-16 R1

The archived API file `data/20261216.json`, venue 10 (Mikuni), R1 lists racer 4352 下條雄太郎 with:
- national win rate: 7.30
- local win rate: 0.00
- local top-2 rate: 0.00
- local top-3 rate: 0.00

The official BOAT RACE race-card page for the same date / venue / race shows the same three local values as 0.00. This confirms the API value matches the official display; it is not evidence of a conversion error in our own repository.

Official page:
https://www.boatrace.jp/owpc/pc/race/racelist?hd=20261216&jcd=10&rno=1

Official race index:
https://www.boatrace.jp/owpc/pc/race/raceindex?hd=20261216&jcd=10

## One-day prevalence check

A scan of the repository's archived 2026-12-16 JSON file found:
- 1,008 entrant records across the day's archived race cards;
- 67 records (6.65%) with local win rate exactly 0;
- all 67 also had local top-2 and local top-3 rates exactly 0.

This is a one-day prevalence check, not a historical population estimate. It shows that the all-zero local-stat pattern is recurring, not unique to the Mikuni R1 example.

## Interpretation

The official race-card page confirms the displayed 0.00 values, but the available API schema does not provide a local-start count alongside these rates. The official page's general help text says that when there is no data in the aggregation period the display is a dash; however, the all-zero values alone do not reveal whether the racer had starts with no top-three finishes, or whether the upstream source uses zero for another edge case.

Therefore:
- Do not call these values "no local starts" as a fact.
- Do not treat them as a confirmed parser bug.
- Do not globally convert zero to missing.
- Preserve the current values in raw data, but flag the all-three-zero pattern for separate reliability analysis.
- Seek the underlying local start count / official three-year results before deciding how to score this feature.

## Next validation

For a stratified sample of all-three-zero entrants:
1. Check the official three-year results for starts at that venue.
2. Count starts, wins, top-2, and top-3.
3. Compare those counts with the official card display and API fields.
4. Include control entrants with nonzero local rates.
5. Only then test a shadow adjustment that downweights or masks the local metric when its denominator is absent or too small.

## Related references

- API schema: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- API data limitations: https://github.com/boatraceopenapi/api
- Prior code audit: docs/local_win_rate_zero_value_audit.md
