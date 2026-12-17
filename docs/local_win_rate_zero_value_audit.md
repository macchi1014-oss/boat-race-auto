# Local Win Rate Zero-Value Audit

Date: 2026-12-17
Status: confirmed code behavior; source meaning of zero remains unverified.
Scope: research and data-quality audit only. No production prediction logic changed.

## Finding

In `main.py`, `number()` converts numeric values including `0` and `0.0` to floating-point zero. `rank_scores()` treats every non-None numeric value as available. Therefore a local win rate of `0.0` is currently ranked as a real value, not treated as missing.

The prediction path also requires all six boats to have a value for a metric before using that metric. If fewer than six values are present, the metric is excluded for that race. This protects against partial fields, but it does not protect against a source encoding an unknown / no-local-start value as numeric zero.

## What the source documentation establishes

The Boatrace Open API schema defines `local_win_rate` as a floating-point field meaning 当地勝率. It does not document that `0.0` means no starts, unavailable, or unknown. The API itself warns that collection / transformation can contain missing or incorrect data and that accuracy / completeness are not guaranteed.

Consequently, a numeric zero must not be reinterpreted as missing without checking the upstream collection code or comparing the same entrant against the official race card / source data.

## Impact and safe handling

- A genuine 0.0% local win rate is a valid poor performance value.
- A placeholder zero for no local starts is not a valid performance estimate.
- The current code cannot distinguish these cases from the numeric value alone.
- Do not blanket-convert all zeroes to missing; that would erase genuine zero-performance evidence.
- Do not change live weights or ranking until the upstream meaning is verified.

## Verification plan

1. Select historical race cards where the entrant's local starts are explicitly shown as zero, if the upstream data exposes that count.
2. Compare API `local_win_rate` with the official race-card value for those same entrants.
3. Include cases with known local starts and genuinely 0.0% win rate, if any, as a control group.
4. Record the API value, official value, local-start count, date, venue, and evidence URL.
5. Only then decide whether the data needs a separate `local_win_rate_valid` / local-start-count field or an upstream parser correction.

## Related case

The 2026-12-16 Mikuni R1 review note recorded boat 1 with local win rate and local top-2 / top-3 rates all at 0.0. That case is a useful audit candidate, not proof that zero means no local starts.

## References

- Boatrace Open API schema: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- API project limitations: https://github.com/boatraceopenapi/api
- Project prediction code: `main.py`, functions `number`, `rank_scores`, and `predict_race`
