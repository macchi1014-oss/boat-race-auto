# Afternoon independent opposition audit — 2026-12-27

## Scope and safety
- Repository: `macchi1014-oss/boat-race-auto`
- Research ref: `research/multi-team-pilot`
- No files were changed in `main`; no production prediction code was edited by this audit.
- PR #44 was re-fetched: open, draft, unmerged, and GitHub reports `mergeable=false`.
- Official BOAT RACE pages checked on 2026-12-27:
  - https://www.boatrace.jp/owpc/pc/race/index?hd=20261227
  - https://www.boatrace.jp/owpc/pc/race/pay?hd=20261227
- The official page showed 16 venues scheduled/listed for the day, with a mixture of in-progress and not-yet-settled races at lookup time. Today's unsettled results were not mixed into historical model evaluation.

## Independent recomputation A — frozen non-lane-1 axis switch
Source: `data/first_axis_switch_forward_audit.csv`; 1,684 total rows. The complete cohort remains 2026-12-08 through 2026-12-17 (1,572 paired races); later rows are incomplete-date captures and excluded.

Method: independently parsed the row-level paired CSV, restricted to the ten complete dates, sorted by date/stadium/race, and recomputed six-ticket gross return, ¥600 stake per race, cumulative net drawdown, date profitability, and venue profitability.

| Metric | Current | Frozen runner-up switch |
|---|---:|---:|
| Paired races | 1,572 | 1,572 |
| Hits | 262 | 259 |
| Hit rate | 16.67% | 16.48% |
| Gross return | ¥596,770 | ¥593,050 |
| Gross ROI | 63.27% | 62.88% |
| Net | -¥346,430 | -¥350,150 |
| Max peak-to-trough drawdown | ¥351,160 | ¥354,880 |
| Positive days | 1/10 | 1/10 |
| Positive venues | 0/22 | 0/22 |

The frozen switch loses 3 hits and ¥3,720 return; its maximum drawdown is ¥3,720 worse. Both policies are materially loss-making in this cohort, and neither venue-level set contains a profitable venue. This confirms rejection of this particular fixed runner-up switch. It does not establish that every non-lane-1 alternative is inferior.

## Independent recomputation B — backup selection shadow
Sources:
- `data/backup_blend_live_shadow_evaluation.json`
- `data/backup_blend_live_shadow_evaluation.csv`

Latest summary now covers 334 settled paired races across 2026-12-24, 25, and 26 (479 captured rows total). Independently recomputed the row-level returns, ¥600/race cumulative net, max drawdown, daily net, and venue net from the CSV.

| Backup policy | Hits | Hit rate | Gross return | Gross ROI | Net | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| Current selected | 110 | 32.93% | ¥152,590 | 76.14% | -¥47,810 | ¥48,960 |
| Baseline slot 1 | 105 | 31.44% | ¥168,130 | 83.90% | -¥32,270 | ¥44,240 |
| Baseline slot 2 | 99 | 29.64% | ¥165,900 | 82.78% | -¥34,500 | ¥48,640 |
| Baseline slot 3 | 83 | 24.85% | ¥140,340 | 70.03% | -¥60,060 | ¥60,060 |

Daily direction is not stable: current-selected out-returned slot 1 on Dec 24 and Dec 26, but slot 1 out-returned current-selected on Dec 25. Current-selected had more hits overall (+5), but returned ¥15,540 less than slot 1 and had ¥4,720 greater max drawdown. Neither policy was profitable on the 334-race cohort. Current-selected was positive at 3/21 venues; slot 1 at 4/21 venues. The JSON explicitly states refunds are not accounted for, so these are gross shadow returns, not final net settlement returns. No adoption.

## Term-ability time-aware evaluation
Reviewed `racer_term_multivariate_shadow.py` and confirmed its intended protocol: date-effective term records; strictly chronological 70% train / 15% validation / 15% holdout date split; medians, means, standard deviations and model weights fitted on training dates; regularization selected on validation dates; pairwise winner-vs-five training. Its target is first-place pairwise ranking, not exact trifecta hit rate or ROI.

However, the generated holdout output `data/racer_term_multivariate_shadow.json` was not present at the current research ref (404 on fetch), so this run did not independently recompute term-model performance. The raw term file and prior-racer feature file exist, but no new performance claim is made without executing the full frozen script and retaining its outputs. Treat prior term-model conclusions as methodology review only, not a newly replicated result.

## Provenance / leakage and selection-bias controls
- The non-lane-1 challenger script reconstructs baseline ticket generation from stored evaluation details and retains only exact baseline-ticket matches. This avoids comparing mismatched ticket construction but creates an explicit representativeness filter; report the eligible and excluded counts whenever using this experiment.
- The backup summary covers only settled rows with captured shadow predictions; do not generalize to all live races. Its JSON explicitly says refunds are omitted.
- The latest backup summary's daily sample counts are 113, 118, and 103, summing to 334; this is a short three-date window, not a long-horizon stability result.
- Today's official race/payout pages were consulted for current public context only; in-progress races were not treated as settled labels.

## PR #44 safety review
PR metadata currently says: open, draft, unmerged, `mergeable=false`; head SHA `e6b1afac67013ab633f61c01de6f978b471da828`.
PR body says the pilot adds four deterministic specialist analysis jobs and is research-only. The actual PR diff includes a modification to `main.py` (+80/-28) and `trifecta_live_model.py` (listed as modified), so the statement that production prediction code is unchanged is not substantiated by the diff. The compare endpoint currently reports research branch diverged from main: 594 commits ahead, 2,522 behind, 212 changed files. This is an even larger divergence than the previous audit snapshot and makes a whole-branch merge unsafe. Do not merge PR #44 as-is. Isolate intended research-only commits onto a clean branch based on current main and demonstrate no production-code changes before any review.

## Decisions
- Non-lane-1 fixed runner-up switch: reject for production; paired forward comparison remains negative.
- Backup blend: shadow-only; +5 hits but lower gross return, higher max drawdown, unstable daily direction, refunds omitted, and only three dates.
- Term ability: no fresh holdout performance claim; rerun missing generated output before drawing conclusions.
- PR #44: keep draft/unmerged; do not merge the divergent branch.
- Production/main: unchanged by this audit.
