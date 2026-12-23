# Selection-Model and Payout-Concentration Audit — 2026-12-22

## Scope

Same paired retrospective dataset: 554 races with valid saved baseline candidates, result match, and a prediction timestamp before close. The selection-model split is:
- `pairwise_plackett_luce_2025_v1`: 501 races
- `rank_points_v1_partial_course`: 53 races

The 53 `rank_points_v1_partial_course` rows produced identical current, baseline, and hybrid ticket sets and results: 3 hits / 53 (5.66%), ROI 12.04%. This is a small subset and provides no evidence for choosing among the three strategies.

## Results by selection model

| Strategy | Races | Hits | Hit rate | Stake | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Current six — pairwise | 501 | 154 | 30.74% | ¥300,600 | ¥200,880 | 66.83% | -¥99,720 |
| Baseline six — pairwise | 501 | 83 | 16.57% | ¥300,600 | ¥240,640 | 80.05% | -¥59,960 |
| Deduplicated hybrid — pairwise | 501 | 141 | 28.14% | ¥282,700 | ¥271,690 | **96.11%** | -¥11,010 |
| Fixed-six hybrid — pairwise | 501 | 146 | 29.14% | ¥300,600 | ¥282,300 | 93.91% | -¥18,300 |

The deduplicated hybrid is closest to break-even in this group, but remains negative. The fixed-six hybrid has five more hits but lower ROI. This reinforces that hit rate and return are not interchangeable.

## Payout concentration check

The deduplicated hybrid's ¥271,690 return is concentrated:
- The largest hit was ¥38,700 (venue 6, race 10, Dec 21).
- The five largest hit payouts total ¥98,240, or 36.16% of all return.
- Excluding all venue 6 rows: 479 races, ROI 76.79%, net -¥62,690.
- Excluding all venue 13 rows: 462 races, ROI 87.33%, net -¥33,050.
- Excluding both venues 6 and 13: 440 races, ROI 65.88%, net -¥84,730.

These exclusions are sensitivity diagnostics, not a proposal to filter venues. The sample is only four dates, and removing venues after seeing outcomes is not a valid prospective selection rule. The result is sensitive to a small number of high-payout races and cannot be treated as stable profitability.

## Decision

Do not promote the hybrid. Keep it as a shadow candidate and continue prospective evaluation with a frozen selection rule. Track both hit rate and ROI, plus payout concentration and venue/date stability. No production logic changed.
