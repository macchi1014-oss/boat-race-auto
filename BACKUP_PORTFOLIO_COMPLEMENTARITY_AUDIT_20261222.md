# Backup Portfolio Complementarity Audit (2026-12-22)

## Scope
Research-only audit of `data/second_gen_axis_condition_grid.csv` on branch `research/multi-team-pilot`.
Selected row set: `base_plus_hier_t5_combined`, 2,071 paired races, dates 2026-11-25 through 2026-12-21.
The three main tickets are common across backup policies. Each portfolio retains 3 main + 3 backup tickets (6 unique tickets total), hypothetical ¥100 per ticket (¥600/race).
Temporal split: train 1,607 races through 2026-12-12; holdout 464 races from 2026-12-13 onward.
No production files or live prediction logic changed.

## Full six-ticket strategy comparison
| Strategy | Hits | Hit rate | Return | ROI |
|---|---:|---:|---:|---:|
| Existing baseline | 448 | 21.63% | ¥903,980 | 72.75% |
| fixed_2_axes | 487 | 23.52% | ¥849,320 | 68.35% |
| conc3_to3_else2 | 484 | 23.37% | ¥866,080 | 69.70% |
| fixed_3_axes | 449 | 21.68% | ¥853,900 | 68.72% |

All policies remain below 100% ROI. The higher hit-rate alternatives do not improve total return in the full sample.

## Ticket-level complementarity
Against baseline, `conc3_to3_else2` has 100 candidate-only hits and 64 baseline-only hits over the full 2,071 races. Candidate-only payouts total ¥195,440; baseline-only payouts total ¥233,340. Thus the candidate adds coverage but misses more valuable baseline outcomes in aggregate.
For `fixed_2_axes`, candidate-only hits = 91, baseline-only hits = 52; candidate-only payouts = ¥163,260 vs baseline-only payouts = ¥217,920.
This confirms genuine ticket-level complementarity, but not a profitable replacement.

## Mixed backup allocation experiment
Keep the common 3 main tickets. Allocate k of the 3 backup slots to the candidate policy's ranked tickets and the remaining slots to baseline's ranked tickets, deduplicating and filling from the two lists. k=0 is baseline; k=3 is the full candidate. This is a retrospective portfolio simulation, not a forward-tested policy.

### conc3_to3_else2 mix
| Candidate backup slots | Train hit rate / ROI | Holdout hit rate / ROI | Holdout vs baseline |
|---:|---:|---:|---:|
| 0 | 22.96% / 79.00% | 17.03% / 51.11% | baseline |
| 1 | 24.14% / 79.10% | 18.32% / 47.73% | +6 hits, -3.38pp ROI |
| 2 | 24.08% / 74.69% | 17.89% / 50.65% | +4 hits, -0.46pp ROI |
| 3 | 24.64% / 74.70% | 18.97% / 52.38% | +9 hits, +1.27pp ROI |

The k=1 result looked almost neutral on train but lost ROI on holdout. The k=3 result reverses direction between train and holdout (train -4.30pp ROI, holdout +1.27pp). This is unstable and not sufficient for adoption.

### fixed_2_axes mix
| Candidate backup slots | Train hit rate / ROI | Holdout hit rate / ROI |
|---:|---:|---:|
| 0 | 22.96% / 79.00% | 17.03% / 51.11% |
| 1 | 24.08% / 79.27% | 17.89% / 46.95% |
| 2 | 24.27% / 73.56% | 17.89% / 48.55% |
| 3 | 24.83% / 73.57% | 18.97% / 50.28% |

No fixed allocation gives a stable hit-rate/ROI improvement across both periods.

## Concentration-bucket diagnostic
For `conc3_to3_else2`, candidate-only backup allocation behaved differently by main-ticket axis concentration:
- Train, concentration 2 (n=871): baseline ROI 86.08%; candidate all-three ROI 74.34%.
- Train, concentration 3 (n=736): baseline ROI 70.62%; candidate all-three ROI 75.12%.
- Holdout, concentration 2 (n=254): baseline ROI 51.79%; candidate all-three ROI 55.05%.
- Holdout, concentration 3 (n=210): baseline ROI 50.29%; candidate all-three ROI 49.15%.

The sign changes across periods and buckets. These subsets are diagnostic, not proof of a causal rule; do not tune a new policy from these small cells.

## Decision
**HOLD / NO ADOPTION.** The candidate backup sets do catch outcomes missed by baseline, but the missed baseline outcomes carry more return overall, and fixed mixtures do not generalize consistently. Keep baseline live logic unchanged. Next experiment should test a *conditional* backup blend using only pre-race information, with the condition frozen on the training period and evaluated on a genuinely later untouched period. Require a larger forward sample and payout-concentration / drawdown checks before considering any production change.
