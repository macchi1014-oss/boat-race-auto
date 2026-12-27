# Batch 290: Timestamp-gated preview-course ST paired replay readout

Date: 2026-12-27
Branch: research/multi-team-pilot
Source run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52120349140
Artifact: preview-course-replay-output (artifact ID 17980114648)

## Scope and integrity

- 2,510 identical paired race keys across all four policies.
- 34 race dates in the chronological replay.
- All policies use six hypothetical tickets at ¥100 each (¥600 per race).
- Feature construction is strictly prior-date only; same-day results are excluded from prediction features.
- Preview course accepted only when course is 1–6, snapshot_captured_at exists, and snapshot_minutes_before_deadline is positive.
- No entry-lane fallback.
- Current-race results are used only for evaluation.
- Research only; live predictions are unchanged.

The workflow completed replay, cohort validation, and artifact upload. Publishing the output files to the research branch remained stuck in progress, so this report was calculated directly from the successfully uploaded artifact ZIP.

## Aggregate results

| Policy | Feature-active races | Winner top-1 | Winner in top-4 | Six-ticket hits | Hit rate | Return | ROI | Profit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 0 | 36.06% | 86.57% | 469/2,510 | 18.69% | ¥1,106,420 | 75.08% | -¥367,180 |
| Snapshot-course raw ST | 932 (37.13%) | 36.06% | 87.01% | 483/2,510 | 19.24% | ¥1,144,290 | 77.65% | -¥329,310 |
| Timestamp-gated preview-course raw ST | 1,463 (58.29%) | 35.98% | 86.97% | 499/2,510 | 19.88% | ¥1,186,040 | 80.49% | -¥287,560 |
| Timestamp-gated preview-course k=5 | 2,162 (86.14%) | 35.26% | 86.77% | 471/2,510 | 18.76% | ¥982,320 | 66.66% | -¥491,280 |

## Paired comparison against baseline

Paired outcomes were recomputed race by race from the artifact CSV. Candidate-only means the candidate hit and baseline missed; baseline-only is the reverse.

| Policy vs baseline | Candidate-only hits | Baseline-only hits | Both hit | Neither | Net hit change | Return change |
|---|---:|---:|---:|---:|---:|---:|
| Snapshot-course raw ST | 42 | 28 | 441 | 1,999 | +14 | +¥37,870 |
| Preview-course gated raw ST | 70 | 40 | 429 | 1,971 | +30 | +¥79,620 |
| Preview-course gated k=5 | 83 | 81 | 388 | 1,958 | +2 | -¥124,100 |

## Date-cluster paired bootstrap

20,000 paired bootstrap resamples; race dates (34 clusters) resampled with replacement. Hit-rate delta is in percentage points. ROI delta is the return difference divided by the same ¥600-per-race stake, also in percentage points.

| Policy vs baseline | Hit-rate delta | 95% CI | ROI delta | 95% CI |
|---|---:|---:|---:|---:|
| Snapshot-course raw ST | +0.56 pp | [-0.12, +1.34] | +2.57 pp | [-3.96, +11.91] |
| Preview-course gated raw ST | +1.20 pp | [+0.29, +2.14] | +5.41 pp | [-2.04, +15.13] |
| Preview-course gated k=5 | +0.08 pp | [-0.77, +0.91] | -8.42 pp | [-21.50, +2.18] |

## Interpretation and decision

1. **Preview-course gated raw ST is the strongest historical candidate in this comparison.** It adds 30 net hits, has 70 candidate-only versus 40 baseline-only hits, and improves the point estimates by +1.20 hit-rate points and +5.41 ROI points.
2. Its date-cluster hit-rate interval is positive in this bootstrap, but the ROI interval still crosses zero. The replay is retrospective and covers only 34 dates; it does not establish a durable edge or profitability.
3. Snapshot-course raw ST also trends positive, but both paired intervals include zero.
4. The k=5 shrinkage version is not supported: only +2 net hits and ¥124,100 lower return than baseline.
5. Preview-course gating increases feature coverage from 37.13% under snapshot-course-only ST to 58.29%. This is a coverage benefit, not proof that preview course itself is independently more accurate; its gate and data timing must continue to be respected.

**Decision: KEEP IN RESEARCH / FORWARD SHADOW ONLY. Do not adopt in production.** The best candidate still returned only 80.49% in this retrospective cohort, well below break-even. Continue prospective, pre-deadline shadow collection and evaluate on a fresh, untouched period before any production discussion.

## Reproducibility

- CSV: preview_course_replay.csv
- JSON: preview_course_replay.json
- Artifact ZIP: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52120349140
- Replay run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/52120349140
