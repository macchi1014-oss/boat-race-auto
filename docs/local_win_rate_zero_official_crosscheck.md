# Local Win Rate Zero Audit — Official Cross-Check

Date: 2026-12-17
Status: the same all-zero values are proven to represent at least two different situations.
Scope: data-quality research only. No production code or model weights changed.

## Key conclusion

The pattern `local_win_rate=0.0`, `local_top_2_percent=0.0`, and `local_top_3_percent=0.0` is ambiguous. Official race-venue records show it can mean:

1. No starts at that venue during the three-year aggregation period.
2. Starts did occur, but no wins / top-2 / top-3 finishes were recorded in the period.

Therefore, the model must not treat all-zero values as either definitely missing or definitely genuine poor performance.

## Official evidence A — no starts

For 2026-12-16 Mikuni R1, racer 4352 下條雄太郎 has all three local values at 0.00 in the archived API data. The official Mikuni entrant statistics page explicitly states `3年間出走なし` (no starts in three years) for racer 4352.

The same official page states its local aggregation period is 2023-11-01 through 2026-10-31.

Official page:
https://boatrace-mikuni.jp/modules/raceinfo/?kind=4&page=index_assen&targetday=20261216

## Official evidence B — first-time entrants

On the same Mikuni official page:
- Racer 5341 山道諄也 is marked `当地初出走`.
- Racer 5438 星田夢結 is marked `当地初出走`.

Their archived API race-card records also have local win / top-2 / top-3 all equal to zero. This independently confirms that all-zero local fields are used for entrants with no local starts in the aggregation context.

## Official evidence C — prior starts but all-zero outcomes

On the same official page, racer 5461 板頭里緒 is shown with a prior Mikuni appearance in 2026.07 and a sequence of finishes (6, 6, 6, 6, 6, 6, 5, 6), while the local win / top-2 / top-3 fields are all 0.0.

This is the contrasting case: the all-zero pattern can also describe a racer who did start locally but recorded no win, second, or third place during the displayed period.

## One-day prevalence check

A scan of repository file `data/20261216.json` found:
- 1,008 entrant records across the day's archived race cards;
- 67 records (6.65%) with local win rate exactly 0;
- all 67 also had local top-2 and local top-3 rates exactly 0.

This is a one-day prevalence check, not a historical population estimate. It demonstrates that the ambiguous all-zero pattern is recurring.

## Model / data implications

- Current `main.py` converts numeric 0 to 0.0 and treats it as a valid numeric value.
- The API race-card record does not carry a local-start denominator / validity flag for these fields.
- Do not globally convert zero to missing: some all-zero cases are real local starts with no podium.
- Do not leave the field unqualified in the model: some all-zero cases are explicitly no-start / first-start cases.
- Preserve the raw API fields and add a separate validity / denominator feature only when supported by official history.
- Until the validity feature is implemented and validated, test local-rate inclusion/exclusion only in shadow evaluation; do not change production weights.

## Next validation

1. Match all-zero entrants by registration number and venue to official three-year local history.
2. Label each as `no_starts_in_window`, `starts_no_top3`, or `unknown`.
3. Derive local starts / wins / top-2 / top-3 counts where the source provides them.
4. Compare baseline ranking against a shadow variant that excludes local percentages only for verified no-start cases.
5. Use time-separated validation and report sample count, hit rate, ROI, and uncertainty before considering production use.

## Related references

- Prior code audit: docs/local_win_rate_zero_value_audit.md
- API schema: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- API project: https://github.com/boatraceopenapi/api
