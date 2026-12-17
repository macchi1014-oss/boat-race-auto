# JLC Replay Review Queue — operating notes

Updated: 2026-12-18

## What is confirmed
- The user confirmed that a JLC smartphone replay URL using the pattern
  `https://livebb.jlc.ne.jp/bb_top/sp_bb/streamer/streamer26pj.php?jo=13&race=01&date=20261216`
  displayed and played the Amagasaki 1R replay on their Android device.
- JLC's official smartphone Q&A says Android + Chrome is the supported viewing combination and that race replays are available for the past six meets/series ("過去6節"). This is a viewing feature, not permission or an API for automated extraction.
- The 30 pilot candidates are listed in `data/video_review_pilot_candidates.csv`.
- Candidate URL patterns have been generated in `data/jlc_replay_url_queue.csv`.

## Important limitations
- Every URL in the queue is generated from the user-confirmed URL pattern, but individual playback is unverified.
- The six-meet archive window may mean some older pilot candidates have already expired. Do not assume availability based on URL generation.
- Do not scrape, download, record, bypass player controls/DRM, or redistribute JLC video without explicit permission.
- No video has yet been visually reviewed by the research process. `data/video_review_observations.csv` remains the only valid observation log; do not create observations from race-result data or screenshots of the player shell.

## Review workflow
1. Select the highest-value candidate still inside JLC's available archive window.
2. Verify its official page opens and the specific race actually plays. Record this as playback verification only.
3. If a lawful, authorized video-input route becomes available, review start, approach to turn 1, turn 1 exit, backstretch, turn 2, and finish.
4. Log each observed boat/phase/timestamp separately in `data/video_review_observations.csv`, distinguishing direct observation from inference and assigning confidence.
5. Keep video-derived features separate from existing model inputs until a prospective shadow evaluation demonstrates value.

## Current status
- URL queue: 30 generated entries.
- Individual URL playback verified: 0 in this queue.
- Playback confirmed by user elsewhere: 三国 2026-12-16 1R (playback access only).
- Actual visual observation records: 0.
- Live prediction model changes from video research: 0.


## Recent candidate batch (2026-12-17)
- Added `data/jlc_recent_replay_candidates_20261217.csv` with 12 candidate races selected from the completed 2026-12-17 results dataset (156 completed races scanned).
- The batch prioritizes high-payout and varied race outcomes/decisive techniques to expose different race-development patterns; it is a research shortlist, not a claim that every replay is available.
- All 12 JLC player URLs are generated from the URL pattern previously confirmed by the user. Exact race playback remains unverified for every row.
- Official JLC replay selector pages surfaced current 2026-12-17 event listings for selected venues (including Tokoname, Omura, Tokuyama, Tamagawa and Amagasaki), but a listing is not proof that each selected race button plays. Continue to verify exact race availability individually.
- The observation log remains empty; no video-derived observations and no live model changes have been made.
