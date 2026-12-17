# 1-Mark Super-Slow Video Review Guide

Status: research-only. This guide defines how to annotate official slow-motion clips. It does not claim that any clip has been visually reviewed and does not affect live predictions.

## Scope

Use official BOATCAST pages and only playback that is publicly available through the official player. Record page metadata and race identity separately from visual observations. Do not download protected media, extract streams, bypass player controls, or infer unseen events.

## What to inspect

For each boat, annotate only what is visible:

1. Approach and setup: course, relative position, approach angle, and whether the boat appears to hold or alter its line.
2. Turn entry: timing relative to nearby boats, entry angle, and whether another boat constrains the line.
3. Turn execution: inside / middle / outside path, visible steering / hull attitude where discernible, apparent drift or overrun, and contact / avoidance.
4. Exit: direction and stability after the apex, relative acceleration only when the footage supports comparison, and whether the boat is blocked by wake or traffic.
5. Outcome: position immediately after the mark, not just final placing.

## Controlled labels

- line_inside
- line_middle
- line_outside
- early_turn_entry
- late_turn_entry
- turn_overrun_or_wide
- turn_line_held
- turn_exit_clean
- turn_exit_delayed
- wake_interference_visible
- traffic_blocked_visible
- contact_or_avoidance_visible
- position_gained_at_mark
- position_lost_at_mark
- unclear_from_angle

These labels describe visible events, not skill or intent. A label may be omitted if the camera angle or frame rate does not support it.

## Required annotation fields

Each observation must include:
- source reference ID and official page URL;
- event date, venue, race number, and boat number;
- video phase and approximate timestamp;
- direct observation in neutral language;
- controlled label;
- confidence: high / medium / low;
- camera limitation / occlusion note;
- reviewer and review date.

Keep interpretation in a separate field from direct observation. Do not infer nervousness, confidence, fatigue, or psychological state from a single maneuver.

## Technique profile rules

Do not create racer technique scores from a single highlight or a winner-only sample. Build profiles only after repeated observations across different venues, courses, race situations, and opponents. Track both successful and unsuccessful execution. Preserve sample counts and confidence; unknown is not zero.

## Use in prediction research

Treat slow-motion footage as technique-reference material unless it can be linked to a specific historical race and its pre-race snapshot. Never use post-race video observations as if they were known before that race. Keep video features in a shadow dataset and compare against the existing model on identical, time-separated races. No production weight changes until forward validation demonstrates a repeatable improvement in hit rate without unacceptable ROI degradation.
