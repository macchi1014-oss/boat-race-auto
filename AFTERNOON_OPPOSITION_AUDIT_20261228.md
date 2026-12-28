# Afternoon independent opposition audit — 2026-12-28

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref: `research/multi-team-pilot`
- PR #44 re-fetched: open, Draft, unmerged, GitHub reports `mergeable=false`.
- No files were changed in `main`; no production branch or prediction selection policy was modified in this audit.
- Official BOAT RACE public pages checked on 2026-12-28:
  - https://www.boatrace.jp/owpc/pc/race/pay?hd=20261228
  - https://www.boatrace.jp/
- Official pages listed 15 venues for 2026-12-28; the payout page showed some early race settlements while later races remained unsettled at lookup time. No unsettled result was added to model evaluation.

## Independent recomputation A — frozen non-lane-1 runner-up switch
Source: `data/first_axis_switch_forward_audit.csv`.
- Total rows: 1,684.
- Complete dates used: 2026-12-08 through 2026-12-17, 1,572 paired races.
- Incomplete later-date rows excluded.
- Triggered subset: 159 races (non-lane-1, frozen trigger).

Triggered-subset metrics independently recomputed from row-level current/policy hit and return fields, with ¥600 stake per race:

| Metric | Current | Runner-up switch |
|---|---:|---:|
| Races | 159 | 159 |
| Hits | 32 | 29 |
| Hit rate | 20.13% | 18.24% |
| Gross return | ¥93,100 | ¥89,380 |
| Gross ROI | 97.59% | 93.69% |
| Net | -¥2,300 | -¥6,020 |
| Max drawdown | ¥22,740 | ¥28,970 |
| Positive days | 2/10 | 2/10 |
| Positive venues | 6/21 | 5/21 |

The trigger-only cohort also rejects the frozen runner-up switch: three fewer hits, ¥3,720 less return, and ¥6,230 worse maximum drawdown. This is a narrow triggered subset, distinct from the all-1,572-race cohort reported in earlier audits. Do not conflate the two denominators. No new axis-challenger artifact was found at the branch path; this calculation is from the existing frozen audit CSV, not a fresh challenger-script run.

## Independent recomputation B — backup blend shadow
Sources:
- `data/backup_blend_live_shadow_evaluation.csv` (462 settled rows)
- `data/backup_blend_live_shadow_evaluation.json`

I independently recomputed six-ticket hit rate, gross return, ROI, net, cumulative drawdown, and date/venue profitability from the CSV. The current JSON now covers 462 races across 2026-12-24 to 2026-12-27; this supersedes the 334-race / three-date snapshot in the 2026-12-27 report.

| Policy | Hits | Hit rate | Gross return | Gross ROI | Net | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| Current selected | 150 | 32.47% | ¥209,370 | 75.53% | -¥67,830 | ¥69,250 |
| Baseline slot 1 | 145 | 31.39% | ¥234,310 | 84.53% | -¥42,890 | ¥44,310 |
| Baseline slot 2 | 135 | 29.22% | ¥220,250 | 79.46% | -¥56,950 | ¥56,950 |
| Baseline slot 3 | 119 | 25.76% | ¥194,990 | 70.34% | -¥82,210 | ¥82,210 |

Current selection gains five hits over slot 1, but gives up ¥24,940 in gross return and has ¥24,940 worse maximum drawdown. Current selection was profitable on 0/4 dates and 4/21 venues; slot 1 on 1/4 dates and 6/21 venues. All policies remain below 100% gross ROI.

Important: the JSON explicitly says refunds are not accounted for. These are gross shadow returns, not final net settlement outcomes. The sample is only four dates and consists of captured shadow rows, so representativeness is limited. Current selection is not adopted.

## Fixed-axis conditional-pair lock
The stored evaluation remains 62 settled paired races across two dates (2026-12-20 and 21), target 300 races / 15 dates, `lock_complete=false`. Candidate: 11/62 hits, 17.74%, gross ROI 134.38%; baseline: 13/62, 20.97%, gross ROI 67.96%. Candidate advantage is payout-concentrated: largest candidate-only payout ¥38,700; capping per-race return at ¥10,000 leaves candidate ¥21,290 versus baseline ¥25,280. No tuning during lock and no deployment before completion.

## Term ability
The expected generated output `data/term_ability_change_forward_validation.json` was not present at this branch ref (404). No fresh performance result was computed. This run therefore makes no new term-ability accuracy or ROI claim. A time-aware script review alone is not a holdout replication.

## PR #44 and branch safety
Current PR metadata:
- Open, Draft, unmerged, `mergeable=false`.
- Head SHA: `246bf0cf3ef262e8d01a169235753525ac5102b3`.
- Compare `main...research/multi-team-pilot`: diverged, 804 commits ahead, 3,029 behind, 295 changed files.

The PR diff does modify `main.py` (+80/-28 in the inspected patch). The shown changes add research audit fields, complete candidate-ranking capture, and snapshot payload fields; the patch comments say the established ticket selection logic is unchanged. Therefore the accurate finding is not that the core selection policy was necessarily changed, but that the PR does touch a production entry-point file and its claim that production prediction code is unchanged is too broad. `trifecta_live_model.py` is also listed as modified in the PR diff. A whole-branch merge remains unsafe because of the very large divergence and broad file set. Do not merge PR #44 as-is; isolate research-only commits onto a clean branch based on current main and separately review any instrumentation changes to production entry points.

No scheduled or push workflow run was returned for the fetched PR head SHA in this lookup. This is not evidence that all workflows are disabled; it only means no matching run was returned for that exact commit/event query.

## Decisions
- Frozen non-lane-1 runner-up switch: reject; triggered cohort independently confirms lower hits, return and drawdown.
- Backup blend: shadow-only; five extra hits do not offset lower gross return and higher drawdown; refunds absent and only four dates.
- Fixed-axis conditional pairs: keep frozen; sample incomplete and payout concentration remains material.
- Term ability: no new performance conclusion; required output missing.
- PR #44: keep Draft/unmerged; do not merge divergent branch as-is.
- Main/production: unchanged by this audit.
