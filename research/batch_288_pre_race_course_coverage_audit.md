# Batch 288 — Pre-race course feature coverage and source-agreement audit

Date: 2026-12-27
Branch: research/multi-team-pilot
Research only. No production files or live picks changed.

## Dataset and method

Audited the current main-branch `data/racer_history.csv` snapshot:
- 31,747 lines including header (31,746 boat rows).
- 5,291 race groups, all with six boat rows.
- Dates: 2026-11-24 through 2026-12-27.

For each race, counted populated values in `snapshot_course_number`, `race_preview_course_number`, `snapshot_captured_at`, `snapshot_minutes_before_deadline`, `snapshot_start_timing`, and `snapshot_exhibition_time`. This is a coverage audit, not a prediction-performance test.

## Main findings

| Field / condition | Race count | Coverage |
|---|---:|---:|
| All six boats have `snapshot_course_number` | 3,827 / 5,291 | 72.33% |
| At least one boat has `snapshot_course_number` | 3,855 / 5,291 | 72.86% |
| All six boats have `race_preview_course_number` | 5,250 / 5,291 | 99.23% |
| All six boats have `race_preview_course_number` and capture timestamps | 5,087 / 5,291 | 96.14% |
| All six boats have `race_preview_course_number` and positive minutes before deadline | 5,087 / 5,291 | 96.14% |
| All six boats have `snapshot_start_timing` | 3,339 / 5,291 | 63.11% |
| All six boats have `snapshot_exhibition_time` | 3,781 / 5,291 | 71.46% |

### Agreement check

Across 23,094 boat rows where both `snapshot_course_number` and `race_preview_course_number` were populated:
- Agreement: 23,094 (100%).
- Disagreement: 0.
- Invalid snapshot course values outside 1–6: 0.

This strongly supports investigating the preview-course field as a separately sourced pre-race feature when the snapshot-course field is absent. It does not prove that the preview value remains unchanged through the start; it is still a pre-race snapshot, not a result-time truth.

### Recent-period coverage

For 1,296 races dated 2026-12-20 through 2026-12-27:
- All six snapshot-course values: 1,271 (98.07%).
- All six preview-course values: 1,290 (99.54%).
- All six preview-course values plus capture timestamps: 1,271 (98.07%).
- All six snapshot ST values: 1,169 (90.20%).
- All six snapshot exhibition values: 1,264 (97.53%).

The lower full-period snapshot-course coverage is concentrated in earlier dates. Coverage improved substantially in the most recent eight-day segment.

## Interpretation

The earlier strict replay's no-fallback policy is conservative but may discard usable pre-race course information. A distinct research candidate is to use `race_preview_course_number` only when:
1. the preview course is a valid lane number 1–6;
2. `snapshot_captured_at` exists;
3. `snapshot_minutes_before_deadline` is positive;
4. no substitution from entry lane is performed.

The 100% overlap agreement is encouraging, but it does not establish the accuracy of the preview course in cases where the official snapshot field is missing. This candidate must be replayed separately, compared on identical paired races, and then frozen prospectively before any adoption discussion.

## Decision

- Keep the current strict snapshot-only candidate unchanged in its existing forward shadow.
- Do not retrofit the existing strict scorecard with the preview-course field.
- Add a separate research-only replay/forward-shadow variant for timestamp-gated preview course; preserve the old baseline and strict snapshot-only comparator.
- No production adoption. No hit-rate or ROI improvement claim is made by this coverage audit.
