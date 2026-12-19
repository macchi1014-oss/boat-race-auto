# Official late-beforeinfo refresh: stratified diagnosis (2026-12-20)

## Scope and method
Research-only paired shadow audit. Used the latest qualifying official snapshot per race from `data/official_beforeinfo_12_20_shadow_history.csv`; one race counted once. Settled sample: 252 races (2026-12-08 to 2026-12-19), six distinct tickets per policy, hypothetical ¥600 stake/race. Official exhibition ST remained a completeness gate only, not a model feature. No production logic or stake settings changed.

## Headline
- Baseline: 39/252 hits (15.48%), return ¥55,000, ROI 36.38%.
- Late snapshot: 36/252 hits (14.29%), return ¥66,200, ROI 43.78%.
- Difference: -3 hits, hit rate -1.19 percentage points, ROI +7.41 points, profit difference +¥11,200.
- Tickets changed in 222/252 settled races. Main axis changed in 73/252 settled races (the raw event count is 74; one event was not settled in this sample).

## Stratification: axis and ticket changes
| Segment | Races | Baseline hits | Shadow hits | Baseline ROI | Shadow ROI | Profit delta |
|---|---:|---:|---:|---:|---:|---:|
| Main axis changed | 73 | 14 (19.18%) | 13 (17.81%) | 46.60% | 34.27% | -¥5,400 |
| Main axis unchanged | 179 | 25 (13.97%) | 23 (12.85%) | 32.21% | 47.66% | +¥16,600 |
| Any ticket changed | 222 | 32 (14.41%) | 29 (13.06%) | 32.18% | 40.59% | +¥11,200 |
| Tickets identical | 30 | 7 (23.33%) | 7 (23.33%) | 67.44% | 67.44% | ¥0 |

Axis changes were not a winning lever in this sample: the axis-changed group lost one hit and ¥5,400 versus baseline. The net ROI improvement came from races where the first-place axis stayed the same but second/third-order combinations changed.

## Payout sensitivity
- Payout >= ¥10,000: 38 races. Baseline 0 hits; shadow 1 hit; shadow return ¥21,410; segment ROI 93.90%.
- Payout < ¥10,000: 214 races. Baseline 39 hits; shadow 35 hits; ROI 42.83% -> 34.88%; profit delta -¥10,210.
- The sole high-payout shadow hit was 2026-12-18, venue 13, race 6: result 4-6-1, payout ¥21,410. The baseline missed it; the refresh included it. Main axis did not change; the refresh added/retained the winning order in its ticket set.
- Thus the entire aggregate profit improvement is payout-sensitive and depends on one race. Removing that race changes the profit delta from +¥11,200 to -¥10,210. This is not robust evidence of a general improvement.

## Date-level stability
| Date | Races | Baseline hits | Shadow hits | Profit delta |
|---|---:|---:|---:|---:|
| 12/08 | 21 | 3 | 4 | +¥370 |
| 12/09 | 12 | 4 | 2 | -¥3,640 |
| 12/10 | 24 | 4 | 3 | -¥1,560 |
| 12/11 | 25 | 3 | 1 | -¥3,500 |
| 12/12 | 22 | 3 | 4 | +¥260 |
| 12/13 | 14 | 3 | 4 | +¥780 |
| 12/14 | 23 | 2 | 1 | -¥3,290 |
| 12/15 | 21 | 1 | 2 | +¥2,030 |
| 12/16 | 22 | 4 | 3 | -¥1,110 |
| 12/17 | 19 | 5 | 4 | -¥1,060 |
| 12/18 | 26 | 3 | 5 | +¥22,370 |
| 12/19 | 23 | 4 | 3 | -¥450 |

Only 4 of 12 dates had a positive profit delta; 8 were negative. The 12/18 gain dominates the aggregate. The late refresh is not consistently better day to day.

## Conclusions and next test
1. Do not deploy the late refresh as a general replacement. It reduced hit rate and its ROI gain is explained by one ¥21,410 hit.
2. Do not promote main-axis switching: the axis-changed subgroup underperformed baseline on both hits and ROI.
3. The most defensible follow-up is a frozen, prospective test of second/third-place ticket reordering while holding the saved first-place axis fixed. Report both hit rate and ROI, and separately track >=¥10,000 payouts.
4. Keep official exhibition ST out of the scorer until independently validated; in this audit it only certified snapshot completeness.
5. Wait for a larger prospective cohort across multiple dates before any production change. Existing 252-race shadow sample is retrospective/descriptive and not a profitability claim.
