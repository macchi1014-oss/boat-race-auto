# Video Review Research Protocol

Status: research-only. This protocol does not change live predictions, ticket selection, or main.py.

## Objective

Add observable race-video evidence to the existing numeric model. Distinguish underlying ability from race-specific execution, traffic, water/weather conditions, and interactions with other boats. Psychological explanations remain hypotheses unless independently supported; annotate visible behavior, not presumed mental states.

## Existing evidence to prioritize

The current data/second_gen_miss_cause_analysis.json snapshot covers 1,883 settled base_only races:
- 356 exact six-ticket hits (18.91%).
- 1,017 first-axis misses.
- 273 second-position misses.
- 182 third-position misses.
- 55 pairing misses.
- 510 misses where the first axis was correct (second + third + pairing).

These are retrospective ticket-error labels, not explanations of what happened on the water. Video review should explain a sample rather than assume the label is the cause.

## Sampling plan: first pilot

Review up to 30 races, subject to replay availability:
- 10 first-axis misses.
- 8 second-/third-position misses.
- 4 pairing misses.
- 4 exact hits, including high-payout hits where available.
- 4 cases where a lower-rated / longshot racer materially exceeded pre-race expectation, where identifiable from existing records.

Avoid selecting only dramatic races. Join date, venue, race number, prediction snapshot timestamp, pre-race inputs and result to each clip. Never use post-race information as a prediction feature.

## Video observation schema

For each race, record per relevant racer and per phase:

1. Start / approach: actual course, visible start position, relative launch, apparent start timing if reliably observable, lane change or disturbance.
2. First mark: chosen line (inside / middle / outside), turn entry, apparent speed retention, drift / wide turn, contact or avoidance, blocked route, loss of momentum.
3. Back straight and second mark: recovery, pursuit, defensive line, position gained/lost, response to other boats.
4. Final stretch: ability to maintain speed and position, late loss or gain.
5. Conditions: wind direction/speed and wave/water condition only when a reliable source exists; otherwise mark unknown.
6. Interactions: congestion, wake, obstruction, collision/avoidance, another boat's error, opening created by traffic.
7. Outcome context: whether the finish appears consistent with pre-race expectation, and which visible event most plausibly changed it.

Controlled labels:
- execution_error_observed
- traffic_or_blocked
- wake_or_water_effect
- contact_or_avoidance
- good_recovery
- position_defense
- unexpected_speed_or_drive
- no_clear_video_cause
- uncertain

For every label, add a short timestamp / phase note and confidence (high, medium, low). Multiple labels may apply. Separate direct observation from interpretation.

## Psychological and human factors

Do not label a racer as nervous, pressured, complacent, or mentally weak from a single clip. Record observable proxies instead (e.g. unusually conservative start relative to their own history, aborted line, visible hesitation, repeated execution variation) and test recurrence across races and contexts. Treat psychological explanations as hypotheses, never facts.

## Scoring and model integration

Initially keep video-derived features in a separate shadow dataset. Candidate features:
- turn execution consistency;
- ability to retain speed through the first mark;
- recovery after losing position;
- defense under pressure / traffic;
- performance under adverse water conditions;
- frequency of avoidable execution errors.

Do not change weights based on anecdotes. Require repeated observations across multiple races, sufficient sample size, and forward / time-separated validation. Compare current and video-augmented shadow models on identical races. Report hit rate, ROI, sample size, and uncertainty; inspect whether gains are concentrated in one venue, racer, or condition.

## Replay sourcing and limitations

Use official BOATCAST replay/live pages as the first lookup source. Availability and retention can vary by venue, date and event. Store the public replay page URL and exact date / venue / race number in the review record. Do not download, redistribute, or automate extraction of protected video unless the service explicitly permits it. If a clip is unavailable or cannot be inspected reliably, mark it unavailable; do not infer what happened.

The existing BOATCAST preview collector is not a race-video collector. Its current diagnostics show HTTP 403 from the holding-list endpoint and a cooldown skip. Do not treat preview TSV snapshots as video evidence.

## Pilot completion criteria

The pilot is useful only if:
- at least 20 races can be inspected reliably, or the access limitation is documented;
- repeated passes show reasonable consistency for key labels, where feasible;
- observations can be joined to pre-race data without leakage;
- video-derived features improve forward hit rate without unacceptable ROI degradation, or produce a clearly actionable explanation of misses.

No live model changes until these criteria and validation are met.
