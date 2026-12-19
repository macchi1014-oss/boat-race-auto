# Course-ST forward shadow: winning-first-lane and data-freshness audit (2026-12-20)

## Paired prediction cohort
- Source: `data/course_st_trend_combo_forward_v2_scored.csv`
- 391 settled races from 2026-12-17 to 2026-12-19.
- Six-ticket baseline vs six-ticket shrunk course-ST policy.
- Research only; no live logic or frozen parameters changed.

## Exact-hit breakdown by actual winning first lane

| Actual first lane | Races | Baseline hits | Course-ST hits | Added by ST | Lost by ST |
|---|---:|---:|---:|---:|---:|
| 1 | 223 | 30 | 35 | 11 | 6 |
| 2 | 55 | 1 | 5 | 4 | 0 |
| 3 | 50 | 6 | 6 | 1 | 1 |
| 4 | 40 | 5 | 4 | 2 | 3 |
| 5 | 16 | 6 | 5 | 0 | 1 |
| 6 | 7 | 2 | 2 | 0 | 0 |
| Total | 391 | 50 | 57 | 18 | 11 |

## Interpretation
- The largest absolute gain is lane 1: 35 vs 30 exact hits, net +5.
- Lane 2 is the strongest relative improvement: 5 vs 1 exact hits, net +4, though only 55 races and only one baseline hit.
- Lane 4 and lane 5 each lose one net hit. Lanes 5-6 show no new exact-hit capture; this cohort does not demonstrate a stronger outer-lane longshot mechanism.
- These are descriptive subgroup counts, not proof of a causal feature effect. The three-date sample is small and the payout advantage remains concentrated in one ¥52,050 return.

## Forward-lock freshness audit
- `data/fixed_axis_pair_forward_lock.csv` currently contains only its header (0 candidate events).
- `data/fixed_axis_pair_forward_evaluation.json` reports 0 settled paired races, 0 dates, and lock incomplete (target 300 races / 15 dates).
- The latest committed official beforeinfo snapshots are dated 2026-12-19; no 2026-12-20 official snapshot appears in the committed snapshot log.
- The committed capture diagnostic at 2026-12-20 04:34:48 JST shows 168 scheduled races but 0 races within the 120-minute capture window, so that particular run had no eligible races to sample. Its historical parser probe succeeded, so this does not indicate a parser failure.
- The near-deadline capture workflow is configured on a five-minute schedule, but the repository data inspected here has not yet advanced beyond the Dec 19 official-beforeinfo snapshot set. This is a data-availability/refresh gap, not a model result. Do not infer that the fixed-axis candidate algorithm has failed.
- Next operational check: confirm a later scheduled capture run executes during the active race window and commits Dec 20 official snapshots. Only then can the fixed-axis prospective lock generate eligible candidate events.

## Decision
- Keep course-ST shadow-only.
- Do not tune based on this subgroup table.
- Keep the fixed-axis lock policy frozen; do not count retrospective candidates toward the forward target.
- No production changes.
