# Paired Axis Challenger — Research Result

Date: 2026-12-22  
Scope: research branch only; no production model changes.  
Reproducibility code: `paired_axis_swap_backtest.py`

## Question

When the stored first axis is not lane 1, does replacing that axis with the score-ranked runner-up improve the actual six-ticket trifecta result? A separate abstention comparison bets only when the score gap between the top two lanes is at least 10 points.

## Method

- Joined `predictions.csv`, `race_results.csv`, and `first_axis_reliability_audit.csv` by date / venue / race.
- Required a prediction timestamp earlier than the published close time.
- Restricted to the 2,770 settled races where the saved axis was non-lane-1 and the lane ranking reconstructed from the stored evaluation-detail points agreed with the audit's first and second lanes.
- Baseline: the exact saved three main + three backup combinations.
- Challenger: regenerate the six highest-ranked unique combinations using the same weighted combination score (first × 3 + second × 2 + third), but make the runner-up lane the main axis and use the next three combinations with a different first lane as backup.
- A winning trifecta pays the recorded 100-yen payout; each six-ticket set costs ¥600. Both strategies use identical races and stake per race.

## Main paired result — all non-lane-1 axes

| Metric | Saved six tickets | Runner-up axis swap |
|---|---:|---:|
| Races | 2,770 | 2,770 |
| Hits | 422 | 393 |
| Hit rate | 15.23% | 14.19% |
| Stake | ¥1,662,000 | ¥1,662,000 |
| Return | ¥1,115,560 | ¥1,155,680 |
| ROI | 67.12% | 69.54% |
| Net | -¥546,440 | -¥506,320 |
| Max drawdown | ¥557,180 | ¥512,120 |
| Longest losing streak | 37 | 65 |

The challenger had 29 fewer hits but returned ¥40,120 more. This is a payout-mix effect, not a hit-rate improvement. Both strategies remained substantially loss-making in this retrospective simulation. The challenger also had a much longer losing streak.

Paired race outcomes: current-only hits 88; swap-only hits 59; both hit 334; neither hit 2,289. The swap did not consistently rescue races the baseline missed.

## Abstention challenger — score gap >= 10

Only 299 of the 2,770 races met this threshold.

| Metric | Saved six tickets | Runner-up axis swap |
|---|---:|---:|
| Races bet | 299 | 299 |
| Hits | 47 | 57 |
| Hit rate | 15.72% | 19.06% |
| Stake | ¥179,400 | ¥179,400 |
| Return | ¥150,420 | ¥196,040 |
| ROI | 83.85% | 109.28% |
| Net | -¥28,980 | +¥16,640 |

This subset is promising but not sufficient for adoption. It is a retrospective threshold selected from the same data being evaluated, contains only 299 races, and has not yet been confirmed on an untouched future period. The score-gap strata are also non-monotonic: the largest 0–4.9 group (1,587 races) favors the saved tickets, while the 10–14.9 and 15+ groups favor the challenger. This pattern needs independent validation, not a hard-coded rule.

## Decision

**Do not adopt the axis swap or the abstention rule in production.** The full non-lane-1 sample gives a small ROI increase but a lower hit rate, with both approaches losing heavily. The gap >=10 subset is a testable hypothesis, not evidence of a robust edge.

Next experiment:
1. Freeze the threshold and challenger definition before opening a later holdout.
2. Track at least another 500 eligible non-lane-1 races, reporting day- and venue-level results and removing the top one / top three payout days as sensitivity checks.
3. Compare against a simple no-bet baseline on the same eligible races and report actual capital exposure separately from per-race ROI.
4. Have an independent audit verify combination construction, timestamp eligibility, and payout multiplication.

## Automation limitation

The saved ChatGPT research task remains daily. An attempt to change it to hourly was rejected by the current plan: hourly schedules are not available (supported recurring frequencies shown were daily, weekly, monthly, and yearly). An immediate run was successfully launched in this conversation. This means I cannot honestly promise continuous or hourly autonomous research between scheduled runs under the current automation limit. The existing daily task remains enabled; no claim of background execution between runs is made.
