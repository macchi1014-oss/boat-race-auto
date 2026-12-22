# Paired Live-vs-Saved-Baseline Audit — 2026-12-22

## Scope

Research-only paired comparison from `data/predictions.csv` and `data/race_results.csv` on branch `research/multi-team-pilot`.

Included only rows with a matched settled result, a prediction timestamp strictly earlier than the scheduled close, and exactly three saved baseline main tickets plus three saved baseline backup tickets. Each strategy is evaluated on the same race set, with six ¥100 tickets (¥600 per race). A race is a hit if any of its six tickets exactly matches the winning trifecta. Returns use the recorded trifecta payout once per winning race.

## Data integrity

- Matched paired races: **554**
- Unique race keys: **554**
- Date coverage: **2026-12-18 to 2026-12-21** (4 dates)
- Current six-ticket sets malformed or duplicated: **0**
- Saved baseline six-ticket sets malformed or duplicated: **0**
- Identical current and baseline ticket sets: **54 races**
- Mean ticket overlap: **2.13 of 6**

## Paired results

| Metric | Current saved prediction | Saved baseline |
|---|---:|---:|
| Races | 554 | 554 |
| Hits | 157 | 86 |
| Hit rate | **28.34%** | 15.52% |
| Stake | ¥332,400 | ¥332,400 |
| Return | ¥204,710 | ¥244,470 |
| ROI | **61.59%** | 73.55% |
| Net | -¥127,690 | -¥87,930 |

The current picks improve hit rate by **12.82 percentage points** but reduce ROI by **11.96 percentage points** on this paired sample. Neither strategy is profitable.

### Main / backup split

| Segment | Current hit rate | Baseline hit rate | Current ROI | Baseline ROI |
|---|---:|---:|---:|---:|
| Main 3 | 21.66% | 8.12% | 35.25% | 22.24% |
| Backup 3 | 6.68% | 7.40% | 26.33% | 51.31% |

The gain in hit rate is concentrated in the current main tickets. The saved baseline backup tickets returned substantially more money in this sample, so replacing the backup allocation wholesale is not supported.

## Date-wise ROI

| Date | Races | Current hit rate | Current ROI | Baseline ROI |
|---|---:|---:|---:|---:|
| 2026-12-18 | 98 | 29.59% | 69.39% | 101.34% |
| 2026-12-19 | 144 | 25.00% | 49.99% | 61.20% |
| 2026-12-20 | 168 | 29.76% | 66.35% | 45.43% |
| 2026-12-21 | 144 | 29.17% | 62.31% | 99.78% |

Current picks had higher ROI on only one of the four dates. Four dates are far too few to establish stability.

## Interpretation and decision

1. The recent prediction variant has a real hit-rate advantage on this paired sample, and the ticket sets are structurally valid.
2. It does **not** have an ROI advantage. Its higher hit count did not compensate for the payout profile of the saved baseline.
3. The strongest actionable next experiment is not a full replacement: preserve the baseline backup portfolio while testing the current main portfolio as a separate shadow hybrid.
4. Do not promote this variant to production. Extend the paired forward sample across more dates and report hit rate, ROI, drawdown, and payout concentration before deciding.

## Limitations

- This is a retrospective comparison of already saved pre-close predictions, not a newly frozen prospective trial.
- The paired baseline fields are present only for 554 races across four dates; the sample is not representative of the full 4,255 settled prediction rows.
- The data includes 501 rows labeled `pairwise_plackett_luce_2025_v1` and 53 labeled `rank_points_v1_partial_course`; results are pooled here and should be stratified in a later audit.
- ROI is hypothetical at fixed ¥100 per ticket. It is not actual betting performance.
- No production prediction logic or stakes were changed.
