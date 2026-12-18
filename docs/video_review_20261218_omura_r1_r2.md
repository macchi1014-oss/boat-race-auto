# User-provided video pilot — Omura 2026-12-18 R1 and R2

Status: first-pass visual observations entered; research-only. No live model changes.

## Clip identity and scope

- `1000002245.mp4`: phone screen recording of BOATCAST, visibly labelled 大村 1R and 2026/12/18. Approx. 55 seconds. The Android notification shade appears at the end.
- `1000002246.mp4`: landscape replay footage visibly labelled 大村 2R. Approx. 121 seconds. The recording contains broadcast camera cuts and does not provide continuous tracking of every boat throughout the entire race.
- The matching official race records in `data/20261218.json` identify both races as Omura (venue 24), 2026-12-18. R1 result 1-6-2; R2 result 1-2-6. These result records were used only to join race identity and later evaluate coverage, not to invent video observations.

## First-pass observations

### Omura 1R

- The recording includes the approach toward the start area, distance markers around 150m to 100m, and a later broadcast `スタート正常` overlay. It does not allow reliable measurement of each boat's actual launch timing.
- Around the first turn, the fleet compresses. Boat 1 (white) is on the inside/leading route in the sampled frames.
- In later straight and turn views, boat 1 remains visibly toward the front. Boats 6 (green) and 2 (black) appear in the chasing group, but the recording and camera cuts do not establish one decisive move explaining their eventual second and third places.
- The notification shade appears at the end; the finish is not reliably captured.

### Omura 2R

- The clip begins after the start, around the first-mark action. The broadcast overlay says `スタート正常`, but the start sequence itself is absent.
- Boat 1 (white) is visibly on the inside/leading line around the first mark and establishes a lead on the following straight.
- Boats 2 (black) and 6 (green) appear in the chasing group in later sampled views. Multiple wake trails overlap around the turns, but no causal loss of momentum, contact, or forced avoidance can be confirmed.
- The recording does not provide continuous enough tracking or a clearly captured finish to assign a specific maneuver as the cause of the 1-2-6 result.

## Data handling

- Eleven first-pass annotation rows were added to `data/video_review_observations.csv` with clip-relative timestamps, controlled labels, confidence, and evidence scope.
- Direct visual observations are kept separate from interpretation. Low confidence is used where camera cuts, resolution, or partial capture prevent reliable boat tracking.
- These are not yet validated racer tendencies. Two clips from the same venue and day are a small pilot, not evidence for changing prediction weights.
- No video-derived features have been added to the live prediction model. The next useful sample is a different venue/day and a race with a clearly captured first mark through finish, especially a model miss where the video can distinguish execution error from traffic or normal variance.

## Audit note

This first pass was made from the user-provided video files. It does not claim automated access to, downloading of, or extraction from a protected replay service.
