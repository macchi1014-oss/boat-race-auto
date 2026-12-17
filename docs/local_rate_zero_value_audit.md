# Local-rate zero-value audit — expanded repository sample

Status: investigation / shadow-only. No production model changes.

## Executive finding

A scan of 24 daily JSON files from 2026-11-24 through 2026-12-17 found 22,608 racer-entry rows. Of these, 1,892 rows (8.37%) have `local_win_rate == 0`. In every one of those 1,892 rows, `local_top_2_percent` and `local_top_3_percent` were also 0. This repeated three-field zero pattern is strong evidence of a sentinel/missing-history representation in this feed, but the feed does not provide a local-start-count field in the inspected race-entry object. Therefore it is not proof that every such row means no local history.

## Source references

- BOATRACE official site: local statistics use a venue-specific period from January 1 of the year 24 months before the month of the event through the day before pre-race inspection; national statistics use the past six months. This describes the aggregation period, not the meaning of a zero: https://boatrace.jp/owsp/sp/extra/about.html
- BOATRACE official guide defines local win rate as the racer's record at the relevant venue: https://boatrace.jp/owpc/pc/extra/enjoy/guide/level2/l2_01_01_05.html
- Secondary data-engineering analysis reports that local 0.00 can encode thin/no local history rather than an observed 0% performance. It is not an official specification and should be treated as corroboration only: https://note.com/yutakacraft/n/n587b61dd9936

## Repository sample audit

- Files: 24 daily JSONs, `data/20261124.json` through `data/20261217.json`
- Date range: 2026-11-24 to 2026-12-17 inclusive
- Racer-entry rows: 22,608
- Rows with local_win_rate exactly 0: 1,892 (8.37%)
- Among those zero rows, rows where local 2-ren and 3-ren percentages were also 0: 1,892 (100%)
- This is a row-level sample, not 22,608 unique racers. It includes repeated racer appearances across race days.

Daily breakdown:
| Dates | Racer-entry rows | Local win rate = 0 | Rate |
|---|---:|---:|---:|
| Nov 24–Dec 1 (8 files) | 7,776 | 677 | 8.71% |
| Dec 2–Dec 9 (8 files) | 6,912 | 504 | 7.29% |
| Dec 10–Dec 17 (8 files) | 7,920 | 711 | 8.98% |
| Total | 22,608 | 1,892 | 8.37% |

## Current implementation behavior

In `main.py`:
1. `rank_scores()` includes every value for which `number()` returns a number. Therefore local `0.00` is ranked as a genuine low value.
2. In `predict_race()`, if fewer than six boats have a numeric value for a metric, the code clears that metric's entire ranking (`result = {}`). This avoids directly giving a missing boat zero points, but it also discards valid values from the other boats.
3. When all six local values are numeric, including one or more sentinel zeros, the local metric remains active and the zero-valued boats are ranked at the bottom.

These are two distinct behaviors and need separate tests.

## 三国 case study: 2026-12-16 R1 (venue code 10)

The prior race-specific note was corrected to use venue code 10. The prediction record and race result are documented in `docs/video_pilot_20261216_mikuni_r1_context.md`. Do not use the earlier superseded 江戸川/三国 mis-mapped analysis.

For this case, boat 1 had local win rate, local 2-ren, and local 3-ren all recorded as zero. The current scorer treated the local win-rate zero as an observed numeric value and ranked it last for that metric. This is an example consistent with the sentinel pattern, not proof of the underlying official start count.

## Recommended shadow experiments (do not deploy yet)

Run three variants against identical historical inputs and fixed time cutoffs:

A. Baseline: current production scoring, unchanged.

B. Zero-triplet-as-unavailable: only mark local statistics unavailable when all three local fields (win rate, 2-ren, 3-ren) are exactly zero. Keep single-field zeros untouched. This is a conservative heuristic pending confirmation against official entry-count data.

C. Partial-metric neutral treatment: when one or more boats lack a metric, rank only observed boats and assign missing boats a neutral expected rank score (not zero and not bottom rank). Compare this with the current all-or-nothing metric suppression. Normalize metric contribution so a metric with fewer observed boats does not silently change the total score scale.

Evaluate by chronological walk-forward, venue, racer, and missing-data pattern. Report:
- number of races and number of affected racer-entries;
- first-axis hit rate;
- main 3-ticket and combined 6-ticket hit rates;
- payout, ROI, and net return;
- confidence calibration and coverage;
- bootstrap confidence intervals or another uncertainty estimate.

Also inspect false positives: a genuinely low observed local record could theoretically produce zeros, and the current feed has no starts-count field in the inspected object. Seek official race-card/record evidence or a source with explicit local starts before treating the heuristic as ground truth.

## Decision

The repository sample confirms that local win-rate zeros are common (8.37%) and always co-occurred with zero local 2-ren and 3-ren values in this 24-file sample. The current model treats these as numeric lows. This is a high-priority data-quality issue worth shadow-testing. It is not yet a validated model improvement. Production `main.py`, ticket generation, and live predictions remain unchanged.
