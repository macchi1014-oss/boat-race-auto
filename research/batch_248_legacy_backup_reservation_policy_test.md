# Batch 248 — Which legacy backup should be reserved? Rank-first vs longest-odds backup

Date: 2026-12-27 (JST)

## Question
Batch 247's two-odds-replacement policy preserves the first original legacy backup and replaces the other two. This audit asks whether preserving the legacy backup with the highest contemporaneous official odds better protects longshot coverage.

## Source and eligibility
Recomputed from:
- official odds snapshots: `data/official_trifecta_odds_snapshots.jsonl`, SHA `307de4337a9d1e4a24279fbabdbe86becc06e6b2`
- predictions: `data/predictions.csv`, SHA `1bb60f7e21aa23348780f9b1ee5df783087c2414`
- results: `data/race_results.csv`, SHA `40aec79876d589c180e15110240a5266eb0c04c9`

Same strict rules as the locked audit: verified 120-way odds only, prediction generated before odds capture, odds capture before close, capture within 0–15 minutes of deadline, exactly six original tickets, settled result. Naive prediction timestamps interpreted as JST (+09:00), matching `parse_jst`. Eligibility reproduced exactly: 1,606 races, 22 dates (Dec 5–26); exclusions: 1,602 odds captured before prediction, 11 missing prediction/result, 6 outside 15 minutes.

Both alternatives preserve all three main tickets and add the two shortest-odds combinations not in the original six. They differ only in which of the three original backups is retained:
- **Rank-first reserve:** retain backup[0], matching the Batch 247 two-replacement policy.
- **Longest-odds reserve:** retain whichever original backup has the highest official odds at capture time.

## Overall comparison

| Policy | Hits | Hit rate | ROI | Profit |
|---|---:|---:|---:|---:|
| Original six | 342 | 21.30% | 69.66% | -¥292,330 |
| Rank-first reserve + 2 odds additions | 528 | 32.88% | 75.30% | -¥238,030 |
| Longest-odds reserve + 2 odds additions | 495 | 30.82% | 76.66% | -¥224,940 |

The longest-odds reserve has 33 fewer hits than rank-first, but returns ¥13,090 more and lifts uncapped ROI by 1.36pp. Paired date-cluster bootstrap (20,000 resamples, 22 date clusters) for longest-odds vs rank-first: ROI delta +1.36pp, 95% interval [-6.37, +9.04]pp. Versus original six: +6.99pp, interval [-0.88, +14.87]pp. Neither difference is statistically conclusive.

## Payout-cap sensitivity: longest-odds minus rank-first

| Per-hit payout cap | ROI difference |
|---:|---:|
| ¥1,000 | -2.74pp |
| ¥3,000 | -2.50pp |
| ¥5,000 | -1.11pp |
| ¥10,000 | +0.77pp |
| ¥20,000 | +1.15pp |
| Uncapped | +1.36pp |

The longest-odds reserve loses under low payout caps and gains only when larger payouts are allowed to contribute. This is consistent with a longshot-protection trade-off, not a general improvement.

## High-payout retention

| Winning payout threshold | Rank-first captured | Longest-odds captured |
|---:|---:|---:|
| ¥5,000+ | 17 / 450 | 22 / 450 |
| ¥10,000+ | 5 / 243 | 7 / 243 |
| ¥20,000+ | 0 / 123 | 1 / 123 |

Paired hit transitions: both policies captured 481 winners; rank-first only 47; longest-odds only 14; neither 1,064. The long-odds reserve recovers some larger-payout winners but gives up more ordinary hits.

## Chronological split

First 11 dates (n=768):
- Rank-first: hit 29.69%, ROI 83.65%.
- Longest-odds: hit 27.99%, ROI 84.61%.

Last 11 dates (n=838):
- Rank-first: hit 35.80%, ROI 67.65%.
- Longest-odds: hit 33.41%, ROI 69.37%.

The longest-odds reserve has slightly higher ROI in both halves, but lower hit rate in both. All four ROI values remain below 100%.

## Decision
**HOLD — no production change.** Longest-odds reservation is a plausible way to protect one legacy longshot, but its edge over rank-first is small, confidence intervals cross zero, and its advantage disappears under lower payout caps. It should not replace the rank-first reserve as a default.

## Next research step
Test a less blunt reserve rule using only information available at prediction time: retain the legacy backup with the highest model-implied probability of being a longshot-relevant outcome (or a precomputed legacy rank/score proxy), rather than choosing by realized odds. If that score is unavailable in historical rows, do not reconstruct it from future odds; instead add it to prospective research-only capture. Compare with both frozen policies on a new forward period. Keep all production picks unchanged.
