# Predicted-axis lane and high-payout miss audit (2026-12-20)

## Scope
- Source: `data/second_gen_axis_miss_profile.csv`
- 1,983 settled races; high payout label is trifecta payout >= ¥10,000.
- Axis lane is the model's pre-race top-1 lane. Actual winner and payout are used only as evaluation labels.
- Research-only retrospective analysis; no live scoring or ticket changes.

## All-race axis performance by predicted top-1 lane

| Predicted axis lane | Races | Axis correct | Axis accuracy | Six-ticket hits | High-payout races | High-payout share |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 577 | 427 | 74.0% | 148 | 77 | 13.3% |
| 2 | 352 | 98 | 27.8% | 71 | 52 | 14.8% |
| 3 | 314 | 88 | 28.0% | 55 | 49 | 15.6% |
| 4 | 264 | 63 | 23.9% | 46 | 47 | 17.8% |
| 5 | 231 | 36 | 15.6% | 25 | 50 | 21.6% |
| 6 | 245 | 11 | 4.5% | 26 | 51 | 20.8% |

The predicted axis lane 1 dominates ordinary axis accuracy, while lanes 5 and 6 have much higher high-payout incidence in this sample. These are different tasks: a lane-1 axis is usually safer, but it does not cover the race shapes that produce many large trifecta payouts.

## High-payout subset (>= ¥10,000)

| Predicted axis lane | High-payout races | Axis correct | Axis accuracy | Six-ticket hits | Ticket hit rate | Winner in top four |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 77 | 7 | 9.1% | 5 | 6.5% | 75.3% |
| 2 | 52 | 13 | 25.0% | 1 | 1.9% | 65.4% |
| 3 | 49 | 13 | 26.5% | 1 | 2.0% | 85.7% |
| 4 | 47 | 10 | 21.3% | 3 | 6.4% | 74.5% |
| 5 | 50 | 8 | 16.0% | 2 | 4.0% | 62.0% |
| 6 | 51 | 5 | 9.8% | 3 | 5.9% | 56.9% |

The key distinction is between identifying the winner somewhere in the top four and selecting the correct first-place axis. For predicted axis lanes 1 and 6, the high-payout axis accuracy is particularly weak (9.1% and 9.8%). In lane 3, the winner is often still somewhere in the top four (85.7%), but the six-ticket exact hit rate is only 2.0%; that points to order/combination coverage as a separate issue for this group.

## Race-number band in the high-payout subset

| Race band | High-payout races | Axis misses | Axis accuracy | Six-ticket hits | Hit rate |
|---|---:|---:|---:|---:|---:|
| R1-R4 | 105 | 87 | 17.1% | 5 | 4.8% |
| R5-R8 | 114 | 98 | 14.0% | 2 | 1.8% |
| R9-R12 | 107 | 85 | 20.6% | 8 | 7.5% |

R5-R8 remains the weakest high-payout segment in this sample. The lane breakdown suggests that a single blanket “alternative axis” rule would be too crude: lane 3 often has the winner in the top four, while lanes 1 and 6 more often fail at the axis itself.

## Research implications
1. Separate two failure modes: (a) winner not adequately represented among top candidates; (b) winner is in the top four but the first-place axis / ordered trifecta is wrong.
2. For lane-1 and lane-6 predicted axes, investigate pre-race race-shape indicators that might signal axis fragility. Do not simply penalize lane 1: its all-race axis accuracy is 74.0%.
3. For lane-3 predicted axes, investigate ordering and ticket construction separately from candidate inclusion.
4. Treat predicted axis lane as a stratification variable, not a standalone risk rule. High-payout status is an outcome label and must never be used as a predictor.
5. Validate any future lane-conditional rule on a later untouched chronological block, with ordinary hit rate, high-payout capture, and ROI reported separately.

## Limitations and decision
- Retrospective descriptive cells; high-payout samples per lane are only 47–77 races.
- Payout depends on the full finishing order and market prices; high-payout share is not a direct measure of pre-race upset probability.
- No significance test or causal claim is made.
- No production model, ticket construction, or `main.py` change.
