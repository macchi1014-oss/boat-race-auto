# Batch 211 — Hybrid ticket-set replay across all paired rows

Date: 2026-12-26
Branch: `research/multi-team-pilot`
Scope: read-only replay using the repository's persisted `data/predictions.csv` and `data/race_results.csv`. No production or prediction code changes.

## Cohort and limits

- Joined prediction/result rows with both legacy baseline lists available: **554**.
- All rows are dated **2026-12-18 through 2026-12-21** (four days only).
- Complete-course rows: **446**; partial-course rows: **108**.
- These are not a new forward cohort and overlap prior Batch 206/207 analysis. Results are diagnostic, not independent validation.

## Six-slot strategy comparison

Each portfolio uses three tickets from the first list plus three from the second list, at a nominal six slots / ¥600 per race. A hit is counted once per race.

| Strategy | Races | Hits | Hit rate | Return* | ROI* | Net* | Duplicate slots |
|---|---:|---:|---:|---:|---:|---:|---:|
| PL main + PL backup | 554 | 157 | 28.34% | ¥204,710 | 61.59% | -¥127,690 | 0 |
| PL main + legacy backup | 554 | 144 | 25.99% | ¥287,720 | 86.56% | -¥44,680 | 179 |
| Legacy main + legacy backup | 554 | 86 | 15.52% | ¥244,470 | 73.55% | -¥87,930 | 0 |
| PL main + legacy main | 554 | 143 | 25.81% | ¥191,110 | 57.49% | -¥141,290 | 399 |

*For portfolios containing duplicate ticket slots, this table treats each repeated slot as another ¥100 stake on the same winning combination, so payout is multiplied by the number of matching slots. This is the literal six-slot / six-stakes accounting. The PL+legacy-backup portfolio has 179 repeated slots across the cohort.

### Accounting sensitivity for PL main + legacy backup

If duplicate tickets are instead treated as one unique ticket and their duplicate stakes are removed (without adding replacement tickets), the same 554 races produce:

- Unique stake: **¥314,500** (instead of ¥332,400 nominal six-slot stake).
- Return: **¥275,520** (one payout per unique winning ticket).
- ROI: **87.61%**.

If the unique payout is divided by the full ¥332,400 nominal stake, ROI is **82.89%**. These conventions answer different staking questions; neither should be silently mixed with the six-slot duplicated-stake calculation.

## Complete vs partial course availability

| Strategy | Complete course (446) hit / ROI | Partial course (108) hit / ROI |
|---|---:|---:|
| PL main + PL backup | 30.94% / 66.02% | 17.59% / 43.27% |
| PL main + legacy backup | 28.70% / 98.36%* | 14.81% / 37.81% |
| Legacy main + legacy backup | 16.37% / 81.22% | 12.04% / 41.85% |

*Literal duplicated-slot payout accounting. Under one-payout-per-race accounting, the complete-course PL-main + legacy-backup ROI is 93.80%, matching the prior Batch 206 convention.

## Findings

1. **PL main + PL backup has the highest hit rate** in this four-day cohort: 157/554 (28.34%). It does not preserve as much payout: ROI 61.59%.
2. **PL main + legacy backup retains more payout**: 144/554 hits (25.99%) and 86.56% ROI with repeated slots treated as repeated stakes. It remains below break-even.
3. The hybrid advantage is not a stable profitability result. It is concentrated in a short four-day window and is sensitive to duplicate-ticket accounting.
4. The partial-course subset is materially weaker for every tested portfolio. This reinforces the need to keep partial-course input quality separate rather than blend it into the complete-course result.
5. No candidate beyond the stored top-three legacy main/backup lists can be evaluated historically with exact fidelity. Batch 209's full-24 capture is intended to fix that prospectively, once research predictions are actually generated with the instrumented branch.

## Decision

**HOLD — no strategy adopted and no production changes.**

The useful trade-off is now explicit: PL+PL is the hit-rate-oriented baseline; PL main + legacy backup is the payout-preservation candidate. Neither is profitable in this cohort. The next meaningful test requires newly captured full-24 rankings and a genuinely new chronological forward sample, with duplicate stakes and replacement rules fixed before outcomes are inspected.
