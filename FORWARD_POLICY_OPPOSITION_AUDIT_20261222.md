# Forward Policy Opposition Audit — 2026-12-22

Scope: research branch only. No production logic changed. This note records an independent opposition pass over two already-available forward/shadow datasets.

## 1. Frozen non-lane-1 axis-switch policy

Source:
- `data/first_axis_switch_forward_audit.csv`
- `first_axis_switch_forward_test.py`
- Frozen policy: `non_lane1_gap_1_exact_runner_up_v2_frozen_20261208`
- Policy trigger in code: current first axis is not lane 1 and score gap is at least 1.0 but below 2.0; when triggered, force the score-ranked runner-up as the main axis. Six tickets remain at ¥100 each.

To avoid treating partial recent dates as full-day samples, the primary comparison below uses 2026-12-08 through 2026-12-17 inclusive (10 dates; 1,572 settled paired races). The CSV has 1,684 rows through 2026-12-21, but the final four dates are visibly partial (66, 18, 10, and 18 rows respectively).

| Cohort | Races | Current hits | Policy hits | Current return | Policy return | Current ROI | Policy ROI |
|---|---:|---:|---:|---:|---:|---:|---:|
| All paired races, Dec 8–17 | 1,572 | 262 | 259 | ¥596,770 | ¥593,050 | 63.27% | 62.88% |
| Triggered only, Dec 8–17 | 159 | 32 | 29 | ¥93,100 | ¥89,380 | 97.59% | 93.69% |
| Not triggered, Dec 8–17 | 1,413 | 230 | 230 | ¥503,670 | ¥503,670 | 59.41% | 59.41% |

All comparisons use the same races and ¥600 per race. Across the 159 triggered races, paired outcomes were: current-only hits 6, policy-only hits 3, both 27, neither 133. The policy therefore lost 3 hits and ¥3,720 of return in the triggered cohort. On all 1,572 paired races it also lost 3 hits and ¥3,720 of return.

**Decision: reject this frozen axis-switch policy for adoption.** It does not improve either hit rate or ROI on the full-date cohort; the small triggered subset also moves in the wrong direction. Keep it as a completed negative control, not as a production rule.

## 2. Fixed-axis conditional second/third-pair shadow

Source:
- `data/fixed_axis_pair_forward_evaluation.json`
- `data/fixed_axis_pair_forward_lock.csv`
- `fixed_axis_pair_forward_lock.py`
- `fixed_axis_pair_forward_evaluation.py`
- GitHub Actions run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/50916178433

The forward lock began 2026-12-20. At the time of this audit it contained only 62 paired settled races over two dates, against a 300-race / 15-date target; lock_complete is false.

| Metric | Candidate | Contemporaneous baseline |
|---|---:|---:|
| Races | 62 | 62 |
| Hits | 11 (17.74%) | 13 (20.97%) |
| Stake | ¥37,200 | ¥37,200 |
| Return | ¥49,990 | ¥25,280 |
| ROI | 134.38% | 67.96% |
| Net | +¥12,790 | -¥11,920 |

The apparent ROI advantage is concentrated in one ¥38,700 candidate-only payout. After capping each race's return at ¥10,000 for a concentration sensitivity check, candidate return is ¥21,290 versus baseline ¥25,280; the candidate no longer leads. The candidate also has two fewer hits. This is a two-date, small-sample result and cannot establish a durable edge.

**Decision: keep collecting the frozen prospective sample; do not adopt.** Do not tune pair count or policy during the lock. Reassess only after the predefined 300-race / 15-date lock is complete, with hit rate, ROI, drawdown, and payout-concentration sensitivity together.

## 3. Combined conclusion

- The frozen non-lane-1 axis switch currently fails its paired forward comparison.
- The fixed-axis pair candidate has an encouraging raw ROI snapshot but fails the payout-concentration sensitivity and has only two dates.
- Neither result justifies a production change.
- Next work: continue the fixed-axis prospective lock unchanged; audit date/venue stability and max drawdown once enough observations accrue; separately run a paired date-cluster bootstrap for the frozen axis policy if its source script output is available. Keep all work on `research/multi-team-pilot`; do not merge PR #44 or alter `main`.
