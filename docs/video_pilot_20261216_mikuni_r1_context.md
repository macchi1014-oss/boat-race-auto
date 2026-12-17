# Corrected pilot context: 三国 2026-12-16 1R

Status: pre-review context only. The user reported successful playback of the official BOATCAST past-race page for 三国 2026-12-16 1R. This file does **not** claim that the video has been visually inspected by the research process.

## Identity correction

An earlier research note mistakenly read `programs.stadiums["3"]` (江戸川) as 三国. That earlier note is superseded and must not be used. 三国 is venue code 10 in the repository's daily JSON. This correction is based on the venue label/title in the race record and the official BOATCAST 三国 archive page.

## Race identity and result

- Date: 2026-12-16
- Venue: 三国 (venue code 10)
- Race: 1R, title: SODA杯 / みくにあさイチ
- Result: 1-3-4
- Winning technique: 逃げ
- Trifecta payout: 600 yen
- Result conditions: cloudy, wind 2 m west-southwest, wave 2 cm, air 5.0 C, water 9.0 C

## Pre-race data snapshot

| Boat | Racer | Class | National win rate | Local win rate | Motor top-2 % | Exhibition time | Exhibition ST |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | 下條 雄太郎 | A1 | 7.30 | not available (0 in source) | 30.41 | 6.69 | .21 |
| 2 | 平瀬 城啓 | B1 | 4.21 | 4.29 | 25.28 | 6.68 | .09 |
| 3 | 渡邊 雄斗 | B1 | 4.97 | 1.28 | 26.37 | 6.66 | .27 |
| 4 | 仲本 舜 | B1 | 4.20 | 4.47 | 35.52 | 6.66 | F.06 |
| 5 | 岡部 哲 | B1 | 4.93 | 4.94 | 34.20 | 6.66 | .17 |
| 6 | 三品 隆浩 | B1 | 4.61 | 4.89 | 36.07 | 6.70 | .19 |

Exhibition ST values prefixed with F are recorded as such in the source; they are not official race STs. A local rate of 0 for boat 1 is treated as unavailable/not established, not as a real 0% performance rate.

## Official race start and finish order

| Boat | Official race ST | Finish |
|---:|---:|---:|
| 1 | .15 | 1 |
| 2 | .21 | 6 |
| 3 | .25 | 2 |
| 4 | .23 | 3 |
| 5 | .32 | 4 |
| 6 | .25 | 5 |

## Frozen project prediction (recorded before close)

Source: `data/predictions.csv`, row `2026-12-16, stadium_number=10, race_number=1`, generated at 08:46:53 JST; scheduled close 08:51:00 JST.

- Main tickets: `5-4-1; 5-4-3; 5-1-4`
- Backup tickets: `4-5-1; 4-5-3; 1-5-4`
- Confidence score: 9.4 (relative medium)
- Actual result: `1-3-4` (from `data/race_analysis.csv`)
- Six-ticket hit: no
- Main first-axis boat: 5 (miss)
- Backup first-axis boats: 4 and 1; only the 1-axis group matched the winner, but neither 1-5-4 nor any ticket covered the actual 1-3-4 combination.

This is a useful first-axis and combination miss case. The project model's six candidates did not include boat 3 in second position with boat 4 third. Do not describe this as a prediction hit merely because the backup group contained boat 1 as first axis.

## External official forecast comparison (separate system)

The BOAT RACE official computer forecast PDF for this race marked boat 1 ◎ and boat 5 ○, and its trifecta suggestions included 1-5-4 / 1-4-5 / 1-5-6 / 1-4-6 / 1-6-5 / 1-6-4. This is not the project's forecast and is not used to score the project model. It provides a useful independent baseline for reviewing the strong inside-boat signal.

## Review priorities

1. Why did the project model rank boat 5 first despite boat 1's A1/national-win-rate advantage and inside course?
2. Did the 5-axis choice come mainly from local win rate, motor/exhibition interaction, or an unintended handling of boat 1's local win rate recorded as 0 (which should be treated as unavailable)?
3. Why did the six tickets omit 1-3-4, despite boats 3 and 4 having competitive exhibition times?
4. On video, inspect the start/first turn and subsequent turns for direct observable causes of boat 1's escape, boat 3's second place, and boat 4's third. Keep observed facts separate from model-feature hypotheses.

## Code-path finding: zero-valued local statistics

Inspection of `main.py` found that `rank_scores()` includes every value for which `number()` is not None. In `predict_race()`, `local_win_rate` is ranked as a normal higher-is-better metric. For this race, boat 1's source values were `local_win_rate=0.0`, `local_top_2_percent=0.0`, and `local_top_3_percent=0.0`; the prediction details ranked boat 1 last on local win rate and awarded it the lowest local-win-rate points.

This is a confirmed implementation behavior. It is **not yet confirmed** whether the three zero values mean no local sample, a true zero performance record, or a source-data convention. Treat this as a high-priority data-semantics audit, not proof that this alone caused the wrong first axis. Do not alter the live model until the meaning of zero is verified and a forward-only comparison is run.

Relevant code: `main.py` lines 125-149 (`rank_scores`) and 181-205 (metric ranking/availability). The code only treats `None` as missing; zero remains a valid ranked value. For this race, the five metrics were all considered available, so `local_win_rate` was not excluded.

## Video review questions (not yet answered)

1. How did boat 1 maintain the lead from the inside despite a .21 exhibition ST? (Compare actual race ST .15; do not assume exhibition ST predicts race ST.)
2. How did boat 3 secure second from course 3?
3. How did boat 4 secure third despite an exhibition F.06?
4. Did boat 2 lose position at the first mark, or later in the race?
5. What visible wake, contact, course, or momentum events shaped boats 5 and 6 finishing order?

## Annotation rule

Do not fill in any answer above until the corresponding video segment has actually been watched. Record timestamp/phase, direct observation, interpretation separately, and confidence. Do not infer psychological state from a single action.

## Data source

Repository file: `data/20261216.json`, `programs.stadiums["10"].races["1"]`. User-confirmed playback record: `data/video_archive_access_test.csv`. This context sheet is not a model input and does not change prediction logic.
