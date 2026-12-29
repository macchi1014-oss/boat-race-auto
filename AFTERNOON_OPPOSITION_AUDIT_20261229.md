# Afternoon independent opposition audit — 2026-12-29

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref: `research/multi-team-pilot`
- PR #44 re-fetched: open, Draft, unmerged; GitHub reports `mergeable=false`.
- PR head SHA: `f3fd8d8102a08d37b131419f413e89ef9f540ebd`.
- Branch comparison against `main`: diverged, 991 commits ahead and 3,534 behind. The compare response exposes 300 file entries; the paginated PR changed-file listing returns 345 paths, including 14 workflow files.
- No main ref, production branch, live prediction policy, stakes, or deployed code was changed in this audit.

## Independent recomputation A — backup blend live shadow
Source: `data/backup_blend_live_shadow_evaluation.csv` (blob `ecd9075f2323954aa460829ed2c092e9e470104e`) and matching JSON (blob `ca0f1347b71edd2cac315e5c61b53297438d806b`).

The latest saved cohort has grown from 462 to 574 settled rows, adding 112 evaluated races since the 2026-12-28 snapshot. Coverage is 2026-12-24 through 2026-12-28 (five dates). I independently parsed the row-level CSV, formed each six-ticket portfolio from `main_fixed` plus the selected backup set, matched the official winning combination, and recomputed hit count, gross return, ROI, cumulative net drawdown, date and venue summaries. Stakes are fixed at ¥600 per race.

| Policy | Hits | Hit rate | Gross return | Gross ROI | Net | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| Current selected | 177/574 | 30.84% | ¥240,470 | 69.82% | -¥103,930 | ¥104,020 |
| Baseline slot 1 | 172/574 | 29.97% | ¥270,340 | 78.50% | -¥74,060 | ¥74,150 |
| Baseline slot 2 | 159/574 | 27.70% | ¥251,270 | 72.96% | -¥93,130 | ¥94,570 |
| Baseline slot 3 | 142/574 | 24.74% | ¥229,550 | 66.65% | -¥114,850 | ¥116,290 |

Current selection gains five hits over baseline slot 1, but returns ¥29,870 less and has ¥29,870 worse maximum drawdown. Current selection was profitable on 0/5 dates and 4/23 represented venues; baseline slot 1 was profitable on 1/5 dates and 5/23 represented venues. Neither is profitable overall. The latest JSON explicitly says refunds are not accounted for, so these are gross shadow results, not final refund-adjusted net settlements.

### High-payout dependence
- Current-selected largest winning payout: ¥8,050.
- Baseline slot 1 largest winning payout: ¥30,870; second-largest: ¥10,420.
- Capping each race's return at ¥10,000 leaves current ROI at 69.82% and baseline slot 1 at 72.31%.
- Removing only the single ¥30,870 baseline payout reduces its return to ¥239,470 and ROI to 69.52%, just below current-selected ¥240,470 / 69.82%.

Interpretation: baseline slot 1's pooled return advantage is materially concentrated in its single largest payout; the cap test still leaves a smaller advantage because other payouts also contribute. Current-selected's extra five hits do not compensate for the lower total return and larger drawdown. Keep both as shadow comparisons; do not adopt current-selected on hit rate alone. The five-date sample is not a long-horizon stability claim.

## Independent recomputation B — exact-input PL and k=2 blend
Latest research notes inspected:
- `research/batch_345_exact_input_capture_and_inference_parity.md`
- `research/batch_349_exact_input_forward_cohort_hit_roi_tradeoff.md`
- `research/batch_350_backup_blend_k1_k2_k3_exact_input_replay.md`
- `research/batch_358_dec29_k2_backup_per_race_delta.md)

The exact-input shadow has 3,372 total rows, but only 588 contain exact feature vectors and fingerprints (17.44% of rows). Among those, 372 had settled outcomes through Dec 28. The frozen inference replay matched the stored six-ticket order on 372/372 joined rows, and the wider instrumentation parity note reports 588/588 exact inference matches. This establishes replay parity on captured rows, not representative coverage of the entire historical stream.

On the 372-race retrospective exact-input cohort, the batch-350 report records:
- PL 3+3: 113 hits (30.38%), ¥152,010 return, 68.10% ROI.
- Blend k=2: 115 hits (30.91%), ¥171,170 return, 76.69% ROI.
- Stored baseline 3+3: 68 hits (18.28%), ¥153,960 return, 68.98% ROI.

The k=2 blend is a promising retrospective candidate relative to PL and stored baseline on this selected cohort, but remains below break-even and is not a prospective proof. The 17.44% exact-input capture rate creates a substantial cohort-selection concern. Do not merge this result with the separate 574-row backup live-shadow cohort; the cohorts and construction methods differ. The Dec 29 frozen k=2 note reports no settled Dec 29 results at its snapshot, so no Dec 29 performance claim is made.

## Non-lane-1 runner-up switch
The latest available row-level axis-switch audit remains the frozen data used in prior reports: 1,572 complete paired races (Dec 8–17), with a 159-race triggered subset. No new challenger summary artifact was found at `data/non_lane1_axis_challenger_summary.json`; this run did not rerun the challenger script. Prior rejection remains unchanged; do not describe this as a new 2026-12-29 test.

## Term ability
Neither `data/term_ability_change_forward_validation.json` nor `data/racer_term_multivariate_shadow.json` exists at the current research ref (404). No fresh chronological holdout metric was computed. Term-ability performance remains unverified in this run; do not claim a new result from a code-only review.

## PR #44 safety audit
The current PR body describes a deterministic four-team research pilot and says production prediction code is unchanged. The current PR diff includes 345 changed paths, including `main.py`, `trifecta_live_model.py`, and `backup_blend_live_shadow.py`, plus 14 workflow files. The inspected `main.py` patch adds candidate-ranking audit payloads and snapshot fields; the inspected `trifecta_live_model.py` patch adds exact feature-vector fingerprints, probability payload persistence, and a replayable inference function. The inspected hunks do not show a change to the existing ticket-selection policy, but these are still changes to production entry-point/model files. Therefore the blanket claim that production prediction code is unchanged is too broad; the accurate statement is that the inspected changes are instrumentation/replay changes and no selection-policy change was demonstrated in those hunks.

The branch is heavily diverged (991 ahead / 3,534 behind) and the PR is non-mergeable. Do not merge PR #44 as-is. If these research artifacts are to be retained, isolate the intended research-only files onto a clean branch based on current main and review any production-entry instrumentation separately. A push-event workflow lookup for the current PR head SHA returned no runs; that is not evidence that all workflows are disabled.

## Official public context
The official BOAT RACE payout page for 2026-12-29 was checked during this run. The current research settlement CSV ends on 2026-12-28; no unfinished Dec 29 races were added to evaluation.

## Decisions
- Backup live shadow: current-selected gains five hits but loses ¥29,870 in gross return and has ¥29,870 worse maximum drawdown than baseline slot 1; retain shadow-only.
- High-payout sensitivity: baseline slot 1's return edge is materially dependent on its ¥30,870 top payout; report both uncapped and capped/leave-one-out views.
- Exact-input k=2 blend: keep as a retrospective candidate only; 372 settled rows are selected exact-input coverage, all below 100% ROI, and not prospective validation.
- Non-lane-1 fixed runner-up switch: prior rejection unchanged; no fresh run this audit.
- Term ability: no fresh result; required holdout output missing.
- PR #44: keep Draft/unmerged; no merge of the highly diverged branch.
- Main/production: unchanged by this audit.
