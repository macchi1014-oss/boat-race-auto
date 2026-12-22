# Exhibition Ablation Stability and Ticket-Difference Audit — 2026-12-22

## Scope

Recomputed from `main:data/official_beforeinfo_ablation_history.csv`: 343 settled paired races from Dec 8–22. Four variants use six distinct tickets per race and ¥100 per ticket.

## Main finding: exhibition-only's ROI advantage is payout-concentrated

Across 343 races:
- Baseline: 59 hits, ¥88,710 return, 43.10% ROI.
- Exhibition-only: 54 hits, ¥153,730 return, 74.70% ROI.
- Exhibition-only has five fewer hits, despite ¥65,020 more return.
- Its single largest payout is 25.2% of all return; its three largest payouts are 49.8% of all return.
- Baseline's largest payout is 6.8% of return; its three largest are 17.9%.

Exhibition-only's advantage therefore comes mainly from a few high payouts, not a general increase in hit frequency.

## Daily paired return differences

Exhibition-only return minus baseline return by date:

| Date | Races | Return difference |
|---|---:|---:|
| Dec 8 | 21 | +¥370 |
| Dec 9 | 12 | -¥3,640 |
| Dec 10 | 24 | -¥1,560 |
| Dec 11 | 25 | -¥3,500 |
| Dec 12 | 22 | +¥260 |
| Dec 13 | 14 | +¥780 |
| Dec 14 | 23 | -¥3,290 |
| Dec 15 | 21 | +¥2,030 |
| Dec 16 | 22 | -¥1,110 |
| Dec 17 | 19 | -¥1,060 |
| Dec 18 | 26 | +¥22,370 |
| Dec 19 | 23 | -¥450 |
| Dec 20 | 31 | -¥2,420 |
| Dec 21 | 31 | +¥39,540 |
| Dec 22 | 29 | +¥16,700 |

Exhibition-only returned more than baseline on 7 dates and less on 8 dates. Three dates (Dec 18, 21, 22) contribute +¥78,610 of gross daily advantage; the remaining 12 dates net to -¥13,590. This is a pronounced concentration, not broad daily consistency.

## Ticket-set comparison

- Exhibition-only ticket sets differed from baseline on 312/343 races; identical on 31.
- Course-only ticket sets were identical to baseline on 292/343 races.
- Both-fields ticket sets were identical to exhibition-only on all 343 races.

Thus, in this sample, adding course number on top of exhibition time changed no selected tickets at all. Course-only changed tickets in 51 races but did not improve overall ROI. The identical both/exhibition outputs suggest the current scoring path may not be making a material distinction from course number under these captured conditions; do not infer that course is universally irrelevant.

Exhibition-only had 21 more hits than baseline on races where the binary hit outcome changed in its favor, but it also lost 26 baseline hits on other races. Net hit difference: -5.

## Decision

Do not adopt exhibition-only on these results. The ROI lift is driven by a few large returns and is negative on eight of fifteen dates. Keep the ablation as a shadow experiment. Next useful test: pre-register a non-payout-based subgroup analysis (e.g., exhibition-time rank/quality bands) and measure whether the ticket changes improve hit rate consistently, with all thresholds frozen before examining future results. No production logic changed.
