# Night Shift Integration — 2027-01-01

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research branch: `research/multi-team-pilot`; Draft PR #44.
- This run updated only `data/statistics.csv` and this report on the research branch.
- No main-branch write, production-logic change, workflow dispatch, PR mutation, merge, rebase, or video viewing.
- All portfolio figures are hypothetical shadow accounting, not actual wagers.

## 1. Fresh public-source check (2027-01-01)
- Official BOAT RACE payout page for 2027-01-01 is populated and reports a 15-venue schedule: https://www.boatrace.jp/owpc/pc/race/pay
- Official race index shows venue status and the day's event list: https://www.boatrace.jp/owpc/pc/race/index?hd=20270101
- The repository contains 144 result rows dated 2027-01-01. The 144 rows were not individually re-matched against the official page in this run; page availability is not proof of row-level verification.
- No replay video was opened.

## 2. Results / statistics synchronization — concrete repair
Fetched `data/race_results.csv` on both main and research:
- Both refs return blob SHA `79cf43a76a86986d0b71d58d398db7c98742f6b8`.
- 6,185 rows; 6,185 unique race keys; coverage 2026-11-24 through 2027-01-01; 39 dates; 24 venues.
- Latest day adds 144 rows dated 2027-01-01.
- The research statistics file was stale at 6,041 races (blob SHA `d1f19c3a56523df7dd6a48ccabb156efcb90907d`) while main statistics already covered 6,185 races (blob SHA `90d30e54019644274c9641871f09d7ec83ce278c`).
- Updated ONLY research `data/statistics.csv` from the fetched main statistics content. Update commit: `766a9745ba96880d13108f33fda51685db69b129`.
- Re-fetched research statistics; new blob SHA `90d30e54019644274c9641871f09d7ec83ce278c`, identical to main. The content now matches the 6,185-row results file.

### Current common aggregate (same result rows on main and research)
| Metric | Main | Backup | Total |
|---|---:|---:|---:|
| Races | 6,185 | 6,185 | 6,185 |
| Hits | 917 | 470 | 1,387 OR-hit |
| Hit rate | 14.83% | 7.60% | 22.43% |
| Stake | ¥1,855,500 | ¥1,855,500 | ¥3,711,000 |
| Return | ¥1,329,620 | ¥1,339,240 | ¥2,668,860 |
| Net | -¥525,880 | -¥516,260 | -¥1,042,140 |
| ROI | 71.66% | 72.18% | 71.92% |

Combined chronological risk/stability, independently recomputed from result rows sorted by settled_at with deterministic date/venue/race tie-break:
- Maximum drawdown: ¥1,161,240.
- Longest losing streak: 34 races.
- Largest single-race return: ¥91,110.
- Top three returns: ¥146,020; 5.47% of total returns.
- Positive net dates: 5/39.
- Positive net venues: 2/24.
- 2027-01-01 cohort: 144 races, stake ¥86,400, return ¥42,570, 36 OR-hits, net -¥43,830, ROI 49.27%.
- Refund/void treatment is not represented in the result CSV; figures are gross shadow accounting and must not be described as refund-adjusted.

Interpretation: overall performance remains deeply negative. Low top-three concentration at the whole-system level does not offset the persistent aggregate loss and high drawdown.

## 3. Fixed-axis forward evaluation (main-side latest file; not copied into research)
Source: `data/fixed_axis_pair_forward_evaluation.json` on main; blob SHA `0ca9fd790e5e1d67f3abb424e0fb86192119482d`.
- 355 paired settled races across 13 dates; target is 300 races AND 15 dates; `lock_complete=false`.
- Candidate: 85 hits / 23.944%; stake ¥213,000; return ¥222,490; net +¥9,490; ROI 104.46%.
- Contemporaneous baseline: 87 hits / 24.507%; same stake; return ¥146,430; net -¥66,570; ROI 68.75%.
- Paired delta: hit rate -0.563 percentage points; ROI +35.709 points; net +¥76,060.
- Candidate largest candidate-only payout: ¥38,700.
- Candidate payout capped at ¥10,000/race: return ¥182,770; ROI 85.81%; net -¥30,230.
- Candidate has fewer hits than baseline and loses money under the cap sensitivity. Top-3 payout concentration, max DD, and venue-level metrics are absent from the JSON.
- Research-branch copy remains stale at 62 races / 2 dates. Do not treat main-side 355-race data as research-branch independent evaluation.
- Decision: HOLD; no promotion.

## 4. Course-ST forward evaluation (main-side latest file; not copied into research)
Source: `data/course_st_trend_combo_forward_v2.json` on main; blob SHA `a2197d7bcc8bce11d81c9c294a0f6753eb730912`; last run 2027-01-01 18:44:45.
- 1,462 paired settled races; six tickets x ¥100.
- Baseline: 248 hits / 16.96%; stake ¥877,200; return ¥570,150; net -¥307,050; ROI 65.00%.
- Shrunk course-ST: 261 hits / 17.85%; same stake; return ¥613,340; net -¥263,860; ROI 69.92%.
- Recent form: 247 hits / 16.89%; return ¥539,230; net -¥337,970; ROI 61.47%.
- Combined: 254 hits / 17.37%; return ¥556,240; net -¥320,960; ROI 63.41%.
- Course-ST adds 13 hits and 4.92 ROI points versus baseline but remains ¥263,860 loss-making. Current combined form remains worse than course-ST alone.
- Research copy is stale at 574 races, last run 2026-12-22 07:02:58.
- Date/venue breakdown, max DD, losing streak, and payout concentration are absent from this JSON.
- Decision: HOLD course-ST alone in shadow; reject the current recent-form combination for promotion.

