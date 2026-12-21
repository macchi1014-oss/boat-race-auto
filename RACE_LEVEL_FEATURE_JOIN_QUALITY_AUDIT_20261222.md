# Race-level pre-race feature join quality audit (2026-12-22)

## Scope
Research-only audit on `research/multi-team-pilot`. No production code, prediction output, or live workflow was changed.

Checked official before-info snapshots and joined them to `data/racer_history.csv` by date, venue, race, and entry number. Prior-date ST features were checked by date, venue, race, and racer registration number. Snapshot choice is latest capture strictly before the race deadline.

## Three-day join coverage

| Date | Races | Six racer-history rows joined | Six valid exhibition times | Six normal numeric exhibition-start STs | Six valid course numbers | Six nonblank motor top-2 values | Six positive motor top-2 values |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-19 | 138 | 138 | 133 | 45 | 134 | 43 | 37 |
| 2026-12-20 | 168 | 168 | 167 | 56 | 168 | 42 | 37 |
| 2026-12-21 | 140 | 140 | 135 | 61 | 138 | 42 | 33 |
| **Total** | **446** | **446** | **435** | **162** | **440** | **127** | **107** |

All 446 races have six racer-history rows joined. All 446 also have six prior-date ST feature rows (checked separately against `second_gen_hierarchical_st_features.csv`).

## Data-quality findings

- Exhibition time is the strongest immediately usable race-level signal in this sample: six valid values in 435/446 races (97.5%).
- Course number is present and valid for all six boats in 440/446 races (98.7%).
- Exhibition-start ST must not be treated as an ordinary numeric variable without its flag. 277/446 races contain at least one `F` marker; across the sample there are 571 F-marked boats. F is a categorical false-start marker, not a negative numeric ST. Only 162/446 races have six normal numeric ST values. Keep separate features for normal ST values, F/L counts, and missingness.
- Motor top-2 percentage is not sufficiently reliable as a six-boat spread feature yet: only 127/446 races have six nonblank values, and only 107/446 have six positive values. Zero may be a valid measured value or an unavailable placeholder depending on source semantics; do not silently coerce zero to missing or interpret it as a true 0% without provenance.
- The prior-date hierarchical ST feature table joins to all six racers in all 446 races. This is a stable historical-form signal, but its values are shrunk estimates and sample-source / sample-count fields must be retained.
- A separate 2026-12-21 check found that treating null exhibition values as numeric zero can create a false 6-second-plus spread. The feature builder must reject nulls, non-finite values, and out-of-range exhibition values before calculating spreads.

## Recommended race-level columns

Build a six-row-per-race intermediate table first, then aggregate only with explicit coverage counts:
- `exhibition_time_range`, median, and each boat's deviation from race median (only if all six valid values).
- Normal numeric ST range and dispersion, plus `F_count`, `L_count`, and missing ST count as separate fields.
- Course-number validity and course changes relative to entry lane.
- Prior ST mean range and prior ST consistency (stddev) range, with six-boat sample-source and sample-count coverage.
- Motor top-2 range only when source semantics and six-boat coverage are verified; otherwise preserve missingness and exclude it from policy conditions.
- Existing main-axis concentration from the prediction table, joined by the same race key.

## Validation restrictions

The 2026-12-13–21 period has already been inspected in prior experiments and is not a fresh untouched holdout. Do not select thresholds or policies on it and then call it a forward test. Use it only for exploratory diagnostics. Freeze any candidate policy before scoring genuinely future dates. No adoption until hit rate, ROI, payout concentration, capped ROI, daily/venue stability, and drawdown are all assessed.

## Decision

**Proceed with a research-only race-level feature builder. Do not yet run a motor-gap condition or a blanket ST-spread condition.** First preserve ST flags and feature provenance, then evaluate the more complete exhibition-time and prior-date ST features. Production remains unchanged.
