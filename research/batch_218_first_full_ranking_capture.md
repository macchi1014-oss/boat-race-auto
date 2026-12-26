# Batch 218 — First full-ranking capture and safe-push retry

Date: 2026-12-27 JST
Branch: `research/multi-team-pilot`

## First capture execution

Workflow run `52006904991`:
https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52006904991

Prediction generation and full-ranking validation both succeeded. The log reported:
- Tokyo date: 2026-12-27
- New predictions: 192
- Valid full rankings: 192
- Every validated row had 24 unique combinations and rank values 1..24.
- Probability shadow store: 2,976 rows; settled result store: 4,255 rows.

This confirms the research branch's producer can generate and validate the full 24-candidate ranking payload on real current-day race inputs.

## Initial persistence failure and cause

The first run failed only at the final Git push. A research report commit landed on the branch after the workflow checked out its starting SHA. The runner's normal fast-forward push was rejected (fetch-first). The generated files remained in that runner and were not persisted by that run. No force push was attempted.

## Corrective change

Updated `.github/workflows/research-forward-collector.yml` to fetch and rebase onto the latest research branch before pushing, retrying up to three times. This is a safe fast-forward approach; it does not force-push or touch `main`.

The updated workflow was refetched and verified (blob SHA `ee9386eae1fd4c5ff4948a046f4a40780fe27033`).

## Retry status

Retry run `52007049052` was triggered by the workflow update. At the time of this report it was still in progress at checkout; no completion or persistence success is claimed yet.

## Decision

- Full-ranking producer: PASS on 192 real current-day prediction rows.
- Full-ranking validation: PASS 192/192.
- First data commit: FAIL due to concurrent research-branch update, not prediction or schema failure.
- Safe-push fix: committed; retry pending.
- No new settled performance cohort has been evaluated. Hit rate / ROI impact is not yet measured.
- Production branch and production logic unchanged; adoption HOLD.
