# Batch 245 — Forward-capture rejection cohort decomposition

Date: 2026-12-27 (JST)

## Scope
Research-only audit of the latest persisted strict forward-capture quality audit and official beforeinfo diagnostics. No model, scorer, production workflow schedule, or live ticket changes.

## Source snapshots
- `data/forward_capture_quality_audit.json` on `research/multi-team-pilot`, blob SHA `69bbddd30177b757c49b2699c786caa7b9231770`.
- `data/research_official_snapshot_import_audit.json` on `research/multi-team-pilot`, blob SHA `c608552147f11d9228773e6464e634f5d5fe3702`.
- `data/official_beforeinfo_capture_diagnostics.json` on `main`, blob SHA `5813d85333ba9b14f979ac3ec49e41f5a7528394`.

## Findings

The audit classified 4,662 prediction keys into mutually exclusive first-failure cohorts:
- 2,773 invalid/missing 24-candidate rankings (59.48%).
- 1,686 missing probability-shadow rows (36.16%).
- 11 prediction/shadow timestamp mismatches (0.24%).
- 192 incomplete course or exhibition inputs (4.11%).

The counts sum exactly to 4,662. These cohorts are not all current capture failures: the 2,773 ranking failures and 1,686 missing shadows largely reflect legacy historical rows that were never instrumented with the new full candidate/probability payloads. They should not be used as evidence that the live capture pipeline is currently failing.

The 192 recent instrumented prediction rows pass the new pipeline's 24-candidate and 120-probability serialization checks, but all are rejected at the input-readiness stage because course/exhibition features are incomplete. The same-day official snapshot import audit reports 0 rows and 0 races, status `no_same_day_official_snapshots_yet`.

The main-branch official diagnostic captured at 2026-12-27 08:05:07 JST attempted 8 races, all 29.87–119.87 minutes before deadline. It found 0 complete preview records and deferred all 8 because preview values were blank/unavailable. This observation does not test the fixed 12–20 minute window: none of the eight races was inside it. A historical probe for 2026-12-03 did parse six boats' exhibition time, course, and start timing, supporting the view that the parser can work when values are published.

The bridge workflow run `52021031697` completed successfully. The research pipeline's compile, snapshot import, and prediction exit codes were all 0; `capture_pipeline_success=true`. This confirms pipeline execution and serialization, not the availability of near-deadline official data or prediction performance.

## Interpretation / decision
1. Separate legacy-history coverage gaps from current forward-capture readiness. Do not treat the 4,470 historical/schema-related rejections as live scraper failure.
2. The only current-day cohort of 192 is blocked by missing course/exhibition data; current same-day official snapshot count is zero.
3. No valid settled forward rows exist (`eligible_settled_count=0`), so no hit-rate, ROI, or probability-calibration comparison can yet be claimed.
4. Keep production model and tickets unchanged. Adoption remains HOLD.

## Next validation
Wait for a scheduled run that actually observes one or more races strictly 12–20 minutes before deadline. For those races, verify that official snapshot rows are imported, all six course/exhibition feature vectors are populated, prediction and probability-shadow timestamps match, and results later settle. Only then run the locked chronological replay; do not tune thresholds against payouts.
