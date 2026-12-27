# Batch 291: Existing Shadow Candidates — Paired Performance and Temporal Stability

Date: 2026-12-27

## Scope and safeguards

Research-only audit of already-frozen shadow predictions in the main-branch data files. No production prediction logic, weights, ticket selection, staking, or schedule was changed.

For each candidate, races were joined to `race_results.csv` by date, venue, and race number. Only races with settled winning combinations were included. Baseline and candidate each use their own six frozen tickets (3 main + 3 backup), simulated at ¥100 per ticket (¥600 per race). A hit requires exact trifecta combination equality; payout is credited only when the corresponding six-ticket set hits.

Each candidate is compared against its own paired baseline cohort. Cohorts differ between candidate families because their shadow scripts have different eligibility/coverage. Results must not be compared as if they came from one common race sample.

Date-cluster bootstrap: 12,000 paired resamples, sampling race dates with replacement. The 24-date temporal split is a post-hoc stability diagnostic, not an untouched holdout: split at 2026-12-16, with dates before the cutoff treated as early and the cutoff date onward as late. It does not remove model-selection or multiple-testing risk.

## Paired results

| Candidate | Paired races | Baseline hits / rate | Candidate hits / rate | Hit delta | Baseline ROI | Candidate ROI | ROI delta | Return delta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Course ST raw (existing live shadow) | 3,713 | 600 / 16.16% | 632 / 17.02% | +32 (+0.86 pp) | 62.84% | 69.34% | +6.50 pp | +¥144,750 |
| Motor replacement | 3,096 | 498 / 16.09% | 545 / 17.60% | +47 (+1.52 pp) | 63.57% | 64.65% | +1.07 pp | +¥19,940 |
| Recent form | 3,107 | 499 / 16.06% | 502 / 16.16% | +3 (+0.10 pp) | 63.46% | 66.96% | +3.50 pp | +¥65,290 |

All candidates remain below 100% ROI. The reported return deltas are relative improvements over their paired baselines, not profits.

### Paired discordance

| Candidate | Candidate-only hits | Baseline-only hits | Both hit | Neither |
|---|---:|---:|---:|---:|
| Course ST raw | 150 | 118 | 482 | 2,963 |
| Motor replacement | 240 | 193 | 305 | 2,358 |
| Recent form | 24 | 21 | 478 | 2,584 |

### Date-cluster bootstrap (95% intervals)

| Candidate vs own baseline | Hit-rate delta | 95% CI | ROI delta | 95% CI |
|---|---:|---:|---:|---:|
| Course ST raw | +0.86 pp | [+0.24, +1.47] pp | +6.50 pp | [-0.54, +14.90] pp |
| Motor replacement | +1.52 pp | [+0.40, +2.77] pp | +1.07 pp | [-8.75, +10.99] pp |
| Recent form | +0.10 pp | [-0.31, +0.53] pp | +3.50 pp | [-2.86, +10.21] pp |

The hit-rate interval is positive for course ST raw and motor replacement in this bootstrap. All ROI intervals include zero. These are exploratory intervals across only 24 date clusters and do not adjust for testing multiple shadow candidates.

## Temporal stability diagnostic

Cutoff: 2026-12-16. Early = dates before cutoff; late = cutoff date onward.

| Candidate | Segment | Races | Hit delta | Hit-rate delta | ROI delta |
|---|---|---:|---:|---:|---:|
| Course ST raw | Early | 1,859 | +14 | +0.75 pp | +9.79 pp |
| Course ST raw | Late | 1,854 | +18 | +0.97 pp | +3.20 pp |
| Motor replacement | Early | 1,791 | +15 | +0.84 pp | +2.15 pp |
| Motor replacement | Late | 1,305 | +32 | +2.45 pp | -0.41 pp |
| Recent form | Early | 1,802 | +6 | +0.33 pp | +6.83 pp |
| Recent form | Late | 1,305 | -3 | -0.23 pp | -1.09 pp |

Course ST raw showed a positive hit-rate delta in both temporal segments, with a smaller but still positive ROI delta late. Motor replacement also improved hit rate in both segments, but its late-segment ROI delta turned slightly negative. Recent form did not retain a positive hit-rate delta in the late segment.

## Interpretation and decisions

1. **Course ST raw — retain as a priority research candidate, not for adoption.** It has the strongest balance of hit-rate and return point estimates among these three existing shadows, and the hit-rate improvement persists in both temporal segments. However, its ROI confidence interval includes zero and the overall ROI remains 69.34%. Important scope distinction: this is the existing `course_st_live_shadow.py` candidate, whose missing course handling includes lane fallback. It is NOT the strict no-fallback or timestamp-gated preview-course policy from Batches 284–290. Do not transfer these results to those stricter variants.
2. **Motor replacement — continue shadow validation with hit-rate as its main hypothesis.** It has the largest hit-rate improvement (+1.52 pp) and a positive bootstrap interval, but only +1.07 pp ROI point improvement; the late-period ROI delta is -0.41 pp. No profitability evidence yet.
3. **Recent form — deprioritize as a standalone ticket-selection adjustment for now.** The hit-rate gain is tiny, the bootstrap interval includes zero, and the late segment is negative on both hit rate and ROI.

## Next test

Continue collecting pre-deadline frozen prospective rows for the course-ST and motor-replacement candidates. Keep strict no-fallback course-ST shadow separate from the existing lane-fallback course-ST shadow. Before any adoption discussion, require:
- same-race paired baseline/candidate evaluation;
- a predeclared minimum sample and date-cluster uncertainty interval;
- chronological confirmation on newly observed dates;
- hit rate and ROI both reported, with no profitability claim unless ROI evidence supports it;
- explicit check that any candidate is not merely shifting wins from main to backup or vice versa.

No production changes are authorized by this report.


## Main vs backup split

A supplementary check decomposed the six-ticket result into the three main tickets and three backup tickets, using the same settled paired race cohorts.

| Candidate | Ticket group | Baseline hits / rate | Candidate hits / rate | Baseline ROI | Candidate ROI |
|---|---|---:|---:|---:|---:|
| Course ST raw | Main 3 | 325 / 8.75% | 356 / 9.59% | 57.92% | 66.54% |
| Course ST raw | Backup 3 | 275 / 7.41% | 276 / 7.43% | 67.76% | 72.13% |
| Motor replacement | Main 3 | 265 / 8.56% | 311 / 10.05% | 59.42% | 61.46% |
| Motor replacement | Backup 3 | 233 / 7.53% | 234 / 7.56% | 67.73% | 67.84% |

The six-ticket hit gains are concentrated almost entirely in the main-three group for both candidates. Backup hit rates are essentially unchanged. This argues against the apparent six-ticket improvement being merely a transfer of hits from backup to main; rather, the candidate mainly changes the main ticket set. It does not establish profitability, and the same ROI/uncertainty caveats still apply.
