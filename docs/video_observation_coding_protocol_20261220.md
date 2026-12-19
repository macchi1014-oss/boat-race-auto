# Video observation coding protocol (2026-12-20)

## Purpose
Use user-supplied or publicly viewable race footage to explain *how* a predicted boat gained or lost position, without treating the final result as proof of the cause. This is a research annotation standard, not a live prediction rule.

## Capture scope
- Do not require a full race if upload limits prevent it. Keep one continuous segment as supplied; do not ask the user to split it.
- Record exact clip duration, resolution, frame rate, venue/race if visible, and whether the clip includes: pre-start, countdown/start, first turn, middle laps, final turn/finish.
- Mark missing sections as not observed. Never infer an unseen start, incident, or finish.
- Record clip timestamps, not broadcast race-clock timestamps. If the phone recording begins after the broadcast has started, state that.

## Observation layers
1. **Start / launch:** visible lane order, acceleration impression, separation at launch, obvious start-line timing only when legible. Do not invent numerical ST from apparent boat position.
2. **First turn:** entry order, inside/outside route, overlap, turn radius, exit order and visible speed separation.
3. **Wake / water interaction:** which boat's route crosses another's wake, visible bounce or loss of line, recovery, and whether the effect is sustained.
4. **Position change:** before/after order at named checkpoints. Attribute an overtake only when both boats are visible before and after.
5. **Disadvantage / error:** code only a visible event (e.g. clear route obstruction, visibly wide turn, loss of line, contact, stall-like loss of speed). A bad finishing position alone is not evidence of a mistake.
6. **Finish:** order only if the finish line and boats are sufficiently clear; otherwise record finish-area footage present, order unverified.

## Separate observation from interpretation
Each note must use one of these evidence labels:
- `direct_observation`: visible event or broadcast text.
- `interpretation`: plausible explanation supported by visible sequence, but not uniquely proven.
- `unknown`: the relevant event is outside the clip or obscured.

Use these confidence levels:
- **high:** event is clear and repeated/continuous enough to identify.
- **medium:** visible but interrupted by camera cut, overlap, spray, or partial occlusion.
- **low:** ambiguous view; retain only as a hypothesis and do not use as a model feature.

## Cause attribution rule
For every claimed disadvantage, compare:
- **own-action candidate:** the boat's own route/turn/launch visibly creates the loss;
- **external-interference candidate:** wake, contact, or another boat's route visibly affects it;
- **race-flow/luck candidate:** position changes because several boats converge or another boat loses position, without a clear own error;
- **unresolved:** available frames cannot distinguish the above.

Do not force one cause. Multiple labels or unresolved are valid. A causal label requires a before-and-after view of the relevant boat and enough context to identify the event. Broadcast odds, commentary, and the eventual result are not proof of cause.

## Minimum record per clip
- Clip ID; venue/race; date only if independently visible/known.
- Duration / resolution / FPS.
- Scope flags and timestamp ranges.
- For each key event: clip timestamp, boat/lane if identifiable, direct observation, interpretation (if any), evidence label, confidence, and limitation.
- Keep exact result and payout in a separate evaluation source. Do not backfill them into visual observations.

## Current pilot: Omura 6R
- The 225.83-second clip (1920x852, ~30.21 FPS) includes a visible countdown/start-normal overlay, first-turn/wake views, later position/gap views, and a finish-area sequence.
- A sampled-frame index was added to `data/video_review_observations.csv` as U2620-06.
- Camera cuts interrupt continuous boat tracking. Numerical ST, precise turn speed, specific mistake/wake causality, and final order remain unverified from this annotation.
- This pilot is suitable for broad race-flow and wake-context observation, but not yet for a reliable lane-specific causal model.

## Research use
Accumulate observations first. Only convert a video-derived cue into a candidate feature after it is defined consistently, can be recorded across multiple clips, and is tested on a later untouched date/race cohort. Video annotations must not change production predictions during collection.
