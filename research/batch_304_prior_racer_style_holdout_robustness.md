# Batch 304 — Prior-racer-style chronological holdout robustness

Date: 2026-12-28
Branch: research/multi-team-pilot
Scope: research-only. No production prediction code or ticket selection changed.

## Frozen evaluation setup
Reviewed `second_gen_prior_racer_style_validation.py`, `second_gen_prior_racer_style_forward_validation.py`, and the generated CSV/JSON.
- Feature history is restricted to calendar dates strictly earlier than the target race.
- Target course is taken from the pre-deadline snapshot, with entry number as fallback.
- The profile weight is selected using train dates only (2026-11-25 through 2026-12-17); selected weight 0.5 is frozen for test dates 2026-12-18 through 2026-12-27.
- Test sample is 430 matched races. Baseline and candidate use the same race keys and six 100-yen ticket slots; baseline duplicate winning slots are counted as repeated payouts.
- Candidate tickets are six distinct ordered combinations.

## Test results
| Metric | Prior-style candidate | Baseline |
|---|---:|---:|
| Races | 430 | 430 |
| Hits | 98 | 80 |
| Hit rate | 22.79% | 18.60% |
| Return | ¥153,110 | ¥146,220 |
| ROI | 59.34% | 56.67% |
| Profit | -¥104,890 | -¥111,780 |

Paired hit outcomes:
- Candidate-only hits: 27 races.
- Baseline-only hits: 9 races.
- Both hit: 71 races.
- Neither hit: 323 races.
- Exact two-sided paired sign/McNemar test on discordant outcomes: p=0.00393 (exploratory; the holdout is only ten calendar dates).

The candidate hit more often on 7 of 10 test dates, lost on 1, and tied on 2.

## ROI robustness and instability
- ROI advantage is +2.67 percentage points, but both policies remain deeply negative.
- Removing the single largest winning payout from each policy leaves ROI 52.67% vs 49.86%; removing the top three winning payouts leaves 45.67% vs 40.90%. The candidate's relative advantage is not solely due to one exceptional payout.
- However, daily paired return differences are volatile: 2026-12-24 contributes +¥23,470, while 2026-12-23 contributes -¥17,100 and 2026-12-27 contributes -¥5,920.
- A simple 50,000-resample calendar-day block bootstrap gives a 95% interval of approximately +1.34 to +7.67 percentage points for hit-rate difference, but -19.37 to +27.57 points for ROI difference. With only ten day clusters, this interval is rough and should not be treated as definitive.

## Adjacent feature decision
The separate course-direction profile audit remains negative: 2,912 races, winner rank-1 rate 27.47% vs 27.85% baseline; top-three ranked racer finish rate 61.74% vs 61.90%. Do not combine it into the prior-style candidate.

## Decision
**PROMISING FOR FURTHER TESTING — NOT ADOPTABLE.**
The prior-racer-style signal has a meaningful paired hit-rate lift on this short chronological holdout, and the gain is not explained by only the largest payout. Yet ROI remains below 100%, daily returns are volatile, and the holdout covers only ten dates. Keep weight 0.5 frozen; do not tune against these test dates. Continue prospective capture and require a longer untouched holdout (at least 20 calendar dates) with refund-adjusted ROI before any adoption decision. Production remains unchanged.
