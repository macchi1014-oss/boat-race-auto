# Batch 207 — Hybrid temporal stability and payout concentration audit

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: re-audit of the 446 paired complete-course races used in Batch 206. This is the same historical cohort, not new evidence or an independent test.

## Coverage correction
All 446 eligible paired rows are dated **2026-12-18 through 2026-12-21**:
- Dec 18: 85 races
- Dec 19: 108 races
- Dec 20: 144 races
- Dec 21: 109 races

There are no eligible paired rows before Dec 18 in this extract. Therefore Batch 206's 446-race hybrid result must be interpreted as a four-day holdout-period diagnostic, not a broad multi-week or venue-general result. This cohort overlaps the Dec18–21 holdout used in earlier PL evaluation.

## PL main + baseline backup by day
Fixed six-ticket nominal stake ¥600 per race:

| Date | Races | Hybrid hits | Hit rate | Return | ROI |
|---|---:|---:|---:|---:|---:|
| Dec 18 | 85 | 24 | 28.24% | ¥68,660 | 134.63% |
| Dec 19 | 108 | 31 | 28.70% | ¥48,510 | 74.86% |
| Dec 20 | 144 | 35 | 24.31% | ¥47,620 | 55.12% |
| Dec 21 | 109 | 38 | 34.86% | ¥86,230 | 131.85% |

The hybrid's daily ROI ranges from 55.12% to 134.63%. Only two of four days exceed 100%. The aggregate nominal ROI of 93.80% is not stable day to day.

## Payout concentration
- Dec 18's largest hybrid winning payout was ¥21,410, 31.2% of that day's return.
- Dec 19's largest was ¥15,700, 32.4% of that day's return.
- Dec 20's largest was ¥7,460, 15.7% of that day's return.
- Dec 21's largest was ¥38,700, 44.9% of that day's return.

The aggregate advantage is sensitive to a small number of large payouts, particularly on Dec 21. This does not establish repeatable positive expectation.

## Duplicate-ticket accounting
Across the 446 races, the hybrid's six listed tickets contained 158 duplicate slots; the unique ticket count was 2,518 (rather than 2,676).
- Nominal six-slot accounting: stake ¥267,600, return ¥251,020, ROI 93.80%.
- Deduplicated stake at ¥100 per unique ticket: ¥251,800, return ¥251,020, ROI 99.69%, net -¥780.

The deduplicated figure assumes no replacement for repeated tickets. It is a bookkeeping sensitivity, not a validated six-distinct-ticket strategy. Replacement candidates beyond the currently stored top-three lists have not been tested.

## Decision
**HOLD / do not deploy the hybrid yet.** It remains a research candidate because the combined portfolio has a promising hit/return balance relative to PL-only, but its 446 rows are confined to four days, overlap a previously used holdout, show large day-to-day ROI swings, and are payout-concentrated. The next valid step is a genuinely new chronological forward shadow cohort with frozen ticket rules and explicit duplicate handling. Production remains unchanged.
