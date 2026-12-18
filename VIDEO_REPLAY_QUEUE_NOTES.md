# JLC Replay Review Queue — operating notes

Updated: 2026-12-19

## Current authoritative status (2026-12-19)
- Actual visual review is complete for 2 user-provided races (Omura 2026-12-18 R1 and R2), with 11 timestamped annotation rows in `data/video_review_observations.csv`.
- Detailed review: `docs/video_review_20261218_omura_r1_r2.md`.
- The earlier historical notes below that say the observation log is empty or the review count is 0 describe the state at the time they were written; they are superseded by the 2026-12-19 user-provided clip review entry at the end of this file.
- These two same-venue/same-day clips are a pilot only. No validated racer tendency or live-model feature has been established; production predictions remain unchanged.
- Continue only with permitted public footage or user-provided clips that are allowed to be shared. Do not scrape, download, bypass DRM/player controls, or redistribute protected footage.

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


## JLC archive selector verification update (checked 2026-12-18)
- Inspected official JLC replay-selector pages for venues 03, 05, 06, 08, 17, 22 and 24.
- For 9 of the 12 candidates (IDs 03, 05, 06, 07, 08, 09, 10, 11, 12), the official venue page lists the 2026-12-17 event date and a 1R-12R selector row. The candidate CSV status was updated accordingly.
- Candidates 01 (venue 15), 02 and 04 (venue 22) remain without sufficient page evidence for the exact date/race selector.
- This verifies archive date and race-selector listing only. It does NOT verify that the exact player opens or plays. No video has been visually reviewed; observation log remains empty.
- Source pages inspected: JLC official replay selectors for venues 03, 05, 06, 08, 17, 22 and 24.


## Priority replay selector confirmation (2026-12-18)
- Opened JLC official replay selector pages for Tokoname (venue 08) and Omura (venue 24).
- Both pages list the 2026-12-17 event date and display the 7R selector button. This matches priority candidate 12 (Tokoname 7R, 90,500 yen, 6-4-1, まくり差し) and candidate 08 (Omura 7R, 43,420 yen, 6-5-1, まくり差し).
- Candidate CSV statuses for IDs 08 and 12 were upgraded to `official_7R_button_listed_playback_unverified`.
- This is exact race-button listing evidence, not playback verification. No video frame was observed; the observation CSV remains header-only. Do not call this a completed video review.
- Official pages: JLC Tokoname replay selector and JLC Omura replay selector.


## Tokoname 7R pre-review research (2026-12-18)
- Opened the official JLC Tokoname replay selector. The 2026-12-17 event row exposes 12 race buttons; clicking the seventh button in order (link id 12 in the page extraction) resolves to the image asset `7R.png`. This confirms the 7R selector label, not the video stream itself.
- The official streamer URL was attempted from this research environment but could not be opened. Therefore exact video playback and visual review remain unverified here.
- Public result data independently confirms Tokoname 7R: 6-4-1, decisive technique まくり差し, payout 90,500 yen. Entry/ST shown: boat 1 entered 1 course ST .11; boat 2 entered 2 ST .14; boat 3 entered 3 ST .29; boat 4 entered 4 ST .20; boat 6 entered 5 ST .09; boat 5 entered 6 ST .07. This gives a concrete review checklist: confirm whether boat 6's 5-course move was made before/at the start or developed during the approach, then track boat 4's second-place path and boat 1's retention of third.
- Data quality caution: the existing candidate CSV lists wind 6 m/s and wave 6 cm for this race, while a separately retrieved public race-result page reports wind 2 m/s and wave 1 cm. Do not use the candidate CSV weather fields as verified until reconciled against the official race record.
- No visual observations have been entered. Result-derived notes are not video observations and must not be used as substitutes.


