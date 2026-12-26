# Batch 251 — Forward-capture quality root-cause audit

Date: 2026-12-27 (JST)
Branch: `research/multi-team-pilot`
Status: diagnosis only; no production scorer, weights, tickets, stake, or schedule changed.

## Findings

### 1. Current-day ranking serialization is healthy

Parsed `data/predictions.csv` and `data/predictions_probability_shadow.csv` from the research branch.

- Prediction rows: 4,662
- Probability-shadow rows: 2,976
- 2026-12-27 prediction rows: 192
- 2026-12-27 probability-shadow rows: 192
- Current-day full 24-candidate ranking JSON: 192/192 valid
- Current-day ranking timestamps: 08:34:44–08:34:45 JST
- Current-day prediction/shadow timestamps align.

The strict audit's `invalid_24_candidate_ranking: 2,773` count is predominantly a legacy-data compatibility issue: historical prediction rows predate the full-ranking capture fields. It is not evidence that the new Dec 27 rows are malformed. Do not use that aggregate count as a current-day ranking failure rate.

### 2. The immediate current-day blocker is missing official course/exhibition information

Latest research quality audit:

- `eligible_settled_count: 0`
- `incomplete_course_or_exhibition_inputs: 190`
- `missing_probability_shadow: 1,686`
- `timestamp_mismatch: 11`
- `outside_near_deadline_window: 1`
- `eligible_but_unsettled: 1`

For Dec 27, the probability shadow reports `course_known_count=0` on 190 of 192 races; only 2 have all six courses. The current-day prediction rows all have the required 24-candidate ranking and aligned timestamps.

### 3. Official pre-race capture shows upstream preview fields were not yet published

Main-branch `data/official_beforeinfo_capture_diagnostics.json` at 08:34:01 JST reports:

- 192 races checked; 13 races attempted within the 120-minute collection horizon.
- 2 races had all three official fields (exhibition time, course number, start timing) for all six boats.
- 11 races were deferred because preview values were not available or recognized.
- Example page diagnostics show the official page loaded, but the exhibition cells and start-time selectors were blank.
- A historical parser probe succeeded with six values for all three fields, so this observation does not by itself establish a parser regression.

Research import audit reports only 3 snapshot rows across 2 races, latest capture 08:34:01 JST. The research prediction rows were generated immediately afterward at 08:34:44–45 JST.

### 4. Workflow cadence is configured, but continuous scheduled execution is not yet demonstrated

- Main workflow `.github/workflows/main.yml` is configured for 07, 22, 37, and 52 minutes past each hour.
- Near-deadline workflow `.github/workflows/near-deadline-snapshot.yml` is configured for every five minutes at offset minute marks, and also triggers after successful `Boat Race Auto` runs.
- Recent visible run history contains manual dispatches and workflow-run-triggered snapshot jobs; it does not yet demonstrate a sustained series of scheduled near-deadline captures.
- The 08:45 manual `Boat Race Auto` run was still in progress at the time of this audit; its downstream snapshot job and research-branch refresh were not yet verified.

## Decision

HOLD all model changes. The new current-day rank capture is functioning, but the strict sample is not yet available because official preview/course data is absent for most current-day races and the required same-cycle 12–20-minute capture has not been demonstrated. Continue monitoring actual scheduled runs and the next near-deadline capture. Do not loosen the quality gate or infer a hit-rate/ROI improvement from these incomplete rows.

## Next checks

1. Verify completion of the 08:45 main run and its downstream near-deadline capture.
2. Confirm whether scheduled near-deadline runs actually occur, rather than relying only on workflow configuration.
3. Compare the next official preview capture against the same race's generated prediction timestamp and course/exhibition coverage.
4. Once settled, run the existing strict gate unchanged and only then evaluate hit rate, ROI, and calibration.
