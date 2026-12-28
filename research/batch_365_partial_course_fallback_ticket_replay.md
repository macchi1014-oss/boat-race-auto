# Batch365: Partial-course fallback vs base PL ticket replay on divergent rows

## Scope and selection
- Prediction source: `data/predictions_probability_shadow.csv`, branch `research/multi-team-pilot`, SHA `74a5efb99740f7b2880b1aaa37bf00c9da582de0`
- Outcome source: `data/race_results.csv`, branch `main`, SHA `d9e845e228fec934ce3f3c2339e0a628b3900bb9`
- Selected only the 9 rows identified in Batch364 where top-level partial-course fallback fields differ from the separately stored base PL inference fields.
- Compared the six listed tickets (3 main + 3 backup) from each output against the exact winning combination.
- Assumed ¥100 per ticket, six tickets (¥600/race), and payout_yen is the return for a ¥100 winning ticket.

## Results (n=9; highly selected diagnostic subset)
| Output | Hits | Return | Stake | ROI | Net |
|---|---:|---:|---:|---:|---:|
| Partial-course fallback top-level tickets | 2 | ¥1,930 | ¥5,400 | 35.74% | −¥3,470 |
| Base PL inference tickets | 1 | ¥910 | ¥5,400 | 16.85% | −¥4,490 |

- Both outputs hit different races; no overlap.
- Six races were missed by both.
- Fallback-only hits: 2 (Dec27 venue17 R7; Dec28 venue2 R6).
- Base-PL-only hit: 1 (Dec28 venue2 R3).

## Interpretation and limits
- The fallback ticket set did produce two hits in this tiny diagnostic subset, while the base PL tickets produced one.
- Both strategies were deeply negative on the fixed ¥600 stake assumption.
- This subset was selected because the two stored outputs disagreed; it is not a random or representative sample of all partial-course races. The difference cannot be generalized into a claim that fallback is better.
- Do not combine the fallback top1 lane with the base PL probability. The fallback probability fields are blank, so probability calibration for fallback remains unavailable.
- This replay evaluates ticket lists only on these 9 divergent rows. It is not a full partial-course cohort comparison and does not justify production changes.

## Decision
**HOLD.** Preserve fallback as a research candidate, but first build a complete, provenance-consistent partial-course cohort with matching probabilities and outcomes. No production change to model, tickets, or stakes.