## Alternative official video route check (2026-12-18)
- Checked the JLC official YouTube channel search for Tokoname 2026-12-17 7R / the target event. Search surfaced older Tokoname full-day streams, but no matching upload for this target race. Therefore YouTube is a useful lawful alternative for races that JLC actually publishes there, but it does not solve this specific race.
- JLC's official site describes its video distribution across internet, SNS, YouTube, CS and cable; its official channel publishes selected full-day live streams and archives. Availability is selective, so do not assume every ordinary race is on YouTube.
- JLC's official mobile FAQ says replay viewing is free, supports Android + Chrome, and offers race replays from the past six meets. The official streamer URL still fails to open in this research browser; the selector page is visible but that does not establish video playback here.
- Copyright caution: JLC's site terms state that video content belongs to JLC or third-party rights holders and prohibit unauthorized reproduction/reuse. No scraping, downloading, screen-recording workflow, DRM bypass, or redistribution will be attempted. For model-side visual review, use an officially accessible video source or a user-provided input only where the service's terms and ChatGPT upload rules allow it.
- Corrected candidate 12 weather fields in `data/jlc_recent_replay_candidates_20261217.csv` to wind 2 m/s and wave 1 cm, matching the retrieved race-result record (previous candidate row's 6/6 was wrong). This is a data correction, not a video observation.
- Current actual video observation count remains 0; no video-derived model feature has been added.


## Official Tokoname YouTube route found for the target date (2026-12-18)
- The BOATRACE Tokoname official YouTube program table lists daily `本場実況` streams for the 2026-12-13 to 2026-12-18 series, including 2026-12-17. This is a stronger date-specific route than the JLC selector-only evidence.
- The official program-table entry for 12/17 links to `https://youtube.com/live/LtbOq9vvTko`. The official page labels it as the venue's `本場実況` stream. The exact 7R segment, whether the video remains playable, and whether it contains full race footage are still unverified in this research browser.
- Candidate 12 (Tokoname 7R) has been added to `data/official_video_routes_20261217.csv` with the official listing URL and direct video URL. Status is deliberately `official_venue_program_lists_2026-12-17_video_playback_unverified`.
- This is an actionable route for the user to open once if needed, but it is not yet an observation. Do not mark any visual observations or video playback as completed until actual playback/frames are confirmed.
- BOATCAST's official archive also lists full-day 1-12R videos, including Tokoname's 2026-11-29 SG final-day stream, proving a second official archive path exists for selected events. This is a historical backup corpus, not the same date as candidate 12.
- Current video observation count remains 0; live model unchanged.


## Re-check of Tokoname official YouTube route (2026-12-18, clarification)
- A fresh search of the official Tokoname channel found its live-stream schedule for the 2026-12-13 to 12-18 series. The official channel page lists a `BRとこなめ公式レースライブ` stream for the series' 5th day, which corresponds to the 2026-12-17 race date; the stream description on the prior-day official video says all races are streamed and lists future daily stream dates.
- Official channel: `https://www.youtube.com/@tokotan08/streams`. Search result identifies the channel as the BOATRACE Tokoname official channel and lists the 5th-day stream slot. This supports that an official full-day stream was scheduled, but does not yet expose a verified direct video ID for the 12/17 stream in this research environment.
- The previously stored `https://youtube.com/live/LtbOq9vvTko` link could not be independently matched to the 12/17 5th-day stream title/date in a fresh YouTube search, and direct opening was unavailable to the research browser. Keep it as an unverified candidate link, not a confirmed 7R video link.
- The official BOATCAST venue page also exposes race-by-race buttons for the active Tokoname stream and confirms this venue's video is presented as a full race-day feed; current page is for 12/16 (4th day), not 12/17. It is useful as a navigation model, not proof of the target date's archived availability.
- Updated `data/official_video_routes_20261217.csv` to separate (a) the unverified direct link from (b) the official channel's 5th-day stream listing with no direct video ID yet.
- No playback verified by this research environment; no video observation records; no model changes.


## All-venue official YouTube directory and BOATCAST archive sampling (2026-12-18)
- BOATCAST's official channel directory lists official YouTube channels for all 24 venues. The links were opened/resolved from the directory and recorded in `data/official_venue_youtube_channels.csv`. This establishes official channel endpoints, not that every channel regularly streams full race footage or retains replay archives.
- BOATCAST's LIVE archive index shows multiple venue/day full-day `1〜12R` archive entries, not only Tokoname: examples include Toda (Dec 9-14), Amagasaki (Dec 9-13), Gamagori (Dec 6-11), Tokuyama (Dec 6-8), Biwako (Dec 6-7), Shimonoseki (Dec 1-5), and Fukuoka (Nov 19-24). Availability is selective, not universal.
- First-pass workflow: search BOATCAST archive by venue/date; if absent, check that venue's official YouTube channel and its live/streams tab. A directory entry alone is not proof of full-race stream availability.
- Official BOATRACE media page describes BOATCAST as an official video service with special live streams and daily video content. The official broadcast page describes the BOATRACE YouTube channel's live coverage mainly around major events. Do not assume ordinary races are all archived.
- Current video observation count remains 0. No model changes. Only video route discovery and indexing progressed.


## BOATCAST archive link sampling and date-metadata mismatch (2026-12-18)
- Opened three BOATCAST archive detail pages from the LIVE archive index and resolved their embedded YouTube video IDs: Omura `Q6KRCDZOTfk`, Toda `36FUGEZl-LM`, Amagasaki `-00CNA5bAk4`. Each BOATCAST title explicitly says `1〜12R`, so they are full-day race-feed candidates.
- Important integrity issue: the archive index labels these as 12/16 (Omura), 12/14 (Toda), and 12/13 (Amagasaki), but the detail pages' own metadata show 2026/12/8, 2026/12/11, and 2026/12/10 respectively. These must NOT be used as confirmed target-date footage until the discrepancy is resolved. The embedded YouTube links are available from the BOATCAST detail pages, but this research browser cannot open the YouTube embeds.
- Stored these records in `data/boatcast_archive_sample_20261218.csv`, preserving both dates and marking `detail_metadata_date_mismatch`.
- Current visual observation count remains 0. No model changes. This is a route-indexing step only.


## BOATCAST archive date discrepancy resolved (2026-12-18)
- Re-opened the official archive index and its linked detail pages. The index date is the race-day listing date; the detail page's visible date field is a separate page publication/registration date, not the race date. The three earlier "mismatch" flags were false alarms.
- Verified against official race calendars/results: Omura 12/16 is the Grand Prix 2nd day (official schedule: 12/15 opening, 12/16 day 2); Toda 12/14 is the Rookie Series final day (official schedule: 12/9 opening through 12/14 final); Amagasaki 12/13 is the Venus Series final day (official schedule: 12/8-13, final on 12/13).
- BOATCAST detail pages explicitly identify each stream as a full-day 1〜12R race live. YouTube video IDs are present in the embedded link metadata. This is now classified as race-date confirmed + full-day stream listed; playback/visual review still not performed by the research process.
- Corrected `data/boatcast_archive_sample_20261218.csv` statuses and notes. Do not use the detail-page publication date as the race date in future archive matching.
- Evidence URLs: `https://boatcast.jp/live/index.html`, `https://boatcast.jp/live/020646.html`, `https://boatcast.jp/live/020514.html`, `https://boatcast.jp/live/020539.html`, official race calendar `https://www.boatrace.jp/owpc/pc/race/raceindex?hd=20261214&jcd=02`, official Amagasaki results `https://www.boatrace-amagasaki.jp/modules/raceinfo/?page=index_resultlist&resultday=20261213`.
- Video observation count remains 0; no model changes.


## User-provided clip review — 2026-12-19
- The user supplied two clips: `1000002245.mp4` (BOATCAST phone screen recording, Omura 1R, 2026-12-18) and `1000002246.mp4` (landscape replay footage, Omura 2R, 2026-12-18).
- Both race identities were matched to `data/20261218.json` (venue 24, Omura). First-pass visual review was performed on the uploaded clips; 11 timestamped observation rows were added to `data/video_review_observations.csv`.
- R1 clip is about 55 seconds and ends with the phone notification shade; R2 clip is about 121 seconds and has camera cuts / incomplete continuous tracking. The exact start is not fully observable in R2; finish sequence is not reliably captured in either clip.
- Observations are intentionally cautious: boat 1's inside/leading line is visible in both clips; the chasing group includes boats 2 and 6 in the sampled R2 views, but no definite contact, obstruction, or wake-caused loss is established. R1 boat 6's route to second place is not explained by the partial footage.
- Detailed first-pass note: `docs/video_review_20261218_omura_r1_r2.md`.
- This updates the earlier count: visual review now covers 2 races / 11 annotation rows. These are preliminary observations, not validated racer tendencies and not a basis for live-model changes.
