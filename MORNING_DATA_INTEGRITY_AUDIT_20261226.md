# Morning Data Integrity Audit — 2026-12-26

Research-only. Target branch: `research/multi-team-pilot`. No main/prod changes and no PR merge.

## Work performed

Re-read the latest committed term-growth holdout CSV, non-lane-1 axis forward audit CSV, fixed-axis pair-lock CSV, term feature lookup helper, current PR #44 metadata, and current branch comparison. Re-ran deterministic structural checks over the retrieved CSV contents.

## 1) Term-ability holdout dataset

Source: `data/racer_term_growth_forward_validation.csv`

- 1,714 race rows across 20 calendar dates, 2026-11-25 through 2026-12-14.
- Duplicate (date, stadium_number, race_number) keys: 0.
- Core ability/composite top-1, top-2, top-3 and finish-rank fields: 0 missing values in all eight columns.
- Eligible boat count outside 4–6: 0 rows.
- Existing six-date later holdout remains 842 races (2026-12-09 through 2026-12-14); this file does not yet extend the holdout beyond Dec 14.
- Rechecked `racer_term_features.py`: term lookup filters `enough_samples`, maps 前期 to Jan 1 and 後期 to Jul 1, and only accepts terms effective on or before the target date. The development feature shrinkage uses min(from_starts,to_starts)/40 capped at 1.

Decision: structural integrity passes for the stored race-level validation file, but this is not proof of incremental predictive value. The current term-growth composite remains research-only; the existing six-date holdout is short and must not be tuned against.

## 2) Non-lane-1 axis forward audit

Source: `data/first_axis_switch_forward_audit.csv`

- 1,684 rows across Dec 8–21.
- Duplicate race keys: 0.
- generated_at precedes closed_at in every row.
- Recomputed frozen trigger condition (axis_lane != 1 and 1 <= score_gap < 2): 0 mismatches.
- Dec 8–17 complete-day cohort: 1,572 rows.
- Dec 18–21 partial tail: 112 rows (66, 18, 10, 18); excluded from the complete-day cohort.

Decision: the frozen switch-rule audit data passes these structural checks. Keep the prior negative forward result; do not re-open or tune the rejected rule using the partial tail.

## 3) Fixed-axis pair forward lock

Source: `data/fixed_axis_pair_forward_lock.csv`

- 1,240 candidate-pair rows represent 62 distinct race events over Dec 20–21.
- Exactly 20 ranked pairs per race; ranks 1–20 contiguous in all 62 races.
- Duplicate conditional tickets within a race: 0.
- snapshot_at is later than baseline_generated_at in all 62 races.
- The 1,240 rows are intentionally repeated candidate-pair records, not 1,240 separate races. Race-level denominator remains 62.

Decision: lock structure passes. Existing evaluation is still only 62/300 races and 2/15 dates; no policy tuning or adoption.

## Public-source check (2026-12-26)

- Official BOAT RACE download page currently lists racer half-year term files, race-result downloads and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official site describes race information (entry list, before-race information, odds and results) and publishes its site service window: https://www.boatrace.jp/owpc/pc/extra/about.html
- The community Results API repository is explicitly deprecated and warns that its data may be delayed, incomplete or inaccurate; it is not treated as an official source: https://github.com/BoatraceOpenAPI/results/blob/gh-pages/README.md

No official raw archive was downloaded in this run. Public availability was verified from the current official download page and the existing API warning.

## Not performed

- No new GitHub Actions workflow was launched; latest workflow-run state was not independently queried in this run.
- No raw official LZH or PDF archive was downloaded and parsed.
- No video replay was opened or analyzed.
- No production predictions, main branch files, or PR merge were changed.

## Next

1. Extend the term-ability chronological holdout beyond Dec 14 using only source rows whose effective dates precede each target race date; report date-clustered uncertainty.
2. Keep the non-lane-1 switch policy frozen and exclude incomplete dates from the primary paired comparison.
3. Continue the fixed-axis prospective lock unchanged until 300 settled races across 15 dates; retain hit rate, ROI, drawdown and payout-concentration checks together.
