# Joint racer-entry course model: subgroup stability audit (2026-12-23)

## Purpose
Audit the locked joint racer-entry course model (shrinkage k=8) by prior racer-entry sample count, entry lane, and venue. This is a subgroup analysis of the same Dec 17–21 holdout, not a new independent validation.

## Data and method
- Source: `data/racer_history.csv` on `research/multi-team-pilot`.
- Target dates: 2026-12-17 through 2026-12-21.
- Each target date is scored using only records strictly earlier than that date.
- 4,608 boat observations; 413 course changes (actual course differs from entry lane).
- Baseline: venue + entry six-course distribution with Dirichlet 0.5 smoothing.
- Candidate: racer + entry six-course distribution shrunk toward venue + entry distribution with fixed k=8:
  `(racer_entry_counts + 8 * venue_entry_probability) / (racer_entry_sample_count + 8)`.
- Metrics: top-1/top-2 course accuracy, multiclass logloss, multiclass Brier score. Lower logloss/Brier is better.
- The locked model and k=8 were not retuned on these subgroup results.

## Overall reproduction
| Metric | Baseline | Candidate | Difference |
|---|---:|---:|---:|
| Top-1 | 91.037% | 91.146% | +0.109 pp |
| Top-2 | 96.311% | 96.571% | +0.260 pp |
| Logloss | 0.383310 | 0.369617 | -0.013693 |
| Brier | 0.163707 | 0.157365 | -0.006342 |

Changed boats only (n=413):
- Top-1: 0.000% -> 1.211% (+1.211 pp)
- Top-2: 58.838% -> 61.743% (+2.906 pp)
- Logloss: 3.217411 -> 3.134458 (-0.082953)
- Brier: 1.637405 -> 1.565269 (-0.072136)

## By prior racer-entry sample count
| Prior samples | All n | All logloss delta | All Brier delta | Changed n | Changed top-2 delta | Changed logloss delta | Changed Brier delta |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 222 | 0.000000 | 0.000000 | 29 | 0.00 pp | 0.000000 | 0.000000 |
| 1 | 906 | -0.007142 | -0.002856 | 75 | +1.33 pp | -0.047089 | -0.034993 |
| 2–4 | 3,117 | -0.012169 | -0.005711 | 279 | +2.51 pp | -0.058971 | -0.064884 |
| 5–9 | 346 | -0.049645 | -0.024237 | 30 | +13.33 pp | -0.475836 | -0.302177 |
| 10+ | 17 | -0.089352 | -0.026556 | 0 | n/a | n/a | n/a |

Interpretation:
- No-history cases are unchanged, as expected: the candidate falls back to the venue-entry prior.
- The main useful support is the 2–4 prior-sample group (279 changed boats); both proper scoring rules improve and top-2 rises by 2.51 pp.
- The 5–9 group has the largest gains but only 30 changed observations, so it is not reliable evidence of a large effect.
- There are only 17 total observations in the 10+ bin; do not infer stability there.

## By entry lane
All observations show logloss and Brier improvement in lanes 4–6; lane 1 has a negligible logloss gain but a tiny Brier deterioration; lanes 2–3 are mixed and nearly flat. On changed boats:
- Lane 4 (n=84): top-2 +5.95 pp; logloss -0.126527; Brier -0.057905.
- Lane 5 (n=123): top-1 +3.25 pp; top-2 +2.44 pp; logloss -0.212068; Brier -0.142198.
- Lane 6 (n=105): top-1/top-2 +0.95 pp; logloss -0.053613; Brier -0.057111.
- Lanes 1–3 have weaker/mixed results; notably lane 1 changed boats (n=9) has worse logloss, while lane 3 (n=52) has better top-2 but slightly worse logloss.

## By venue
Among venues with at least 100 total observations, both logloss and Brier improve in 14 of 19 venues. Five venues are mixed or worse on at least one proper scoring rule. Changed-boat samples are small and uneven by venue; several venues have fewer than 10 changed observations. Therefore venue-specific promotion or suppression is not justified from this holdout.

## Decision
- Keep k=8 fixed and shadow-only.
- Do not introduce sample-count- or venue-specific k values: subgroup sizes are too small and this is a single five-day holdout.
- The most credible pattern is improvement for changed boats with 1–4 prior racer-entry samples, especially lanes 4–6, but this remains a historical holdout result.
- Wait for genuinely new, untouched dates and evaluate the frozen predictions before considering any production use.
- The source file currently ends on 2026-12-21; this audit does not constitute prospective validation after that date.
