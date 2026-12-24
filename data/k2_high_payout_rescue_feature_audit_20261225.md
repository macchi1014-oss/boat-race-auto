# K2 high-payout rescue feature audit — 2026-12-25

## Scope
- 1,034 paired races from Dec 18–24 with current and stored-baseline ticket fields.
- 149 races had payout ≥¥10,000.
- Compared the actual winning first-place lane against pre-race ranking fields stored in `evaluation_details`: national win rate, local win rate, motor top-2%, average start timing, and exhibition time.
- These are retrospective descriptive checks. The winning lane is used only to measure rank; it is not available pre-race.

## K2 high-payout exact hits missed by current
K2 hit six ≥¥10,000 races that current selected did not hit:

| Date | Venue/R | Winning combo | Payout | Winner rank: national / local / motor / ST / exhibition |
|---|---|---|---:|---|
| Dec 18 | 13R6 | 4-6-1 | ¥21,410 | 2 / 1 / 6 / 2 / 1 |
| Dec 18 | 13R8 | 3-6-5 | ¥12,280 | 1 / 1 / 6 / 1 / 3 |
| Dec 18 | 24R4 | 2-3-1 | ¥10,150 | 2 / 5 / 2 / 1 / 5 |
| Dec 19 | 17R2 | 2-6-1 | ¥15,700 | 2 / 1 / 2 / 3 / 6 |
| Dec 21 | 6R10 | 6-2-4 | ¥38,700 | 3 / 2 / 2 / 2 / 4 |
| Dec 23 | 15R6 | 1-5-4 | ¥17,580 | 2 / 2 / 2 / 1 / 2 |

All six winners were top-3 in national win rate and average start timing; five of six were top-3 in local win rate; four of six were top-3 in motor top-2%; three of six were top-3 in exhibition time. This looks like a possible commonality, but it is only six observations selected because K2 already hit them.

## Does the apparent commonality identify high payouts?
Tested a simple pre-race condition: the actual winning lane was top-3 in all three of national win rate, local win rate, and average start timing.

| Cohort | Races | Condition met | Rate |
|---|---:|---:|---:|
| All paired races | 1,034 | 499 | 48.3% |
| Payout ≥¥10,000 | 149 | 44 | 29.5% |
| Payout below ¥10,000 | 885 | 455 | 51.4% |

The condition is less common in high-payout races, not more. It therefore does not explain or screen for high payouts. Five of six K2 rescue winners sharing the condition is a small-sample coincidence risk, not a usable predictive signal.

## Decision
- Do not add a gate or bonus for this three-feature intersection.
- Do not treat exhibition-time rank as a rescue signal; it was top-3 for only three of six rescued winners.
- K2's six high-payout rescues remain examples of portfolio coverage, not evidence of a repeatable feature pattern.
- Continue research by looking at the actual pre-race ticket-ranking/axis disagreements and exact alternative-axis ticket construction, with frozen future validation. No production changes.