## 5. Morning and afternoon independent audits (2027-01-01)
Morning source: `MORNING_DATA_INTEGRITY_AUDIT_20270101.md`.
- Preserves prior term-ability holdout through 2026-12-14; any post-2026-12-14 cohort must be separately frozen with point-in-time publication provenance.
- Entrant number and actual course number must remain distinct; racer identity is registration number.
- Historical refreshed preview data without original capture time/payload is not valid cutoff evidence.
- Current collector includes explicit stash-before-rebase handling. A successful older collector run proves the sequence can work, but not that the latest PR HEAD was validated.
- No new term-ability holdout score or non-lane-1 paired portfolio result was established.

Afternoon source: `AFTERNOON_OPPOSITION_AUDIT_20270101.md`, superseding the earlier 857-row cohort:
- 1,010 unique races, 8 dates, 24 venues, 2026-12-24 through 2026-12-31.
| Metric | Current selection | Baseline slot 1 |
|---|---:|---:|
| Hits | 312 | 297 |
| Hit rate | 30.89% | 29.41% |
| Stake | ¥606,000 | ¥606,000 |
| Return | ¥434,450 | ¥442,620 |
| Net | -¥171,550 | -¥163,380 |
| Gross ROI | 71.69% | 73.04% |
| Chronological max DD | ¥183,100 | ¥170,200 |
- Current gains 15 hits but returns ¥8,170 less and has ¥12,900 worse max DD.
- Date return wins: current 4, baseline 3, tie 1. Venue wins: current 17, baseline 3, tie 4; venue sample sizes are unequal and subgroup differences are not a weighting basis.
- ¥10,000 cap: current 71.53% ROI, baseline 69.53%; removing each policy's largest payout: current 69.88%, baseline 67.95%. Both remain unprofitable; sensitivity does not justify promotion.
- Expected non-lane-1 paired outputs and term-ability chronological holdout outputs are still absent. No new results should be claimed.

## 6. PR #44 and current Actions evidence
Fresh GitHub fetch after the research-only statistics repair:
- PR #44 remains Open / Draft / unmerged; `mergeable=false`.
- Current PR HEAD: `766a9745ba96880d13108f33fda51685db69b129`; base main SHA `5a4e62641046a0430738b78db16a66baba15a91a`.
- 707 changed files; 1,742 commits; 96,897 additions; 7,376 deletions.
- Fresh compare `main...research/multi-team-pilot`: diverged, research ahead 1,742 / behind 4,480; merge base `5a4e62641046a0430738b78db16a66baba15a91a`.
- Changed-file list includes `main.py`, `trifecta_live_model.py`, `data/race_results.csv`, and `data/statistics.csv`. PR body says four specialist analyses, but workflow matrix defines five team entries with `max-parallel: 4`. This means five queued teams with up to four concurrent, not four total.
- Do not merge PR #44 as-is; no main changes or merge performed.

Actions for current HEAD:
- Push-trigger lookup returned Snapshot Storage Migration Checks run `53152998952`, status in_progress at inspection. Its only job was still at checkout; Python setup, compile, dry-run migration/readers, and helper tests were pending. No artifact yet.
- No schedule-triggered run found for current HEAD.
- No Research Forward Data Capture or Research Team Parallel Pilot run found for current HEAD.
- Earlier successful collector run `52774138988` was on another SHA and must not be used as current-head proof.

## 7. Research-branch write performed
- Updated `data/statistics.csv` only on `research/multi-team-pilot` (commit `766a9745ba96880d13108f33fda51685db69b129`).
- Verified the new blob SHA matches main's statistics blob.
- No prediction/result data, `main.py`, production logic, main branch, PR metadata, or merge state was changed.
- This report is being saved as a separate research-branch record.

## 8. Next tasks
1. Confirm completion of Snapshot Storage Migration Checks run `53152998952`; do not treat in-progress as success.
2. Verify a fresh Research Forward Data Capture run on the then-current research HEAD and confirm result CSV + statistics CSV are committed together.
3. Keep fixed-axis candidate frozen; continue until both 300 races and 15 dates are met, then assess hit rate, ROI, payout concentration, max DD, and venue/date stability together.
4. Extend course-ST single-model shadow and add chronological max DD, losing streak, cap/trim sensitivity, and date/venue breakdown.
5. Keep backup current selection in shadow; require a longer pre-registered cohort and refund-adjusted settlement before any promotion.
6. Generate separately frozen post-2026-12-14 term-ability holdout with original publication-time provenance.
7. Produce the missing non-lane-1 paired six-ticket portfolio outputs.
8. Keep PR #44 Draft; resolve the four-vs-five team description and separate research-only files from production-entry/model files before any merge consideration.

## Final decision
- No production adoption.
- Fixed-axis: HOLD (355 races / 13 dates; capped ROI negative; lock incomplete).
- Course-ST single: HOLD (1,462 races, ROI 69.92%, still loss-making).
- Recent-form combination: REJECT for promotion (63.41% ROI vs 69.92% course-ST alone).
- Backup current selection: SHADOW ONLY (more hits, lower gross ROI and worse max DD than baseline).
- Non-lane-1 axis swap and term-ability holdout: no new score; required artifacts absent.
- PR #44: do not merge.
