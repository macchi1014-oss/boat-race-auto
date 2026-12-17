# Official Race Video Acquisition Workflow

Status: research-only. This workflow does not download, copy, redistribute, or alter protected video, and does not change live predictions.

## Purpose

Build a reliable path from a settled race in the prediction dataset to an official replay that can be inspected for race-development evidence. "Acquire" here means locating and opening the authorized playback source and recording its metadata; it does not mean extracting the media file.

## Source order

1. **BOATCAST Race LIVE / replay**: https://boatcast.jp/index.html?nav=navRaceLive
   - Select the venue.
   - Use the venue's **過去のレース** area, not **展示リプレイ**.
   - Confirm the exact date and race number in the page before marking a replay as found.
2. **BOATCAST video archive**: https://boatcast.jp/vod/index.html
   - Search the official video catalogue for a day-level race programme (often titled with venue, event, day, and "1〜12R").
   - Open the programme and confirm that the target race is actually selectable/playable.
   - A programme page is not proof that every individual race segment is present.
3. **JLC official replay lists**: venue-specific `livebb.jlc.ne.jp/bb_top/sp_bb/vod_<venue>.php` pages expose past-race day and race-number choices. Confirm the exact date and race; a listed button is not proof of successful playback.
4. **Official venue replay archives**: use where a venue publishes its own replay index / day pages (for example, Suminoe's official replay archive). Confirm the exact day and race player; keep exhibition and race playback separate.
5. **Other official BOATRACE / venue channels**: use only where the official replay route is unavailable and the target replay is publicly offered there.

## Retrieval record

For each target race, record:
- race date (YYYY-MM-DD), venue code/name, race number;
- official page URL and page title;
- source type: boatcast_past_race, boatcast_day_programme, or other_official;
- verification state: not_checked, date_listed, race_segment_confirmed, playback_confirmed, unavailable, or access_error;
- check timestamp (JST), reason if unavailable, and reviewer;
- whether the replay contains the start, first mark, backstretch, second mark, and finish.

Only playback_confirmed may enter the video-review queue. A venue landing page or a search result alone is not enough.

## What automation may do

- Join settled race records to candidate date / venue / race number.
- Prepare official search/open URLs and a review queue.
- Record page metadata and a human-confirmed availability state.
- Process user-provided clips or frames when the user has the right to provide them for analysis.
- Store observations and derived labels in a separate shadow dataset.

## What automation must not do

- Bypass access controls, anti-bot checks, geographic restrictions, or player protections.
- Guess undocumented media URLs, extract stream manifests, or download/copy protected video.
- Run high-volume requests or repeatedly probe endpoints.
- Treat preview / exhibition TSV data as race footage.
- Mark a replay available based only on a guessed URL, search snippet, venue page, or date archive presence.

BOATCAST's site policy says its content is copyright-protected and prohibits unauthorized use beyond legally permitted exceptions; it also prohibits actions such as unauthorized access and excessive traffic that interfere with the service. Follow the current policy and any item-specific terms.

## Review pipeline

1. Select a stratified candidate from data/video_review_pilot_candidates.csv.
2. Open the official replay page and verify date + venue + race number + actual playback.
3. Mark the replay state. If it cannot be played, record the reason and move to the next candidate; do not infer the race action.
4. Review visible race phases and annotate observable facts only:
   - start / launch and course;
   - first-mark entry and turn execution;
   - traffic, wake, obstruction, contact / avoidance;
   - recovery and position defense;
   - finish / speed retention.
5. Use controlled labels from VIDEO_RESEARCH_PROTOCOL.md; separate direct observation from interpretation and record confidence.
6. Keep all video-derived fields in a shadow dataset and test on time-separated races before any production-model change.

## Current known limitation

direct_boatcast_preview_capture.py collects preview-related TSV fields; it is not a video collector. Its prior diagnostics showed an HTTP 403 from a holding-list endpoint. Do not extend that collector into video extraction. First validate official playback access and the source's permitted use.

## Official references

- BOATCAST Race LIVE: https://boatcast.jp/index.html?nav=navRaceLive
- JLC official replay list (Amagasaki): https://livebb.jlc.ne.jp/bb_top/sp_bb/vod_13.php
- JLC official replay list (Tokuyama): https://livebb.jlc.ne.jp/bb_top/sp_bb/vod_18.php
- JLC official replay list (Shimonoseki): https://livebb.jlc.ne.jp/bb_top/sp_bb/vod_19.php
- Suminoe official replay archive: https://www.boatrace-suminoe.jp/sp/replay/replay_index.htm
- BOATCAST video catalogue: https://boatcast.jp/vod/index.html
- BOATCAST site policy: https://boatcast.jp/static/sitepolicy/index.html
