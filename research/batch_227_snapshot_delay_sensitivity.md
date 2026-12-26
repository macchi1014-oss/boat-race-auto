# Batch 227 — Snapshot-delay sensitivity check

Date: 2026-12-27 (JST)
Source: main branch `data/official_beforeinfo_12_20_shadow_history.csv`; 15–20 minutes-to-deadline cohort, n=199.
Research-only; no production changes.

## Question

Does the preserve-baseline-main / refresh-backup policy work better when the official snapshot is captured later relative to the baseline prediction? We grouped the existing paired sample by `snapshot_delay_minutes`. This is an observational diagnostic, not a causal estimate: delay can be confounded by venue, race time, and date.

## Results by snapshot delay

| Snapshot delay | n | Baseline hit | Hybrid hit | Baseline ROI | Hybrid ROI | Hybrid ROI capped at ¥5,000 |
|---|---:|---:|---:|---:|---:|---:|
| 1.5–2.5 min | 21 | 9.5% | 4.8% | 25.6% | 8.3% | 8.3% |
| 2.5–3.5 min | 98 | 22.4% | 23.5% | 57.3% | 122.1% | 64.8% |
| Over 3.5 min | 79 | 22.8% | 24.1% | 66.9% | 99.6% | 77.9% |

The shortest-delay group is very small and performs poorly; it is not evidence for a useful cutoff. The two larger groups show small hit-rate gains (+1.1 and +1.3 percentage points), but return gains are much larger than hit gains, suggesting payout mix still matters.

## Chronological check at ¥5,000 cap

| Snapshot delay | Dec 8–17 n / baseline→hybrid ROI | Dec 18–26 n / baseline→hybrid ROI |
|---|---:|---:|
| 1.5–2.5 min | 17 / 31.7%→10.3% | 4 / 0.0%→0.0% |
| 2.5–3.5 min | 59 / 54.0%→52.1% | 39 / 62.3%→84.1% |
| Over 3.5 min | 19 / 53.7%→53.7% | 60 / 69.1%→85.6% |

For the two larger groups, the capped ROI advantage is absent in the earlier block and appears only in the later block. This does not establish a stable timing relationship.

## Data availability check

At the latest main-branch diagnostic visible during this run, `captured_at=2026-12-27T06:03:27+09:00`, 192 races were listed but zero were within the 120-minute capture window, so no same-day official snapshots had been saved yet. The official snapshot directory contained partitions through 2026-12-26 only. Therefore this batch adds no new forward-settled evidence; it is a retrospective sensitivity check.

## Decision

**HOLD. No snapshot-delay cutoff or timing adjustment should be adopted.**

The only useful signal is that the backup-refresh hit rate was marginally higher in the two larger delay groups. The return lift remains unstable across chronological blocks and cannot be attributed to delay itself. Continue with forward-only collection once valid same-day near-deadline snapshots exist; keep the baseline main tickets untouched and compare backup refresh on identical race keys.

No actual betting is represented. No profitability claim is made.
