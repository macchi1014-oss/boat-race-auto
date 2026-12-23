# Fixed-Budget Hybrid Fill Test — 2026-12-22

## Question

The deduplicated hybrid (current main 3 + saved baseline backup 3) had only 3,145 distinct tickets across 554 races because 139 races contained overlaps. This test restores a fixed six-distinct-ticket budget by filling any remaining slots, in order, from the current model's backup list.

## Rule tested

1. Start with current `main_candidates` (3 tickets).
2. Add saved `baseline_backup_candidates` in order, skipping duplicates.
3. If fewer than six distinct tickets remain, add current `backup_candidates` in order, skipping duplicates until six distinct tickets are present.
4. Stake ¥100 per distinct ticket.

All rows are the same paired 554 settled races, with prediction timestamp before close. No result information is used to select tickets.

## Results

| Strategy | Distinct tickets | Hits | Hit rate | Stake | Return | ROI | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Current six | 3,324 | 157 | 28.34% | ¥332,400 | ¥204,710 | 61.59% | -¥127,690 |
| Saved baseline six | 3,324 | 86 | 15.52% | ¥332,400 | ¥244,470 | 73.55% | -¥87,930 |
| Deduplicated hybrid (variable 4–6 tickets) | 3,145 | 144 | 25.99% | ¥314,500 | ¥275,520 | 87.61% | -¥38,980 |
| **Fixed-six hybrid (current backup fills gaps)** | **3,324** | **149** | **26.90%** | **¥332,400** | **¥286,130** | **86.08%** | **-¥46,270** |

The fixed-six rule restores comparable spend, but its ROI is 1.53 percentage points lower than the variable-ticket deduplicated hybrid. It remains 14.0 percentage points above break-even? No: ROI 86.08% is 13.92 percentage points **below** break-even. It is also still a losing strategy.

A second fill rule that uses saved baseline main tickets to fill the gaps produced 148 hits and ¥285,870 return (86.00% ROI), slightly worse than the current-backup fill rule.

## Daily stability

| Date | Races | Hits | Hit rate | ROI | Net |
|---|---:|---:|---:|---:|---:|
| 2026-12-18 | 98 | 28 | 28.57% | 128.74% | +¥16,900 |
| 2026-12-19 | 144 | 35 | 24.31% | 59.66% | -¥34,850 |
| 2026-12-20 | 168 | 42 | 25.00% | 54.81% | -¥45,550 |
| 2026-12-21 | 144 | 44 | 30.56% | 119.94% | +¥17,230 |

Two days positive, two negative. This remains a four-date retrospective sample and does not establish stability.

## Decision

Keep the fixed-six hybrid as a shadow candidate only. The variable-ticket hybrid had the highest retrospective ROI, while fixed-six hybrid is the more budget-comparable version. Neither is profitable in aggregate. Do not promote either to production; continue prospective, frozen-rule evaluation before any model change.
