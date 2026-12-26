# Batch 247 — Official-odds replacement count: payout-cap and longshot-retention stress test

Date: 2026-12-27 (JST)

## Scope and reproducibility
Recomputed from the current main-branch source files using the exact locked eligibility and selection policy in `official_odds_locked_policy_audit.py`:
- odds snapshots blob SHA: `5f62d726dac51c7e0cebc71eba39c25233fa4f66`
- predictions blob SHA: `1bb60f7e21aa23348780f9b1ee5df783087c2414`
- results blob SHA: `40aec79876d589c180e15110240a5266eb0c04c9`

The timestamp parser treated naive prediction timestamps as JST (+09:00), matching the Python audit's `parse_jst`. This is essential: interpreting naive timestamps as UTC would incorrectly reject the whole cohort. Recomputed eligibility exactly matched the existing audit: 1,606 races; exclusions 1,602 odds-before-prediction, 9 missing prediction/result, 6 outside the 15-minute window. 22 dates, 2026-12-05 through 2026-12-26.

Policy variants preserve all three original main tickets and replace the last 0/1/2/3 original backup tickets with the same number of lowest-odds combinations not in the original six. Each race remains six unique tickets and ¥600 hypothetical stake.

## Overall results

| Backup replacements | Hit rate | Uncapped ROI | Profit |
|---:|---:|---:|---:|
| 0 (baseline) | 21.30% | 69.66% | -¥292,330 |
| 1 | 27.90% | 72.67% | -¥263,330 |
| 2 | 32.88% | 75.30% | -¥238,030 |
| 3 | 34.99% | 77.22% | -¥219,510 |

Date-cluster paired bootstrap 95% ROI-delta intervals from the locked audit:
- 1 replacement: [-3.47, +8.71]pp
- 2 replacements: [-5.46, +15.79]pp
- 3 replacements: [-5.64, +19.93]pp

All intervals include zero. More replacements improve pooled hit rate, but no replacement count has statistically conclusive ROI improvement.

## Payout-cap stress

Capping each winning ticket's payout at the stated amount (same ¥600 stake per race) gives:

| Payout cap | Baseline | Replace 1 | Replace 2 | Replace 3 |
|---:|---:|---:|---:|---:|
| ¥1,000 | 29.41% | 37.30% | 44.94% | 48.85% |
| ¥2,000 | 42.07% | 49.87% | 57.98% | 63.02% |
| ¥3,000 | 49.38% | 56.16% | 62.91% | 67.42% |
| ¥5,000 | 56.82% | 62.25% | 67.31% | 71.17% |
| ¥10,000 | 64.97% | 69.22% | 72.43% | 75.32% |
| ¥20,000 | 69.45% | 72.67% | 75.30% | 77.22% |

The replacement advantage remains positive under every cap tested; it is not solely an artifact of a few unlimited jackpots. Nevertheless, every variant remains below 100% ROI. The cap test does not establish profitability.

## High-payout winner retention

| Payout threshold | Eligible races | Baseline captured | Replace 1 | Replace 2 | Replace 3 |
|---:|---:|---:|---:|---:|---:|
| ¥5,000+ | 450 | 26 | 22 | 17 | 15 |
| ¥10,000+ | 243 | 9 | 8 | 5 | 4 |
| ¥20,000+ | 123 | 1 | 0 | 0 | 0 |
| ¥30,000+ | 73 | 0 | 0 | 0 | 0 |

No replacement count newly captured a high-payout winner in these cohorts. Replacement removes previously captured high-payout winners: at ¥5,000+, 4/9/11 winners dropped for 1/2/3 replacements; at ¥10,000+, 1/4/5 dropped. This confirms a real trade-off against the legacy longshot coverage.

## Chronological robustness

First 11 dates (n=768):
- Replace 1: hit 25.52%, ROI 82.37%, +2.95pp ROI vs baseline.
- Replace 2: hit 29.69%, ROI 83.65%, +4.23pp.
- Replace 3: hit 32.42%, ROI 82.44%, +3.02pp.

Last 11 dates (n=838):
- Replace 1: hit 30.07%, ROI 63.79%, +3.06pp.
- Replace 2: hit 35.80%, ROI 67.65%, +6.92pp.
- Replace 3: hit 37.35%, ROI 72.44%, +11.71pp.

Two replacements lead in the earlier half; three replacements lead in the later half. This changing relative performance argues against selecting three replacements from the pooled result alone.

## Interpretation and decision

**HOLD — do not change production picks.**

- The odds-ranked additions consistently raise hit rate and capped ROI in this historical paired replay.
- Replacing two backups is the best compromise in this sample: it retains one original legacy backup, improves hit rate by 11.58pp, and improves capped ROI at every cap tested.
- Replacing all three backups gives the highest pooled hit rate and ROI, but removes the entire legacy backup layer and loses more high-payout coverage; its relative advantage is stronger only in the later chronological half.
- No variant is profitable at the tested six-ticket stake, and every date-cluster confidence interval crosses zero.

Next test should compare a constrained hybrid that explicitly reserves one longshot backup chosen by the legacy rank model, with one or two odds-ranked replacements. The reservation rule must be fixed before a new forward sample; no thresholds should be tuned against payout outcomes. Production remains unchanged.
