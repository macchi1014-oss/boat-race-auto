# Batch368: Updated paired partial-course PL challenger audit

## Source refresh
- `data/predictions.csv` main SHA `7616771c31739f9c1a336419d00903660246704c`
- `data/predictions_probability_shadow.csv` research branch SHA `74a5efb99740f7b2880b1aaa37bf00c9da582de0`
- `data/race_results.csv` main SHA `66fa69091d3ecce531cd4d2bda62a01b0cea2865`
- Results now extend through 2026-12-29. However, the latest partial-course selected predictions are still dated 2026-12-28; no partial-course prediction rows are present for Dec29.
- Exact join key: date + venue + race. Only races with selected prediction, shadow prediction and settled result were included.

## Paired cohort
131 same-race comparisons across Dec18–22 and Dec27–28. Fixed stake ¥600 per race (six tickets × ¥100).

| Tickets | Hits | Return | Stake | ROI | Net |
|---|---:|---:|---:|---:|---:|
| Selected rank baseline | 23 | ¥22,960 | ¥78,600 | 29.21% | −¥55,640 |
| Shadow candidate set | 39 | ¥54,560 | ¥78,600 | 69.41% | −¥24,040 |

- Shadow candidate set hit 18 races missed by baseline.
- Baseline hit 2 races missed by shadow.
- Both hit 21; both missed 90.
- 56 of the 131 rows were marked partial-course fallback and the shadow top-level tickets equal the rank baseline on those rows. Thus the challenger difference is concentrated in the 75 rows where the shadow top-level model version remained standard PL.

## Course-known-count strata (all 131 paired rows)
| Known course count | Races | Baseline hits | PL-shadow hits | Baseline ROI | PL-shadow ROI |
|---:|---:|---:|---:|---:|---:|
| 1 | 31 | 4 | 6 | 17.58% | 49.09% |
| 2 | 23 | 6 | 9 | 54.28% | 116.59% |
| 3 | 22 | 5 | 8 | 20.83% | 32.42% |
| 4 | 31 | 3 | 8 | 13.01% | 75.27% |
| 5 | 24 | 5 | 8 | 48.82% | 76.81% |

PL-shadow hits are higher in every known-count stratum, but sample sizes are small and the rows are not independent randomized assignments. Only count=2 is above break-even; do not infer a stable count-specific policy from these samples.

## Chronological slice check
- Dec22: n=13; baseline 5 hits / ¥3,290 return / 42.18% ROI; PL shadow 4 hits / ¥5,150 / 66.03% ROI.
- Dec27–28: n=65; baseline 15 hits / ¥15,840 / 40.62% ROI; PL shadow 32 hits / ¥45,580 / 116.87% ROI.
- The Dec27–28 slice is encouraging but time-clustered and short. It does not remove the need for a prospective frozen test.
- Earlier Dec18–21 rows (n=53) are identical baseline/PL shadow tickets because the fallback path was selected.

## Interpretation
- The paired PL-shadow challenger remains materially better than the rank baseline on this refreshed 131-race same-race sample.
- Nevertheless, the full paired PL-shadow set returns only 69.41%, below break-even. The apparent positive result is concentrated in Dec27–28.
- The earlier 75-race PL-only slice had 109.69% ROI; adding the 56 identical fallback rows reduces pooled ROI to 69.41%. Both are true calculations on different cohorts; the larger cohort is the more conservative summary.
- No Dec29 partial-course predictions are available yet, so this is not a fresh prospective confirmation.

## Decision
**HOLD production change; keep PL shadow as the challenger to beat.** Continue frozen same-race comparisons on newly generated partial-course predictions, record both ticket sets before results, and require performance to persist across additional dates and known-course-count strata. No production changes.
