# Local-rate zero-value audit — 2026-12-16 三国 R1

Status: investigation / shadow-only. No production model changes.

## Confirmed source behavior

- The official BOATRACE site says local win-rate statistics are calculated over the period from January 1 two years before the month of the event through the day before pre-race inspection. This differs from national win rate (previous six months). See https://boatrace.jp/owsp/sp/extra/about.html.
- The daily JSON schema exposes `local_win_rate`, `local_top_2_percent`, and `local_top_3_percent` as numeric fields, but does not expose an explicit validity/starts-count field for those local statistics. See https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md.
- A separate boat-race data engineering analysis reports that local win-rate 0.00 can represent no local history / missing data filled with zero, rather than a genuine observed 0% rate. This is corroborating secondary evidence, not an official guarantee for every row: https://note.com/yutakacraft/n/n587b61dd9936.

## Case study: 三国 2026-12-16 R1 (venue code 10)

Source: `data/20261216.json`, `programs.stadiums["10"].races["1"].racers["1"]`.

Boat 1, 下條 雄太郎:
- national_win_rate = 7.30
- local_win_rate = 0
- local_top_2_percent = 0
- local_top_3_percent = 0

The stored prediction evaluation details ranked all six local_win_rate values, including boat 1's 0.00 as a valid numeric value. It assigned boat 1 last place for this metric. The six-lane score function in `main.py` calls `number()`, includes every non-None value, and ranks the values; it does not treat zero as missing. The prediction was made at 08:46:53 and selected:
- main: 5-4-1 / 5-4-3 / 5-1-4
- backup: 4-5-1 / 4-5-3 / 1-5-4
Actual result: 1-3-4 (逃げ), payout 600 yen.

This proves the implementation ranks the zero as a real value in this case. It does **not** prove that this single zero was definitely caused by no local starts, nor that treating it as missing would have changed the final six tickets to a hit.

## Proposed safe correction experiment

1. Preserve the existing baseline unchanged.
2. Create a shadow variant that marks local_win_rate as unavailable only when the local win rate, local 2-ren/3-ren percentages are all zero (candidate heuristic; verify against source records before treating as definitive).
3. If local data is unavailable, omit that metric for the affected racer and do not award bottom rank; compare only available racers or use a documented neutral/venue-prior fallback. Never silently convert missing to a low score.
4. Evaluate historical walk-forward by venue, racer local-history availability, and sample size. Report sample counts, top-1 hit rate, 3-ticket/6-ticket hit rate, payout, ROI, and confidence intervals.
5. Check false positives: genuine very low performance can exist, so require a reliable starts-count/official source confirmation where available.
6. Do not deploy unless forward validation improves hit rate without unacceptable ROI or coverage deterioration.

## Decision

Confirmed: current scorer treats numeric 0 as a valid lowest local-rate value. Strong evidence suggests some local 0.00 values encode unavailable local history. Not yet confirmed: exact meaning of every zero in this dataset, or performance impact of changing it. Production `main.py` and live predictions remain unchanged.
