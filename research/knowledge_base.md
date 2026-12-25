# Boat Race Research Knowledge Base

Research-only notes. These findings are hypotheses and reference material, not production prediction rules. Do not change production logic or tickets from this file without separate validation and approval.

Last updated: 2026-12-25

## Batch 001 — Start reproducibility, venue conditions, official data

### 1. Exhibition ST is not a reliable direct substitute for race ST
- Source: https://boat-ai-lab.com/research/exhibition-start-vs-race-start/
- Reported sample: 2022–2025, about 331k–333k boats/year.
- Reported exhibition ST vs race ST correlations: 0.043–0.048 by year; excluding F/late starts, 0.067–0.073.
- Reported exhibition-entry vs actual-entry agreement: 94.3–94.9%.
- Interpretation: entry reproducibility and start-timing reproducibility are different. Do not simply rank race ST by exhibition ST.
- Hypotheses to test:
  1. Keep each racer's historical race ST distribution separate from today's exhibition ST.
  2. Estimate racer-specific exhibition-to-race ST relationship only with adequate sample size and out-of-time validation.
  3. Distinguish exhibition responsiveness from race-ST stability; they are different traits.
- Evidence grade: B/C (independent secondary analysis; method described, but verify raw-data reproduction before adoption).
- Status: research only; not adopted.

### 2. Racer-specific exhibition responsiveness and race-ST stability are distinct
- Source: https://boatracedata.com/research/racer-start-types
- Reported analysis: 1,189 racers with 500+ exhibition/race ST pairs; median racer-level correlation reported as 0.026.
- The article separates racers whose race ST responds somewhat to exhibition ST from racers whose race ST is consistently stable.
- Interpretation: a single “start ability” score may conflate at least two different characteristics.
- Hypotheses to test: create separate features for (a) exhibition-to-race responsiveness and (b) race-ST dispersion/consistency; shrink noisy racer estimates toward population/venue priors.
- Evidence grade: C (secondary analysis; verify sample windows and reproduce).
- Status: research only; not adopted.

### 3. Venue conditions need venue-specific interaction terms
Official venue explanations provide candidate mechanisms:
- Toda: https://www.boatrace-toda.jp/data/suimen_guide.html
  - Narrow course/water geometry and wind direction are described as relevant to inside-course performance and turn space.
- Marugame: https://www.marugameboat.jp/01suimen/01suimen.htm
  - Tide/current direction is described as affecting start timing and water conditions.
- Tokuyama: https://www.boatrace-tokuyama.jp/sp/index.php?page=datafile-suimen
  - Generally sheltered/steady conditions; rising tide combined with stronger wind is described as creating roughness and more opportunities for 2/3-course sashi.
- Wakamatsu: https://www.wmb.jp/modules/datafile/?page=index_suimen
  - Tide phase and season/wind are described as changing the balance between inside and outside attacks.
- Karatsu: https://www.boatrace-karatsu.jp/modules/datafile/?page=index_suimen
  - Morning-to-afternoon wind changes are described; also notes pit position changed in Dec 2025, so historical comparisons should account for the course-layout change.
- Interpretation: avoid one nationwide wind adjustment. Candidate features include venue × wind direction/speed, venue × tide phase, time-of-day × wind, and structural changes to the venue.
- Evidence grade: A for venue-published descriptions; causal/predictive strength remains unproven.
- Status: hypothesis only; validate with official race records and date/time-aligned weather/tide data.

### 4. Official data is a reproducible long-term foundation
- Official downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official data index: https://boatrace.jp/owpc/pc/extra/data/index.html
- The official site provides racer half-year/term records (2002 onward), nationwide race results, and program/entry data.
- BoatAi DB data-method page: https://boatrace-db.jp/about/data/
  - Describes its use of official race-result, program, and racer-term downloads.
  - Race results include finish, decision method, start timing, exhibition time, race time, payout, popularity, and weather; program data includes racer class/branch, national/local rates, motor/boat numbers and rates, and current-series results; term stats include course-entry counts, place rates, and average ST.
- Interpretation: use official downloads as a reproducible baseline and secondary databases as convenience/derived-feature sources. Record extraction timestamp and field availability to prevent look-ahead leakage.
- Evidence grade: A (official data catalog and documented source methodology).
- Status: source inventory; not a model change.


## Batch 002 — Motor maintenance, parts changes, and hidden start distributions

### 1. Parts changes are a confounded signal, not a direct negative/positive feature
- Source: https://tb-yosou.jp/news/column/83
- Reported sample: 18,404 races with a parts change vs 312,220 without; reported win rate 14.7% vs 16.7%.
- The article reports some variation by part type, with piston-ring changes performing better than several major engine-part changes in its sample.
- Critical caveat: parts are changed because an engine may already have a problem, so the comparison is confounded by indication. The lower win rate does not prove that the change caused worse performance. Conversely, an improvement after the change does not prove causality.
- Research hypotheses:
  1. Treat part type and number of parts changed separately, not just a binary flag.
  2. Compare the same motor before/after maintenance while controlling for racer, venue, course, opponent strength, weather, and race number.
  3. Measure post-change exhibition and race performance relative to the motor's own prior baseline and venue/field baseline.
  4. Separate scheduled/precautionary maintenance from damage-related repair where the data allows.
- Evidence grade: C (secondary aggregate analysis; underlying data and confounding controls need verification).
- Status: research only; no blanket downgrade rule.

### 2. Official venue maintenance logs can expose motor history beyond current motor win rate
- Source: https://www.boatrace-toda.jp/data/motor_mente.html
- The Toda official site publishes intermediate motor maintenance with maintenance date, motor number, first-use date, and parts/maintenance details.
- Research use: build a dated motor timeline and align each maintenance event to later starts; distinguish pre-event and post-event observations.
- Limitation: this is venue-specific and should not be assumed to exist in a consistent machine-readable form for all 24 venues.
- Evidence grade: A for the published Toda record; predictive effect untested.
- Status: source inventory; not a model change.

### 3. Boat Race Biyori exposes useful distributions, not just averages
- Source: https://www.kyoteibiyori.com/vup/
- Feature notes include ST distribution in 0.05-second bins and ST-order distributions, plus parts-change history and racer recent-start details.
- Research hypotheses:
  1. Compare mean ST with median, spread, fast-start frequency, and top-ST frequency.
  2. Test whether a racer with ordinary mean ST but a heavier fast-start tail creates more early-race disruption.
  3. Estimate these distributions separately by actual entry course and recent time window.
- Evidence grade: A for feature existence as described by the service; predictive value untested.
- Status: research only.

### 4. Parts-change records need post-change confirmation
- Sources: https://www.heiwajima.gr.jp/sp/h_jump/help.htm ; https://www1.heiwajima.gr.jp/help/help.htm
- Heiwajima's official help describes the parts-change field and the displayed current-series ST and body/adjustment information.
- Research hypothesis: a parts-change event should be treated as a reason to re-evaluate the motor using subsequent exhibition/series evidence, not as an automatic inclusion or exclusion.
- Evidence grade: A for field definitions; outcome relationship untested.
- Status: research only.

### 5. Motor performance is racer- and context-dependent
- Source: https://kyotei-mania.com/motor-analysis
- The article notes that motor win rate is partly affected by the racer using it, and that a motor's compatibility with one racer may not transfer to another.
- Research hypotheses:
  1. Separate motor historical performance from racer-specific interaction.
  2. Use motor performance adjusted for racer strength and course/venue context.
  3. Shrink estimates for newly introduced motors with few starts.
- Evidence grade: C (educational secondary source; the statistical claim needs independent testing).
- Status: research only.

### Batch 002 validation warning
Parts-change associations are especially vulnerable to reverse causality: poor performance or damage can trigger maintenance. Do not interpret raw before/after differences or pooled win-rate differences as causal effects. Use event-aligned comparisons, controls, and chronological holdouts.


## Batch 003 — First-turn attack paths, inside-lane failure, and 2nd/3rd retention

### 1. When lane 1 loses, the winner's course and method are strongly linked to whether lane 1 survives for 2nd
- Source: https://boatec.jp/analysis/inside-loss
- Reported scope: all 24 venues, 2018-01 through 2026-12-23; denominator is races where actual entry course 1 did not win.
- Reported examples:
  - 2-course sashi: 20.2% of lane-1-loss races; lane 1 averaged 2.68th and finished 2nd in 62.8%.
  - 3-course makuri: 11.1%; lane 1 averaged 3.85th and finished 4th or worse in 56.5%.
  - 3-course makuri-sashi: 10.3%; lane 1 averaged 2.83th and finished 2nd in 62.3%.
  - 2-course makuri: 8.2%; lane 1 averaged 4.37th and finished 4th or worse in 72.4%.
- Interpretation: “lane 1 loses” is not one scenario. The attack route may imply very different survival probability for the inside boat, and therefore different 2nd/3rd ticket structures.
- Hypotheses:
  1. Condition 2nd/3rd probabilities on the predicted winning course + decision method, not only the winner.
  2. Separate inside boat's retention chance for sashi vs makuri vs makuri-sashi scenarios.
  3. Check whether the pattern remains after venue, actual entry, class, wind, and season stratification.
- Evidence grade: B (large secondary aggregation with clear denominator and period; reproduce against official results before use).
- Status: research only; not adopted.

### 2. Player-specific win/loss style can be queried by venue, actual course, method, and period
- Source: https://boatrace-search.com/search/
- The service supports searching racers by venue, period, actual entry course, and selected winning or losing decision methods.
- Research use: derive racer-level attack profile and vulnerability profile separately. A racer who often wins by 3-course makuri is not necessarily equally likely to win by 3-course makuri-sashi.
- Hypotheses:
  1. Build separate player features for winning method frequencies and losing method frequencies.
  2. Normalize against course/venue baseline and shrink low-sample estimates.
  3. Test whether a racer's style transfers to a different venue or only appears in familiar venues.
- Evidence grade: A for feature availability; predictive value untested.
- Status: source inventory; no model change.

### 3. Course-level winning methods are conditional distributions, not all-race probabilities
- Sources:
  - https://kyoteidb.com/guide/kimarite-course
  - https://1markboat.jp/guide/course/
- These explain the distinction between (a) the share of winning methods among wins from a given course and (b) the probability of that course/method winning across all races.
- Example reported 2025 course-conditioned distributions from KyoteiDB: 2-course winners mostly sashi (61.4%); 3-course winners mostly makuri (40.3%) and makuri-sashi (37.1%); 4-course winners mostly makuri (47.4%); 5-course winners mostly makuri-sashi (60.3%).
- Critical caution: these percentages are conditional on that course already winning. They must not be used as unconditional race probabilities.
- Research use: use as priors for attack-method selection after estimating each course's win probability, then condition on player-specific style and race context.
- Evidence grade: B/C (secondary sources with stated samples/periods; verify definitions and denominators).
- Status: research only.

### 4. Time-of-day differences are a candidate interaction, not a nationwide rule
- Source: https://boatrace-search.com/zenkoku/
- Reported last-year summary: 56,356 races; 1-course win rate by schedule category ranged from 54.2% (day) to 57.7% (night), with morning 56.3% and midnight 57.4%.
- Reported payout indicators also vary slightly by schedule category.
- Caveat: time category is confounded with which venues operate in that schedule, seasonal calendar, and race-program composition. Do not interpret as a causal night/day effect.
- Hypotheses: compare within the same venue and season; control for race number, class, day-of-meeting, wind and tide.
- Evidence grade: C (secondary aggregate; composition confounding likely).
- Status: exploratory only.

### 5. Attack method can be used to build scenario-conditioned 2nd/3rd candidate pools
Proposed scenario logic for testing, not a rule:
- 2-course sashi scenario: evaluate the 1-course boat's survival as a strong 2nd-place candidate; then compare the 3/4/5-course boats for 3rd.
- 3-course makuri scenario: evaluate whether the 2-course boat is blocked/displaced and whether 4/5-course boats gain a route; do not automatically retain lane 1.
- 3-course makuri-sashi scenario: evaluate the 1-course boat's ability to remain 2nd separately from full makuri.
- 2-course makuri scenario: evaluate the 1-course boat's collapse risk and outer-lane follow-through.
- All scenario candidate rankings must use pre-race features only and be validated with chronological holdouts.

### Batch 003 validation warnings
- Do not confuse the denominator “among lane-1 losses” with “among all races.”
- Do not confuse the distribution of methods conditional on a course winning with that course's overall win probability.
- Actual entry course, not lane number, is required for these comparisons.
- Race result labels are post-race outcomes; they may be used as training targets, never as pre-race inputs.


## Batch 004 — Pairwise racer effects, attack-follow-through, and entry prediction

### 1. Raw head-to-head records mostly reflect strength and lane order
- Source: https://boatman-a.com/lab/h2h
- Reported sample: 663,142 adjacent-course pair appearances from 2023-10-01 to 2026-09-30; 113,217 cases (17.1%) had at least five prior meetings for the same pair.
- The article reports that inner-lane racer beats the adjacent outer racer 74.1% in lanes 1-2 and 53.4–58.1% for pairs 2-3 through 4-5. Joint poor finishes (both 4th or worse) range from 6.2% for 1-2 to 28.3% for 4-5.
- After adjusting expected pair outcome for both racers' national win-rate bands and lane pairing, a prior 20–30 percentage-point excess win rate predicted only 54.2% next-time success vs 52.7% expected (+1.5 points). Article estimates only 5.7% of apparent prior advantage remains as persistent pair-specific effect after strength and lane adjustment.
- Interpretation: raw pairwise head-to-head record should not be a strong direct feature. Most signal is strength and lane order.
- Hypotheses:
  1. If pair interactions are tested, estimate residual pair effect after course and individual ability adjustment.
  2. Strongly shrink pair effects toward zero; most pairs have few observations.
  3. Use only historical meetings available before the target race.
- Evidence grade: B/C (large independently compiled dataset and transparent denominator; reproduce with official results before use).
- Status: research only; likely low weight unless validated.

### 2. Race-level racer interaction patterns can be used as a candidate discovery tool
- Source: https://boatrace-search.com/about/
- Service describes search for racers whose course-specific win/lose methods overlap in the same race, e.g. an inside racer who is vulnerable to a particular attack and an outside racer who often uses that attack.
- Research use: candidate generator for “weakness meets attack strength” scenarios.
- Caveat: matching profiles is not itself proof that the attack will succeed; require course, ST, motor, venue and current form context.
- Evidence grade: A for feature availability; predictive value untested.
- Status: research only.

### 3. The attack method of the winner changes the likely runner-up
- Source: https://hitsuzi-boatrace.com/race-trick-win-tendency/
- Reported period: 2014-04-01 to 2022-12-31, all venues; races with entry changes excluded.
- Example among 2-course sashi winners: 1-course boat finished 2nd in 60% of 3,589 races.
- Among 3-course sashi winners: 2-course boat was 2nd in 36% of 563 races, ahead of 1-course boat at 23%.
- Among 4-course sashi winners: 1-course boat was 2nd in 37% of 723 races.
- Interpretation: post-attack finishing order is not symmetric; the boat displaced/covered by a specific move can become the next best candidate. This suggests scenario-conditioned ordering for 2nd/3rd.
- Caveats: older sample; small samples for some winning courses/methods; excludes entry changes; definitions and results should be reproduced.
- Evidence grade: C (secondary historical analysis).
- Status: hypothesis only.

### 4. Actual entry-course prediction is a separate modeling problem
- Source: https://boat-advisor.com/soft/manual/data_keyword.htm
- Describes a venue-specific “entry index” based on historical relationship between racer lane-entry tendencies and actual course, with index differences between adjacent racers used as confidence in predicted course.
- Interpretation: a single hard predicted course can hide uncertainty. Model entry as a distribution or scenario set, not just one course label.
- Hypotheses:
  1. Predict probability of each racer occupying each actual entry course.
  2. Use gaps between adjacent entry tendencies as an uncertainty indicator.
  3. Recalculate race-flow scenarios across plausible entry patterns, especially with fronting racers.
- Evidence grade: C (software methodology description; independent predictive validation needed).
- Status: research only.

### Batch 004 validation warnings
- Do not encode raw head-to-head counts without adjustment for individual ability, lane pairing, and meeting frequency.
- Pairwise effects should be heavily shrunk due sparse data and multiple-comparison risk.
- The runner-up statistics are conditional on a specific winner/course/method and historical sample; do not treat them as unconditional 2nd-place probabilities.
- Entry index and predicted entry are pre-race estimates; actual entry is only known after start exhibition and must not leak into earlier prediction snapshots.

## Batch 005 — Recent form, class lag, and series-level incentives

### 1. Separate the class label from current ability
- Sources:
  - https://kyoteidb.com/data
  - https://zenailab.jp/kyotei-racer-data/
  - https://kyotei-japan.com/kyubetsu.html
- The class applied to a racer is based on a past review period and is then used in the following half-year period; it is not a real-time ability rating.
- KyoteiDB documents that official term records contain class, starts, wins, win rate, quinella rate, average ST, finals appearances and wins. Its term data is separated from its own rolling/annual aggregates.
- A recent independent analysis reports that displayed national win rate can change during a month and often differs from the closed-term value; class and rolling current form therefore represent different time windows.
- A large current-class aggregation (75,040 races, 2025-08-13 to 2026-12-23) reports course-1 win rate 71.3% for A1 vs 39.8% for B1. Important limitation: the analysis assigns the current class retrospectively to the full period, so class-transition dates are not represented historically and the measured class gap may be understated or distorted.
- Interpretation: class is a useful prior for baseline ability, but should not override recent performance. Keep separate fields for (a) class at race date, (b) official term performance, and (c) rolling recent performance.
- Evidence grade: A for official term-data definitions; B/C for secondary aggregations and interpretation.
- Status: research only; no class-based production weight change.

### 2. Do not average term win rates as if they were equivalent observations
- Source: https://kyoteidb.com/data
- KyoteiDB notes that its annual/all-time win rate is calculated from race-level points and starts, not by simply averaging half-year term win rates.
- Interpretation: when constructing a long-term racer baseline, aggregate the underlying starts/points (or use a correctly weighted estimate); an unweighted mean of term percentages can overweight short or low-volume terms.
- Hypothesis: calculate long-term baseline from race-level observations with time decay, and retain term-level statistics as separate features to capture development or decline.
- Evidence grade: A for the documented calculation distinction; predictive gain untested.
- Status: research only.

### 3. Class-transition windows need explicit time alignment
- Sources:
  - https://kyoteidb.com/guide/class-border
  - https://boatrace-db.jp/trank/racer/
- Class review uses a defined past performance window, while the new class becomes effective later. The 2026 second-half border analysis explicitly distinguishes the review period (2025-11-01 to 2026-04-30) from the applied class period.
- Interpretation: a racer who has just moved up or down may have a current ability profile that differs from the class label's underlying historical sample. The transition itself is not automatically a positive or negative signal; it is a timestamped context feature.
- Hypotheses:
  1. Store class-at-race-date and the previous class separately.
  2. Add “days since class transition” and recent rolling performance relative to the new class cohort.
  3. Test whether newly promoted racers outperform/underperform class peers only after controlling for current rolling form, opponent strength, course and sample size.
- Evidence grade: A for the official time-window concept; predictive effect untested.
- Status: research only.

### 4. End-of-term “勝負駆け” is a plausible motivation/context feature, not a guaranteed effort boost
- Source: https://kyoteidb.com/guide/class-border
- The review period ends on April 30 and October 31; the source describes the final part of April/October as a period when racers may be trying to secure promotion or retain class.
- Interpretation: class-border proximity may affect strategic context, but “needs points” does not prove higher effort or better performance. It may also increase risk-taking, and the direction can vary by racer and race situation.
- Hypotheses:
  1. Calculate each racer's estimated distance to the relevant class threshold using only information available at that date.
  2. Compare near-border racers with matched controls in the same venue, class, course, series day and opponent-strength band.
  3. Measure not only win rate but also F/late-start rate, disqualification, finish variance and decision-method mix.
  4. Treat the signal as uncertain and avoid hard-coded “勝負駆け補正” until out-of-time validation.
- Evidence grade: B for the timing/mechanism; C for any behavioral prediction.
- Status: research only; not adopted.

### 5. Series points and qualification pressure are not interchangeable with race-winning ability
- Sources:
  - https://boatrace-db.jp/guide/tokutenritsu/
  - https://kyoteidb.com/races/score
- Series score rate is calculated from race points, deductions and number of starts; qualification for semi-finals depends on the event's format and current standings. Some events have special point allocation, and F/late start or disqualification can affect eligibility separately from points.
- KyoteiDB reports historical semi-final cutline summaries across 15,622 meetings (1997 onward): median cutline 5.80 overall, 6.00 for SG; these are descriptive historical summaries, not universal thresholds.
- Interpretation: series standing can change the strategic incentives and future race assignments, but the score rate is partly a summary of results already observed. It should not be treated as a direct measure of hidden current speed or effort.
- Hypotheses:
  1. Use current series score/standing only as a context variable for remaining race strategy and qualification probability.
  2. Include event-specific scoring rules, deductions, and award exclusion; do not apply one universal cutoff.
  3. Test whether qualification pressure predicts changes in start aggressiveness, risk indicators, and finish distribution after controlling for racer ability and race assignment.
  4. Do not use final series rank or future race assignment in earlier race predictions.
- Evidence grade: A for scoring-rule documentation; B/C for predictive implications.
- Status: research only; not adopted.

### Batch 005 validation warnings
- Class is a lagged category; never backfill today's class into historical races.
- Use race-date snapshots of rolling stats. Do not let later starts alter an earlier prediction's “recent form”.
- Weight term/rolling rates by sample size or use hierarchical shrinkage; do not take a simple average of percentages from unequal samples.
- “勝負駆け” and qualification pressure are hypotheses about incentives, not evidence that a racer will perform better. Validate both positive and negative outcomes, including risk/variance.
- Series score and standings are post-start accumulated outcomes; use only the standings known at the prediction timestamp.
- Keep every feature research-only until chronological holdout testing shows a robust improvement over the current baseline.

## Batch 006 — Form persistence, momentum, and recovery signals

### 1. Recent form has a measurable association, but raw “momentum” is overstated
- Source: https://kyotei.yosoiq.com/series
- Reported scope: 163,054 races across 3,782 series, 2021-01-03 to 2026-09-24; average 5.56 starts per racer per series.
- Raw next-race comparison by previous finish in the same series: after a previous 1st, next-race win rate 18.9% and top-3 rate 56.4%; after previous 4th or worse, next-race win rate 14.3% and top-3 rate 44.5%.
- The analysis reports that the apparent 15.0-point difference in next-race win rate by series performance falls to 3.4 points after matching/adjusting for racer ability. National top-2 rate alone accounts for a 25.3-point difference in the raw groups.
- Interpretation: there may be a small residual series-form signal, but most of the raw “hot hand” gap reflects underlying ability and race composition.
- Hypotheses:
  1. Include same-series performance only as a small, time-decayed adjustment after baseline ability, lane, opponent and series-day context.
  2. Compare current series performance with the racer's expected performance for the actual course/opponent strength, not raw finish position alone.
  3. Test whether residual form improves calibrated 1st/2nd/3rd probabilities and the six-ticket hit rate in chronological holdouts.
- Evidence grade: B/C (large secondary analysis with explicit sample and adjusted effect; methods and raw data should be independently reproduced).
- Status: research only; no momentum bonus adopted.

### 2. Three-month vs prior-six-month form change is a useful screening signal, not a standalone prediction
- Sources:
  - https://kyoteidb.com/racer/rank/recent/up
  - https://kyoteidb.com/racer/rank/recent/down
- The database compares each racer's last three months with the preceding six months, and requires at least 15 starts in the recent period and 30 in the prior period for its ±1.00-point change rankings.
- The displayed win rate is calculated from race-level finish points and grade/final bonuses, divided by starts; it is not simply the arithmetic mean of published term percentages.
- Interpretation: this is a practical way to flag possible improvement or decline. But a 15-start recent sample can still be noisy, and different race assignments/opponent strength can create apparent changes.
- Hypotheses:
  1. Use multiple windows (e.g. last 10 starts, 30 starts, 90 days, prior 6 months) rather than one fixed cutoff.
  2. Adjust recent results for actual course, venue, class/grade, opponent strength and race assignment.
  3. Shrink small-sample changes toward the racer's longer-term baseline.
  4. Separate improvement in win rate from improvement in top-2/top-3 rate and from changes in ST/risk.
- Evidence grade: A for the documented calculation and published data source; predictive usefulness remains untested.
- Status: candidate feature; not adopted.

### 3. Form must be measured relative to expectation, not just raw results
- Source: https://kyotei.yosoiq.com/series
- The series analysis explicitly notes that previous winners are stronger racers on average and may have more favorable course assignments; ability matching reduces the apparent next-race effect substantially.
- Research proposal: compute a pre-race expected finish/probability from long-term racer ability, course, venue, motor, opponent field and known conditions; define residual performance as actual outcome minus expected outcome. Aggregate residuals over recent starts with time decay.
- This avoids confusing “a strong racer keeps winning” with “a racer is currently improving”.
- Potential sub-signals:
  - residual finish score over expected score;
  - residual ST rank / ST versus own course-specific baseline;
  - exhibition-to-race consistency relative to personal history;
  - repeated motor/exhibition improvement after maintenance;
  - dispersion/variance change, not only mean improvement.
- Evidence grade: B as a methodological direction supported by confounding analysis; specific feature performance untested.
- Status: proposed research design only.

### 4. “Recovery” should require repeated confirmation across independent signals
- Sources:
  - https://www.boat-ai.jp/winning-technique?tab=extime
  - https://www.boat-ai.jp/winning-technique?tab=losing
  - https://kyoteidb.com/racer/rank/recent/up
- Available secondary tools expose rolling national win-rate movement, racer-specific exhibition-ST vs race-ST deviation, and recent winning-method composition.
- Interpretation: a one-race improvement can be noise. A more credible recovery hypothesis would require several pre-race-observable signals to improve together, such as:
  1. rolling performance residual rising across multiple starts;
  2. race-ST consistency or ST rank improving relative to the racer's own baseline;
  3. exhibition/motor indicators improving after a dated maintenance event;
  4. improvement appearing across more than one course or against comparable opponents.
- Caveat: these sources document tools/metrics, not proof that combining them predicts future wins. Treat this as a validation hypothesis, not a ready-made recovery score.
- Evidence grade: A for feature availability; C for the proposed combined predictive interpretation.
- Status: research only.

### Batch 006 validation warnings
- Do not use raw previous finish as a momentum bonus; control for racer ability, course, race assignment and opponent strength.
- Avoid overlapping-window leakage: every rolling feature must be computed strictly from races before the prediction timestamp.
- Record both sample count and effective sample size; shrink estimates with sparse recent starts.
- Separate mean improvement from increased variance/risk. A racer can become more aggressive without becoming more reliable.
- Test whether the feature improves the exact six-ticket output (3 main + 3 backup), not just a generic win-rate metric.
- Report main/backup hit rates, total hit rate, ROI/profit, calibration and high-payout contribution separately.
- Keep all features research-only until chronological holdout validation demonstrates a robust benefit.

## Batch 007 — F-holding, accident risk, and post-F recovery

### 1. F-holding is associated with slower starts, including within the same racer
- Sources:
  - https://note.com/suimenka_data/n/n21f388a19e12
  - https://boatracedata.com/research/flying-start-timing
- Same-racer comparison (2024-01 to 2026-09): 1,405 racers with at least 10 starts in both F-holding and non-F-holding states; mean race ST was reported about 0.020 seconds slower while carrying an F, with 93.9% of racers slower in the F state.
- A separate analysis reports 1,521 racers; 1,435 (94%) had slower ST while carrying an F. It also reports mean ST 0.161 for F0, 0.175 for F1, and 0.214 for F2+; F rate declines while late-start (L) rate rises.
- Interpretation: F-holding status is a plausible behavioral/context feature for race-ST distribution, not merely a proxy for baseline racer ability.
- Caveats: secondary analyses; verify whether exclusions, event timing, course mix and start validity definitions are comparable. F2+ has a much smaller sample and should be heavily shrunk.
- Hypotheses:
  1. Add F count known before the race and time since the most recent F as separate features.
  2. Estimate racer-specific ST shift under F-holding, with shrinkage toward the population mean.
  3. Model both mean ST shift and tail/variance changes; do not only add a constant delay.
- Evidence grade: B/C (large samples and same-racer comparisons, but independent raw-data reproduction needed).
- Status: research only; no production adjustment.

### 2. F effects may persist across several meetings and gradually recover
- Source: https://kyoteilog.com/kiji/i13/
- Reported scope: 156,275 races, 2,739 F-affected series, 2024-01-01 to 2026-10-23.
- The analysis reports course-adjusted ST relative to baseline: before the F series, racers were about 0.005–0.007 seconds faster than course average; during the F series ST moved slower; the first following series was slowest at about +0.016 seconds; by the sixth following series the difference was still about +0.005 seconds.
- Reported win rate was 16.6–17.1% in the three pre-F series, 12.4% in the F series, 14.1% in the first following series, and 15.0% by the sixth following series. F occurrence also fell after an F and gradually approached the no-F comparison.
- Interpretation: a single binary F flag may be too crude. The number of meetings since the F and the time since the F may matter; recovery appears gradual in this secondary dataset.
- Caveats: observational before/after pattern; F may coincide with changing race assignment, injury/condition, class, series strength or other factors. It does not reveal the racer's subjective intention.
- Hypotheses:
  1. Model F event recency by elapsed days and number of completed series since the event.
  2. Compare ST against course/venue baseline and own pre-F baseline.
  3. Test recovery separately for ST, top-3 rate and win rate; they need not recover at the same speed.
  4. Check whether the effect differs by F count, racer class, course and event type.
- Evidence grade: B/C (large longitudinal observational sample; causality not established).
- Status: research only.

### 3. F-holding can reduce winning probability, but the effect varies by course and sample
- Sources:
  - https://boat.wagamama-gourmet.com/articles/f-holder
  - https://kyotei-karte.com/flying-start-data/
  - https://kyoteizukan.com/terms/flying
- One 55,637-race analysis (2025-11-01 to 2026-10-31) reports F0 win rate 17.0% and mean ST 0.160, versus F1 win rate 14.9% and mean ST 0.176.
- Another secondary dataset reports F0 17.0% wins and 55.8% top-3, F1 14.8% and 53.0%, and F2+ 11.5% and 49.6%; F2+ sample only 1,230 starts.
- A separate five-year compilation reports F0 mean ST 0.1609 and win rate 17.25%; F1 0.1751 and 15.28%; F2+ 0.2167 and 10.63%, with F2+ representing only 0.60% of the completed-start sample.
- Interpretation: multiple secondary sources point in the same direction, but the effect size should not be copied directly into a prediction. Course, class, race type, field strength and the rarity of F2+ all matter.
- Status: research only; no blanket downgrade rule.

### 4. Accident rate is a different variable from F count and must be reconstructed carefully
- Source: https://boat-advisor.com/soft/manual/data_keyword.htm
- The source defines accident rate as accident points divided by starts and lists point values for F, L, racer-responsible disqualification, and other violations. It notes that point rules changed from the 2025-05-01 review period for second and subsequent F occurrences.
- It also warns that some violations (e.g. bad navigation/waiting-action violations) are not included in the displayed data, so its accident-rate figure may not be exact.
- Interpretation: F count, accident points, accident rate and time until a scheduled suspension are not interchangeable. Historical comparisons crossing rule changes need a structural-break indicator.
- Hypotheses:
  1. Store F/L counts, accident points, starts denominator, and estimated accident rate separately.
  2. Use the rules effective on the race date; do not apply the current point schedule retrospectively.
  3. Avoid treating a high accident rate as proof of weak ability; it can reflect risk-taking, sample size and event mix.
- Evidence grade: B for documented definitions/caveats; field completeness varies by provider.
- Status: data-quality requirement, not a model penalty.

### 5. Practical modeling design: separate start behavior, risk, and ability
- Proposed feature groups:
  - Ability: long-run and recent course-adjusted ST distributions, racer class/strength, and opponent field.
  - Start behavior: F count before race, time/series since F, racer-specific ST shift while carrying F, and ST dispersion.
  - Risk: F/L/DSQ rates with proper denominators and rule version; event-specific disqualification/suspension status.
  - Recovery: change from pre-F baseline over subsequent meetings, evaluated independently for ST and finishing outcomes.
- Proposed use in race-flow simulation:
  - Recompute likely slit order and early attack probabilities under F-adjusted ST distributions.
  - Do not mechanically lower the racer's finish rank; slower ST can change who attacks and who gets a route, while motor/turning ability may remain strong.
  - Evaluate impact on all six tickets (3 main + 3 backup), especially whether it improves second/third-place ordering and reduces false high-confidence picks.
- Evidence grade: design hypothesis.
- Status: research only; no production changes.

### Batch 007 validation warnings
- All F status and recency features must be captured as they were known before the target race.
- Exclude or separately model the race in which the F itself occurs; the F state is known only after that start.
- Do not confuse F-caused ST caution with an inherently slow-starting racer; prefer within-racer estimates and pre/post event comparisons.
- Control for course, venue, class, race number, event type, opponent strength, series day and calendar period.
- F2+ samples are sparse; use hierarchical shrinkage and wide uncertainty intervals.
- Use date-specific accident-point rules and preserve denominators; provider accident-rate fields may omit violations.
- Test chronological holdouts and report hit rate, ROI, profit, calibration, and main/backup outcomes separately. Research findings are not production rules.

## Batch 008 — Racer course specialization and performance outside the preferred course

### 1. Official racer data contains actual-course experience and outcomes
- Sources:
  - https://www.boatrace.jp/owpc/pc/data/racersearch/
  - https://boatrace-db.jp/about/data/
  - https://www.boatrace-karatsu.jp/uploads/pdf/syussou/20260623_02.pdf
- Official racer/term data and official program sheets expose course-entry counts, course-specific place rates and average ST. Official program sheets can also show recent six-month actual-course entries and venue-specific performance.
- BoatAi DB documents its source data as official race results, daily program sheets and twice-yearly racer term records; racer term data includes course entry counts, place rates and average ST.
- Interpretation: “艇番” and “実際の進入コース” must be separate. A racer in lane 5 who takes course 4 should be evaluated with their course-4 history, not lane-5 history.
- Evidence grade: A for official source/data availability.
- Status: data design requirement; not a production change.

### 2. Course-specialist effects need to be measured against the course baseline
- Sources:
  - https://kyoteidb.com/racer/4588/course
  - https://kyoteidb.com/stadium
- Racer course pages provide starts, finish counts, win/top-2/top-3 rates, mean ST and average start order by actual course. Venue pages provide the corresponding course-level venue baseline and allow stratification by wind, wave, night/day and final races.
- Interpretation: raw 1-course win rate or 5-course top-3 rate is not enough. A useful “specialist” measure is the racer's performance residual relative to the expected outcome for that course, venue and opponent context.
- Hypotheses:
  1. Estimate expected finish/probability by actual course × venue × field strength.
  2. Calculate racer-specific residuals for win, top-2, top-3, ST rank and finish points.
  3. Shrink residuals toward the relevant population baseline, with stronger shrinkage for low-start courses.
  4. Distinguish high win specialization from high place-retention specialization; a racer may be good at winning from course 3 but less reliable for 2nd/3rd from course 5.
- Evidence grade: A for availability of denominators and relevant baseline data; predictive value untested.
- Status: research only.

### 3. “Weak outside-course rate” can be a sample-size artifact
- Sources:
  - https://kyoteidb.com/racer/4588/course
  - https://kyoteidb.com/racer/3231/course
- Published lifetime examples show course exposure can differ substantially by lane/course: in one profile, course-6 starts (796) exceed course-1 starts (499), while another profile has only 117 course-6 starts against 1,520 course-1 starts. This illustrates that course-specific sample sizes can vary sharply between racers and across courses.
- Interpretation: low outside-course win rate may reflect both normal course difficulty and sparse exposure. Do not label a racer “bad at course 6” based on a small denominator or compare raw percentages across courses without course baselines.
- Hypotheses:
  1. Display sample count and uncertainty beside every course-specific rate.
  2. Use empirical-Bayes/hierarchical shrinkage by racer, course, venue and class.
  3. Require a minimum effective sample size before creating a specialist/weakness label.
  4. Compare like-for-like time windows and account for changing class/ability.
- Evidence grade: A for displayed counts; modeling proposal requires validation.
- Status: research only.

### 4. Recent course form should be compared with career/term baseline, not replace it
- Sources:
  - https://teilog.com/database/
  - https://boatec.jp/analysis/grade-course
  - https://aiboatrace.com/strategy/racer-course-records
- Current data services expose different windows: long-run course records, official term records, and recent windows such as 90 days with a minimum start count. Secondary course analyses also show that course performance differs substantially by class.
- Interpretation: a recent improvement in course 5 may be meaningful only if it exceeds the racer's historical course-5 expectation and the field/course baseline. But short windows can be noisy and class transition can alter the baseline.
- Hypotheses:
  1. Maintain lifetime/long-term, current-term and recent-90-day course profiles separately.
  2. Calculate a course-specific trend only when there are enough recent starts; otherwise fall back toward term and long-term estimates.
  3. Control for class, venue, race grade, opponent field, motor and actual entry.
  4. Test transfer: does improvement from one outside course generalize to adjacent courses, or is it narrowly course-specific?
- Evidence grade: B for data availability and known stratification; transfer effect untested.
- Status: research only.

### 5. Course specialization may reveal longshots, but only after entry scenarios are modeled
- Sources:
  - https://boatrace-db.jp/about/data/
  - https://kyoteidb.com/stadium
  - https://boatec.jp/analysis/grade-course
- Research proposal:
  1. Estimate actual-entry probabilities first, including fronting/entry-change scenarios.
  2. For each plausible actual course, retrieve the racer's course-specific ability and ST profile.
  3. Compare the racer's expected result in that course with the course/venue baseline and opponent strength.
  4. Identify positive residuals for 2nd/3rd retention as well as outright win upside.
  5. Aggregate scenario-conditioned ticket probabilities, weighting by entry probability.
- Important caution: a high course-specific rate does not make a good bet if the racer is unlikely to obtain that course, if the sample is sparse, or if the expected odds do not compensate for the probability.
- Evidence grade: design hypothesis.
- Status: research only; no ticket/model change.

### Batch 008 validation warnings
- Always distinguish lane/boat number from actual entry course.
- Keep numerator, denominator, date window and race-date class visible for every course statistic.
- Do not compare raw course percentages without controlling for the normal difficulty of each course and venue.
- Shrink small course samples; do not rank all six course rates equally when exposure differs.
- Do not use actual entry observed after the prediction timestamp as a pre-race input; use an entry probability distribution.
- Evaluate the effect on 1st/2nd/3rd probability and exact six-ticket hit rate, ROI/profit, calibration and longshot contribution in chronological holdouts.
- Research only; no production rule until independently validated.

## Batch 009 — Motor carryover, previous-user effects, and maintenance change points

1. A motor's historical win/quinella rate is not a pure motor-strength measure: it mixes motor condition with the skill, class, course assignments, opponents, venue conditions, and adjustment skill of each prior user. Estimate motor strength from race-level residuals after controlling for those factors; shrink small-sample estimates toward the venue/season baseline.
2. Keep three separate signals: (a) persistent motor baseline, (b) previous-user/adjustment realization in the immediately preceding one to three meets, and (c) current user's compatibility with the motor. Do not transfer the previous user's raw finish rate directly to the next racer.
3. Record each motor's prior user, class at the time, starts, course mix, race grade, exhibition metrics, and adjusted performance residuals. Compare the user's performance with the expected baseline for that user's own ability and course mix.
4. Treat parts replacement/major maintenance as a time-stamped change point. The official BOAT RACE guide identifies piston, piston ring, cylinder case, and crankshaft as core components; cylinder-case/crankshaft replacement is uncommon and may indicate substantial power trouble. Do not encode a universal positive or negative sign for any replacement.
5. Evaluate pre/post-maintenance changes using matched conditions where possible: exhibition time/footage, acceleration/turning/straight-line observations, ST distribution, and adjusted race residuals. Account for regression to the mean because maintenance is often triggered by poor performance (confounding by indication).
6. Public motor-history tools can expose prior users and meet-by-meet results; Biyori's documented history feature also adds the prior user's six-month pre-use performance, which helps separate motor effect from user effect. Venue sites may publish detailed motor evaluations and maintenance commentary, but treat subjective ratings as secondary evidence.
7. Suggested features: motor_baseline_residual; prior_user_adjusted_residual_1to3_meets; prior_user_sample_size; maintenance_type_and_age; post_maintenance_exhibition_delta; current_racer_motor_compatibility. Use time-available snapshots only; never use later maintenance/results in an earlier prediction.
8. Validation: compare baseline vs baseline+carryover vs baseline+maintenance features in chronological walk-forward splits; measure calibration, six-ticket hit rate, ROI, and profit separately. Require enough post-change starts and venue coverage; report uncertainty and retain research-only status until out-of-sample benefit is repeatable.

Sources:
- BOAT RACE official guide, core engine maintenance: https://www.boatrace.jp/owpc/pc/extra/enjoy/guide/level2/l2_03_01_05.html
- BOAT RACE official guide, parts-change information: https://www.boatrace.jp/owpc/pc/extra/enjoy/guide/level2/l2_01_04_01.html
- Boat Advisor, motor history and parts-change records: https://boat-advisor.com/soft/guide-motor.html
- Kyotei Biyori, prior motor user's pre-use six-month stats added to motor history: https://www.kyoteibiyori.com/vup/
- Heiwajima official motor evaluation and meet-level comments: https://www.heiwajima.gr.jp/01motor/motor_assessment02.htm
- Kyotei Mania, caution on racer/motor compatibility and interpreting motor win rate: https://kyotei-mania.com/motor-analysis
- Tenji Scope, current motor histories and recent users: https://tenjiscope.com/data/motors

## Batch 010 — Racer × motor compatibility and extracting motor performance

1. Separate motor baseline from racer-specific extraction. A high motor win rate can reflect strong prior users; a low rate can reflect weak users, poor course mix, or difficult opponents. Compare each user's meet performance with their own pre-use baseline rather than raw motor results alone.
2. Use a performance residual: observed points/rate minus expected performance given racer ability, actual course, venue, grade, opponent strength, and time period. Aggregate residuals over recent motor users to estimate motor contribution; shrink sparse motor/user samples.
3. Model compatibility as an interaction, not a memorized racer×motor pair. Candidate interaction dimensions include the racer's start distribution and attack style; the motor's acceleration/straight-line/turning/exit profile; and the course/venue scenario. Pair-specific samples are often too sparse for a raw lookup.
4. Treat motor performance as a vector rather than one scalar: start/acceleration response, straight-line extension, turn entry/rotation, exit acceleration, and rideability/balance. A motor that excels in straight-line extension may not be best for a racer whose advantage depends on precise turning and stable rideability. This is a hypothesis to test, not a fixed style rule.
5. Compare exhibition measurements against the same racer's own historical exhibition profile, not only the field ranking. A racer who routinely records fast exhibition times should not receive a large bonus for an ordinary fast time; a meaningful improvement versus their own baseline is more informative.
6. Existing public data concepts support this decomposition: Boat Advisor's motor win-rate point subtracts the user's recent win rate from motor win rate; its exhibition point compares current-meet average exhibition rank with the racer's recent average. Kyotei Biyori's motor-history graph compares motor meet results with the user's pre-use results and provides the previous user's pre-use six-month stats.
7. Suggested feature set: motor_adjusted_residual_recent6_meets; current_user_pre_motor_baseline; current_user_motor_residual; exhibition_rank_delta_vs_racer_baseline; start_response_delta; straight_turning_balance_profile; racer_style_x_motor_profile; sample_size_and_shrinkage.
8. Validation: test (A) raw motor metrics, (B) adjusted motor residual, (C) adjusted residual plus racer×motor interaction. Use chronological walk-forward tests, hold out later dates and venues, prevent same-meet leakage, and evaluate calibration, exact six-ticket hit rate, ROI, and net profit. Do not adopt unless improvement is repeatable out of sample.
9. Evidence quality: public provider documentation establishes that these comparative metrics are available and how some are calculated; descriptive articles about “stretch type” vs “turning type” and racer compatibility are useful hypotheses but are not robust causal evidence. Validate all style interactions empirically.

Sources:
- Boat Advisor data definitions, motor win-rate point and exhibition point: https://boat-advisor.com/soft/manual/data_keyword.htm
- Kyotei Biyori update notes, motor history graph and prior user's pre-use six-month results: https://www.kyoteibiyori.com/vup/
- Kyotei Mania, motor win rate confounding and prior-user/racer compatibility caveat: https://kyotei-mania.com/motor-analysis
- Funelog, motor characteristics and racer compatibility as hypotheses: https://funelog.org/column/【競艇】ボートレースのモーター（エンジン）について/
- KCBN, rider rideability/balance and exhibition interpretation: https://kcbn.jp/boatrace-motor/
- Boat Race Tamagawa research guide, published racecard fields including racer course stats, motor stats, exhibition, ST and parts-change information: https://www.boatrace-tamagawa.com/uploads/cdn/banner/pr_banner/pc/data/20250606_kenkyu.pdf


## Batch 011 — Multi-dimensional exhibition signals and course-conditioned motor profile

1. A single exhibition-time rank compresses several distinct performance dimensions. Official venue materials describe original exhibition metrics including one-lap time (overall balance), turning/around-foot time (turning and exit/drive), straight-line time (intermediate acceleration/starting run-up), and conventional exhibition time (high-speed extension). Treat these as separate features rather than one “motor strength” score.
2. These measurements are venue- and measurement-point-specific. Compare boats within the same race/venue/session where possible; do not compare raw times across venues or dates without normalizing for venue, weather, water state, and measurement definition. Some venues use different measurement sections.
3. The signal should be conditioned on the race scenario. Strong straight-line/acceleration evidence may matter more for a center-lane attack and start positioning; turning/around-foot evidence may matter more for close 2nd/3rd-place battles and repeated turns. One-lap time is a broader balance indicator, not a substitute for all components.
4. Published historical examples show that the best indicator can vary by venue and outcome: a Kiryu official article reported that half-lap, turning and straight-line ranks had stronger recent two-place association than conventional exhibition-time rank in its 2016 sample; a Kojima venue guide reported one-lap time as its strongest of four measures in its own sample. These are dated, venue-specific descriptive results, not universal weights.
5. Adjust current exhibition metrics against the racer's own historical exhibition profile and the same-race field. A naturally fast exhibitor's ordinary time should not be treated as a fresh improvement; calculate racer-relative delta and within-race standardized rank/difference. Control for lane/order and wake effects, since inside boats may receive cleaner water in some exhibition patterns.
6. Suggested features: exhibition_one_lap_z; exhibition_turning_z; exhibition_straight_z; exhibition_speed_extension_z; racer_relative_exhibition_delta; venue_measurement_version; weather_water_context; course_scenario_interaction. Keep missing metrics explicitly missing rather than imputing them as average without a missingness flag.
7. Validation: test (A) conventional exhibition time only, (B) all available separate metrics, (C) separate metrics plus racer-relative deltas and course-scenario interactions. Use same-race comparisons, chronological walk-forward splits, venue holdouts, and exact prediction-time snapshots. Evaluate 1st/2nd/3rd calibration, 3-main+3-backup exact hit rate, ROI, profit, and performance by venue/course; do not infer causality from published venue summaries.
8. Evidence quality: official venue manuals establish what is measured and provide venue-specific historical summaries; they do not establish a universal predictive effect. Treat the dimensions as candidate features pending reproduction.

Sources:
- BOAT RACE Kiryu official article, historical comparison of half-lap/turning/straight-line ranks and conventional exhibition time: https://www.boatrace.jp/owsp/sp/extra/race/01_20160823/monthly/dataroom.html
- BOAT RACE Fukuoka official guide, original exhibition-time measurement definitions: https://www.boatrace-fukuoka.com/uploads/pdf/keikotaisaku.pdf
- Kojima Boat Race official guide, venue-specific results for one-lap/turning/straight/exhibition times: https://www.kojimaboat.jp/pdf/br16book.pdf
- BOAT RACE Heiwajima reference book, original-time definitions and local interpretation: https://sp.macour.jp/s/kyotei-info/heiwajima/br04book_sp.pdf
- Kyotei Mania, exhibition measurement overview and cautions: https://kyotei-mania.com/exhibition-time
- BOAT log, straight-time and intermediate acceleration interpretation: https://boat-log.com/boatrace-time/


## Batch 012 — Exhibition signal strength, time gaps, and venue-specific reliability

1. Do not encode exhibition rank as a universal fixed bonus. A recent secondary aggregation (KyoteiLab; 99,480 valid races, 2025-01-01 to 2026-12-22, venues with at least two valid timed boats) reports top-ranked one-lap time: 38.1% win / 57.5% top-2 / 71.8% top-3; top-ranked turning time: 31.2% / 50.2% / 65.7%; conventional exhibition time: 27.0% / 45.7% / 61.4%; straight time: 24.4% / 42.2% / 57.9%. These are conditional descriptive rates, not causal effects or calibrated probabilities. The aggregation is provider-produced and should be independently reproduced before use.
2. Venue-published Kojima research material gives a different but directionally similar ordering in its sample: one-lap-time rank 1 had 37.1% win / 56.3% top-2 / 71.6% top-3; straight-time rank 1 had 33.3% win / 51.5% top-2 / 66.9% top-3; conventional exhibition rank 1 had 25.5% win / 44.7% top-2 / 61.6% top-3. Turning-time rank separated outcomes less clearly by rank. The source says a clearly separated conventional exhibition time (roughly 0.07 sec or more from the next) may matter more than rank alone. Sample period/denominator should be recovered from the full PDF before quantitative reproduction.
3. The rank is not enough: preserve the actual time gap from the second-best and field median. A 0.01-second lead and a 0.10-second lead are both “rank 1” but should not be treated as equivalent. Test continuous within-race standardized gaps and threshold/nonlinear effects rather than rank-only bins.
4. Venue-specific reliability can vary materially. A recent 130k-race secondary comparison reports that the predictive effect of conventional exhibition rank varies widely by venue (roughly 0.13 to 0.46 in its reported measure), while racer win-rate effect was more stable. This is exploratory and its exact statistic/definitions need source-level reproduction; use it to justify venue interaction tests, not as ready-made venue weights.
5. Important measurement confounds: lane 1 can have cleaner water and less wake interference during exhibition, which can make its times systematically faster; different venues measure at different track segments and some do not publish all four original metrics. Normalize within the same race and venue, include lane/order and measurement-version effects, and do not compare raw seconds across venues.
6. Use separate outcomes: (a) first-place conversion, (b) 2nd/3rd retention, and (c) overall top-3. A metric that identifies a likely winner may not identify the best backup/retention candidates. Test each metric against finish position separately.
7. Proposed feature design: per-metric within-race rank; gap to next-best and field median; robust within-race z-score; racer-relative change vs historical exhibition baseline; venue × metric interaction; lane/order correction; measurement availability/version flag. For missing venue metrics, retain missingness explicitly and do not substitute another metric as if equivalent.
8. Validation: build a venue × metric table from raw timestamped data; verify sample size, valid-time exclusions, ties, scratch/cancel handling, lane composition, and measurement definition. Compare rank-only vs continuous-gap vs venue-calibrated features in chronological holdouts. Report 1st/2nd/3rd calibration, exact 3-main+3-backup hit rate, ROI, profit, and results by venue/course. No universal weights or production adoption from descriptive top-rank rates alone.
9. Evidence grade: B for venue-published descriptive tables and clear measurement definitions; C for provider-level cross-venue aggregations pending raw-data reproduction. Status: research only.

Sources:
- KyoteiLab, original exhibition rank and observed finish rates, 99,480 races: https://kyoteilab.com/guide/original-exhibition
- BOAT RACE Kojima official research PDF, original exhibition metrics and rank-wise outcomes: https://www.kojimaboat.jp/pdf/60.pdf
- BOAT RACE Fukuoka official guide, measurement segments and interpretation: https://www.boatrace-fukuoka.com/uploads/pdf/keikotaisaku.pdf
- Boat Race Verification Lab, 130k-race comparison of exhibition rank vs racer win rate and venue differences: https://note.com/fune_ken.../n/n56bafe172d52
- BOAT RACE Wakamatsu reference book, lane/wake effects and interpretation of one-lap/straight/exhibition time: https://sp.macour.jp/s/kyotei-info/wakamatsu/br20book/pdf/br20book_pc.pdf
- BOAT log, cautions about time gaps, visual observation and measurement limitations: https://boat-log.com/boatrace-time/


## Batch 013 — Racer comments: personal calibration, evidence matching, and time sequence

1. Treat a racer comment as a subjective sensor, not a direct motor-strength label. Phrases such as “伸びが良い”, “出足が弱い”, “乗り心地が良い”, “合っていない” describe different dimensions and should be mapped to a structured vocabulary; do not collapse them into a single positive/negative sentiment score.
2. Calibrate comments per racer. Some racers use restrained language even when performing well; others use positive language frequently. A public racer-profile example describes classifying pre-race comments into good/ordinary/bad and comparing outcomes against that racer's own recent course-adjusted baseline. This is a useful method concept, but the vendor's sample counts and scoring rules require independent validation before use.
3. Compare comment content with independent evidence. “伸びが良い” should be checked against straight/exhibition differences and start/straight-line video; “回り足・出足” against turning/one-lap measures and turn-exit acceleration; “乗り心地” against stability, ability to hold a line and repeated-turn consistency. Agreement increases confidence; disagreement is a reason to investigate or mark uncertain, not to force the comment into the model.
4. Preserve comment timing and author/context: pre-meet/pre-race comment, after previous race, after practice, after parts change, and same-day post-race comments are not interchangeable. Only comments available before the prediction timestamp may be used. A post-race statement cannot be used to predict that same race.
5. Model change over time rather than one static sentiment: store comment dimension, polarity/intensity, timestamp, whether the comment is before/after adjustment, and the next observable exhibition/race residual. A comment such as “上向き” is only informative if the subsequent measured signal moves in the predicted direction relative to the racer's baseline.
6. Account for missingness: comments are not published for every racer/race and may be more available for featured races or selected venues. Missing comment must not be treated as neutral sentiment. Include a comment-availability indicator and test whether availability itself is correlated with race type/venue.
7. Suggested features: racer_comment_dimension_{start,acceleration,straight,turning,rideability,balance}; racer_calibrated_comment_residual; comment_vs_exhibition_agreement; comment_vs_video_agreement; adjustment_since_comment; comment_age_hours; comment_source_and_availability. Avoid raw NLP sentiment as a strong feature until calibrated by racer and time period.
8. Validation: construct a timestamped corpus and label only comments known before each race; compare (A) baseline without comments, (B) generic sentiment, (C) dimension-specific comments, (D) racer-calibrated dimensions plus objective evidence agreement. Use chronological holdouts and separate venue/race-grade availability effects. Evaluate 1st/2nd/3rd calibration, exact six-ticket hit rate, ROI/profit and incremental value conditional on exhibition/motor inputs. Prevent same-racer future comments from leaking into calibration.
9. Evidence quality: official venue material confirms comments are published alongside historical performance, motor/boat ratings and adjustment information; provider examples show possible per-racer calibration. However, robust cross-racer predictive value has not been established by the sources reviewed. Research only.

Sources:
- BOAT RACE Amagasaki official site, dated previous-day/current-day racer comment history: https://www.boatrace-amagasaki.jp/sp/
- BOAT RACE Tamagawa official research sheet, racer comments alongside recent records, motor/boat assessment and adjustment details: https://www.boatrace-tamagawa.com/uploads/cdn/banner/pr_banner/pc/data/20251003_kenkyu.pdf
- BOAT RACE Tamagawa official research sheet, comments and racecard data fields: https://www.boatrace-tamagawa.com/uploads/cdn/banner/pr_banner/pc/data/20250603_kenkyu.pdf
- Kyotei professional newspaper, explanation of racer comment field and previous motor user: https://www.kyotei-n.co.jp/howto.html
- Catenaccio racer profile, example of per-racer comment calibration against own recent course-adjusted baseline (provider method, needs independent reproduction): https://catenaccio-boatrace.com/racer/3721.html
- KCBN, subjective comments on rideability/balance and why motor evaluation is not just peak power: https://kcbn.jp/boatrace-motor/
- KyoteiAI, comment dimensions and need to compare statements with exhibition and race evidence: https://kyoteiai.mi-studio.app/blog/boatrace-motor-boat-chusen

## Batch 013 validation warnings
- Never use same-race post-race comments or later updates in a pre-race snapshot.
- Calibrate each racer's language against their own baseline; do not assume identical wording means identical confidence across racers.
- Keep comment dimensions separate; “乗り心地” is not synonymous with straight-line power.
- Missing comments are not neutral; test publication/availability bias.
- Require incremental out-of-sample benefit after controlling for exhibition, motor, course, opponent strength and current series form. No production adoption until verified.


## Batch 014 — Video-derived turn trajectory, speed recovery, and wake features

1. A 2026 ISCIE conference paper by Kobe University researchers demonstrates a concrete video pipeline: detect each boat in exhibition frames with a tuned YOLOv8 model, track bounding-box coordinates, extract boat regions at regular intervals, and overlay them into a strobe image of the turn trajectory. A convolutional autoencoder compresses the image to 25 latent dimensions; PCA and clustering then identify trajectory patterns. In the Tamagawa sample (2026-03-11 to 2026-03-16), 72 races produced 432 boat images. Trajectory clusters showed different observed top-two rates (e.g. 17.3%, 10.5%, 60.0%, 37.1%), but cluster 3 was only five boats and heavily inside-lane biased (80% inside); do not interpret the raw rates as a stable predictive effect.
2. The paper reports a significant association between trajectory cluster and top-two outcome (chi-square p=0.014), while top-three was not significant at 5% (p=0.078). It also explicitly states the LightGBM cluster classifier did not generalize adequately (training accuracy 100%, validation 81.48%); the study is exploratory, single-venue and small-sample. The authors identify failure to capture motor-related speed features as a limitation. This is a research lead, not evidence of production-ready video prediction.
3. Key video features to test separately from opaque image embeddings: (a) turn-entry line and angle; (b) minimum turning radius / distance from buoy; (c) heading change and stability; (d) lateral drift/widening; (e) exit line; (f) time/distance to regain speed after apex; (g) speed loss through turn; (h) wake size/persistence and interference with following boats. Separate driver technique (trajectory/line choice) from motor response (speed loss/recovery), and avoid calling a tight radius automatically good: the paper itself notes that the tightest line was not necessarily the better-performing pattern in its sample.
4. For wake analysis, track the wake region separately from the hull. Candidate measures include wake width/area over time, decay/persistence, direction, overlap with another boat's future path, and whether a following boat's speed/line changes after entering that wake. Do not infer causation from visual overlap alone; wind, water texture, camera angle, prop wash, and other boats can confound apparent wake intensity.
5. Camera geometry is a major constraint. A fixed camera's image coordinates are not physical distance or speed; use venue-specific perspective calibration/homography and fixed landmarks where possible. If camera zoom/pan or viewpoint changes, detect and compensate camera motion before calculating trajectories. Track identities consistently across occlusion and crossings; store confidence and missing intervals rather than silently interpolating uncertain detections.
6. A separate JLC/BPS release describes real-time whole-water speed measurement and mini-map display, including start acceleration stages and speed during exhibition turns. This supports the feasibility of speed-aware video measurement, but the release does not publish a validated open dataset or model-performance results. Treat as evidence of a measurement direction, not evidence of predictive ROI.
7. Suggested feature groups: trajectory_entry_angle; trajectory_apex_radius; trajectory_exit_angle; turn_path_curvature; lateral_drift; turn_speed_loss; exit_speed_recovery_time; wake_area_decay; wake_overlap_risk; track_confidence; camera_calibration_version. Add racer/motor separation by comparing trajectory shape and speed recovery with each racer's baseline and the motor's adjusted baseline.
8. Validation design: split by race and date (never put boats from the same race in both train and validation); use chronological holdouts and venue holdouts; stratify by course, wind, wave, camera, and exhibition pattern. Compare (A) tabular baseline, (B) manually defined trajectory/speed features, (C) image embeddings, (D) combined features. Report top-1/top-2/top-3 calibration, exact six-ticket hit rate, ROI/profit and confidence intervals. Test incremental value over existing exhibition times, motor data and racer ability. Require a substantially larger multi-venue dataset before any production use.
9. Practical priority: start with low-compute, explainable geometry and speed-recovery features from available replay clips; only then consider neural embeddings/wake segmentation. If footage cannot be acquired and processed automatically within the prediction window, use video-derived signals as historical racer/motor profiles rather than requiring manual uploads for every race.
10. Evidence grade: B for a peer-reviewed/conference-published method description and stated sample/results; predictive generalization is low-confidence due small single-venue sample and explicitly acknowledged limitations. JLC release is A for announced measurement capability but not for model validity. Status: research only.

Sources:
- Shimomura & Murao, “Visualization of boat tracks and extraction of driver and engine performance characteristics,” Proceedings of the 70th Annual Conference of ISCIE (2026), pp. 1228–1234: https://www.jstage.jst.go.jp/article/sci/SCI26/0/SCI26_1228/_pdf/-char/en#page=7
- JLC/BPS release on real-time whole-water speed measurement, mini-map, start acceleration and exhibition speed: https://prtimes.jp/main/html/rd/p/000000091.000004097.html
- BOAT RACE official BOATCAST description of exhibition metrics and what they represent: https://www.boatrace.jp/owsp/sp/site/news/2025/07/44414/
- BOAT RACE Biyori update notes for replay cuts of first-mark development, start slit, and exhibition segments: https://www.kyoteibiyori.com/vup/


## Batch 015 — Separating driver execution errors from motor response in video

1. Avoid a single-label judgment such as “bad turn” or “weak motor” from finish position. Decompose each event into (a) geometry/line choice, (b) hull attitude and stability, (c) speed loss through maneuver, (d) speed recovery after exit, and (e) external disturbance (wake/contact/traffic/water). Treat cause attribution as probabilistic.
2. A direct BOATRACE-specific precedent exists: JLC's “The Science of Boat Racing #3: Beautiful Monkey Turns” describes a study using GPS, a crane camera ~50 m above the water, and cameras mounted inside/outside boats to examine turn speed changes, throttle-lever operation and steering operation. This demonstrates that driver-control and speed traces can be studied together, but the public video description does not provide a reusable dataset or validated predictive effect. Source: https://www.youtube.com/watch?v=6KEcLUVJpCo
3. General maritime monocular-vision research describes calibration of the camera to the water plane, mapping hull-waterline image points into world coordinates, tracking multiple vessels, and estimating position, speed over ground and course over ground. It also emphasizes compensating camera motion and reporting uncertainty. This is a methodological precedent, not a BOATRACE performance result. Source: ABB Review, https://new.abb.com/news/detail/106126/change-the-way-you-look
4. Sailing-video research provides a practical pipeline: stabilize frames using horizon detection, detect and track boats, identify maneuver intervals, then review/annotate those intervals. It reports stabilization improved tracking accuracy by 10–15% in its own setup; the method's tracker can drift and must be reinitialized when detections disagree. Transferable lessons: stabilize first, retain detection confidence, and do not trust long unobserved tracking gaps. Source: https://link.springer.com/article/10.1186/s42492-021-00093-x
5. Candidate diagnostic logic (research hypothesis, not a hard rule):
   - Driver/line-execution signal: unusual turn-entry angle, excessive outward drift, poor apex placement, abrupt heading correction, or longer route compared with the same racer's own venue/course baseline.
   - Motor-response signal: line and attitude remain within the racer's normal envelope, but speed loss is unusually large or exit-speed recovery unusually slow relative to that racer, course, venue and water conditions.
   - External-disturbance signal: speed/heading anomaly begins immediately after wake overlap, close-quarters interaction or a visible water disturbance; compare unaffected boats and repeated segments before assigning a motor/driver cause.
   - Mixed/unknown: both geometry and speed response deviate, or the boat is occluded / camera geometry uncertain. Preserve “unknown” rather than forcing attribution.
6. Use matched comparisons: same racer across different motors; same motor across different racers; same racer/motor across comparable venues, courses and water conditions. A single replay cannot reliably isolate engine condition from throttle/steering choice, load, wake and camera perspective.
7. Feature proposal: turn_entry_angle_residual; path_length_vs_baseline; apex_offset; heading_correction_count; lateral_drift_residual; hull_attitude_stability; turn_speed_loss_residual; exit_speed_recovery_time_residual; wake_exposure_before_speed_drop; external_interference_flag; track_confidence; camera_calibration_quality. Keep racer-specific and motor-specific baselines separate.
8. Error labels for validation should be assigned by multiple independent reviewers on short clips, blinded to final result and motor rating where possible. Use an “ambiguous” class and measure reviewer agreement. Then test whether the features predict independently labeled execution deviation and motor-response deviation before testing race outcomes.
9. Key limitations: ordinary broadcast video usually lacks physical scale, direct speed, throttle/steering and hull attitude sensors. Pixel displacement is not speed without perspective calibration; waves, reflections, camera pan/zoom, occlusion and crossing boats can create false motion. Avoid exact speed estimates when calibration is unavailable; use relative image-space features with low confidence instead.
10. Validation plan: race/date-level chronological splits; venue holdouts; compare tabular baseline, geometry-only, speed-recovery-only, external-disturbance-only and combined models. Evaluate classification agreement for cause labels, then incremental top-1/top-2/top-3 calibration, exact six-ticket hit rate, ROI/profit and confidence intervals. No production change without robust out-of-sample lift.
11. Evidence grade: B for the BOATRACE-specific JLC demonstration of synchronized GPS/video/control study (public description only); B for maritime monocular tracking and sailing-video stabilization methods; C for the proposed driver-vs-motor diagnostic rules until independently labeled BOATRACE replay tests are completed. Research only.

Sources:
- JLC official video description, “The Science of Boat Racing #3: Beautiful Monkey Turns”: https://www.youtube.com/watch?v=6KEcLUVJpCo
- ABB Review, “Change the way you look” (2023): https://new.abb.com/news/detail/106126/change-the-way-you-look
- Reichert et al., “Stabilization and visual analysis of video-recorded sailing sessions” (2021): https://link.springer.com/article/10.1186/s42492-021-00093-x
- Fukuda & Seta, “A Study on Quantitative Measurement Methods Aimed at Improving Cutter Race Times” (2025), demonstrating synchronized RTK-GNSS/IMU/video measurements of trajectory, attitude and speed: https://www.jstage.jst.go.jp/article/jin/153/0/153_65/_article/-char/en


## Batch 016 — Racer execution consistency, error propensity, and recovery ability

1. A recent secondary analysis of 55,171 races across all 24 venues (one-year window; 1,638 racers with at least 30 starts) measured each racer's ST standard deviation. Raw inside win rate was 61.6% for the more stable half vs 44.8% for the more variable half, but this gap was heavily confounded by ability and mean ST. After matching/adjusting for ability and mean ST, the reported inside win-rate difference narrowed to 3.4 percentage points. In a mid-ability subgroup, the gap was 61.7% vs 57.9% inside; outside courses 2–4 showed little or no consistent difference. Treat as a hypothesis and reproduce from raw data; it is a secondary analysis, not peer-reviewed causal evidence. Source: https://note.com/sibutani/n/n0a949a06fcbc
2. The same analysis reports inside-course ST >=0.20s in 15.4% of the most stable group vs 32.7% of the most variable group. This suggests the useful signal may be “bad-start tail risk” rather than average ST alone. Test quantiles and downside-tail frequency (P(ST>=0.20), 80th/90th percentile, robust MAD/IQR) by actual course, venue and field context, not just standard deviation.
3. The effect is position-dependent: the stability association was most apparent for course 1, while the reported comparisons for courses 2–4 were near zero. Do not apply a universal consistency bonus to all lanes. Test course × ST-variability and venue × variability interactions, with shrinkage for low starts.
4. A separate secondary analysis of 156,275 races and 2,739 F-affected series reports the next series after an F had ST about +0.016s slower relative to course baseline, gradually narrowing to +0.005s by the sixth following series; first-place rate also partially recovered. This supports time-varying state features after F, but the cause (e.g. mental caution) cannot be inferred from records. This was already captured in Batch 007; use as corroboration only, not a new independent effect. Source: https://kyoteilog.com/kiji/i13/
5. Define “execution consistency” as the residual variance of race performance after controlling for course, venue, racer ability, opponent field, motor, water/weather, grade and period. Keep distinct dimensions: ST consistency; turn-line consistency; turn-exit speed-recovery consistency; finish-position residual variance. A racer can be stable in one dimension and volatile in another.
6. Define “error propensity” using observable, predeclared events rather than subjective labels: unusually slow ST relative to personal/course baseline; turn path widening or heading correction beyond personal baseline; abnormal speed loss; avoidable loss of position after a maneuver; or documented racer-responsible incident. Separate external disturbances (wake/contact/traffic) and equipment/maintenance changes. Never label a poor finish itself as a “mistake”.
7. Define “recovery ability” as conditional performance after an objectively detected adverse event: change in relative position from event to next straight/mark; probability of regaining one or more positions; time/distance to recover speed; and final performance residual relative to expected baseline. Condition on event severity, course, race phase, remaining laps, traffic and motor. Do not equate a lucky front-group incident with recovery skill.
8. Feature proposal: racer_st_sd_course_adjusted; racer_st_tailrisk_ge_020; racer_st_p90; racer_turn_path_residual_sd; racer_exit_recovery_residual_sd; racer_error_event_rate_adjusted; racer_post_error_position_gain_rate; racer_post_error_speed_recovery; event_severity; external_disturbance_flag; sample_size; uncertainty_interval. Compute on rolling windows (e.g. 6 months / 1 year) and maintain long-term baseline; shrink estimates toward class/venue/course priors.
9. Avoid look-ahead and survivorship bias: only use races before the prediction timestamp; do not build a racer's “error rate” using the target race; include incidents, retirements and missing video with explicit status; compare only observable comparable events. A race with no detected error is not necessarily an error-free race if footage is occluded.
10. Validation: first validate event detection and independent reviewer agreement on blinded clips. Then test whether consistency/error/recovery features add out-of-sample value over ability, course, ST mean, motor, exhibition and venue. Use chronological splits and venue holdouts; report sample counts and uncertainty, probability calibration for 1st/2nd/3rd, six-ticket hit rate and ROI/profit. Require improvement in both stability and profitability before considering adoption.
11. Evidence grade: C for the ST-variability result until independently reproduced; B/C for F-aftereffect corroboration (large observational sample, confounded); C for proposed video-derived recovery measures until independently annotated multi-venue data exist. Research only.

Sources:
- Water Surface Lab, “STが安定した選手はインで強い?” (2026-12-17): https://note.com/sibutani/n/n0a949a06fcbc
- Kyotei AI measured log, “競艇でフライングした選手のその後を3,660回追った” (2026): https://kyoteilog.com/kiji/i13/
- Kyotei Data Lab ST definitions and course-conditioned baselines: https://kyotei-data.com/guide/st/
- Boat Advisor data glossary, accident categories and limitations (not all fouls represented): https://boat-advisor.com/soft/manual/data_keyword.htm


## Batch 017 — Venue × course × weather/tide × racer-style interaction

1. All-venue course baselines differ materially. A long-run secondary database (1997-05 onward; page updated 2026-12-23) reports 1-course win rates: Toda 33.8%, Heiwajima 34.6%, Tamagawa 38.2%, Kiryu 39.4%, Edogawa 41.5%, Hamana 42.0%, Tokoname/Tsu 45.2%. These are descriptive historical aggregates, not current-condition probabilities; period and race mix must be aligned before comparisons. Source: https://kyoteidb.com/stadium
2. Official venue descriptions establish that conditions interact with geometry differently by venue. Tokuyama is generally sheltered and calm, but spring/high tide with stronger wind can create chop and make 2/3-course sashi more likely; its wide backstretch and tidal variation also affect passing and start visual cues. Marugame's tide flows from 2M toward 1M on rising tide; opposing wind can roughen the 2M area, while tide affects start timing and can disrupt an even start. Wakamatsu official page describes tide level changing inside advantage vs makuri tendencies. Sources: Tokuyama official https://www.boatrace-tokuyama.jp/sp/index.php?page=datafile-suimen ; Marugame official https://www.marugameboat.jp/sp/01suimen/01suimen.htm ; Wakamatsu official https://www.wmb.jp/modules/datafile/?page=index_suimen
3. A database added venue-conditioned course outcomes by daytime/nighttime, weather, wind speed, wave height and wind direction (8 directions × speed), with long historical records. Important caveat: that source explicitly says it cannot determine water-relative headwind/tailwind from official data alone without venue orientation. For correct model features, map compass wind direction to each venue's course orientation; do not treat raw compass direction as a universal headwind/tailwind label. Source: https://kyoteidb.com/news/2026-11-01-stadium-cond
4. Official-source structured data is available to support such interactions: BOATRACE official downloadable race records include finish, winning method, ST, exhibition time, race time, payout, popularity and weather; program files include racer class/branch, weight, national/local rates, motor/boat IDs and rates, and current-series results; term files include course entry counts, place rates and mean ST. The secondary DB documents 1.56m+ races and venue-aware wind mapping. Sources: https://boatrace-db.jp/about/data/ and official venue pages above.
5. Model venue context as a structured conditional prior, not a fixed “venue bonus”: venue × actual course × wind vector/speed × wave × tide phase/height × time-of-day/season × race phase. Include geometry/measurement metadata and missingness. Tide phase should use time relative to local high/low tide rather than a single tide-height number where available.
6. Racer suitability should be estimated as residual performance within the condition: racer × venue/course × wind/tide/wave interaction, controlling for opponent strength, class/term, motor, actual entry, field, grade and time period. Separate skill at maintaining line/turn stability in rough water from raw winning rate. Shrink sparse racer-venue-condition cells toward racer course profile and venue baseline; no high “compatibility” from a handful of starts.
7. Candidate features: venue_course_prior_top1/top2/top3; venue_wind_relative_angle; venue_wind_speed_bin; wave_height_bin; tide_phase/time_to_high_low; venue_geometry_version; racer_condition_residual; racer_rough_water_residual; racer_crosswind_residual; racer_tide_phase_residual; effective_sample_size; posterior_uncertainty. Track official source/version and structural changes to venue geometry/entry conditions.
8. Beware dataset mismatch: historical 1997-onward rates mix different equipment eras, racers, rules, and race composition. Use recent rolling windows alongside long-term baseline; detect structural breaks and reweight or reset after venue changes. The 2026 examples from other aggregators use different windows and must not be spliced into the long-run table as if directly comparable.
9. Validation: chronological walk-forward and leave-one-venue-out tests; compare baseline, venue-only, venue×conditions, then racer×venue×conditions. Test calibration separately for 1st/2nd/3rd and exact six-ticket hit/ROI/profit. Require incremental improvement on unseen dates and venues, with confidence intervals and sample thresholds. Never select interactions solely by in-sample high rates.
10. Evidence grade: A for official venue descriptions and official data-field definitions; B for large historical venue/course aggregate; C for racer-specific venue-condition compatibility until tested out-of-sample. Research only.

Sources:
- KyoteiDB venue/course stats (long-run; updated 2026-12-23): https://kyoteidb.com/stadium
- KyoteiDB venue-conditioned course stats update (2026-11-01): https://kyoteidb.com/news/2026-11-01-stadium-cond
- BOATRACE Tokuyama official water-surface characteristics: https://www.boatrace-tokuyama.jp/sp/index.php?page=datafile-suimen
- BOATRACE Marugame official water-surface characteristics: https://www.marugameboat.jp/sp/01suimen/01suimen.htm
- BOATRACE Wakamatsu official water-surface characteristics: https://www.wmb.jp/modules/datafile/?page=index_suimen
- BOATRACE DB data provenance and definitions: https://boatrace-db.jp/about/data/


## Batch 018 — Career development, aging, and separating age from ability trend

1. A peer-reviewed 3-year cohort study (110 racers; mean baseline age 42.7±7.5) found that 3-year change in win-rate was inversely associated with baseline age and body weight; sex, baseline win-rate and measured dynamic-balance capability were not significant in that model. This is an observational association in a small cohort, not a deterministic age penalty. Source: Suzuki et al., Exercise Epidemiology Research 23(1), 2021, pp.36–44, https://www.jstage.jst.go.jp/article/ree/23/1/23_2012/_article/-char/ja
2. A 2026 secondary analysis of 601,275 races (2016-01-01 to 2026-12-05; 2,170 racers; 3.60m racer-start records) reported the highest raw win/top2/top3 rates in ages 35–39: win 19.46%, top2 37.69%, top3 55.25%; ages 40–44 were close. After equal-weighting actual courses, age 38 had the highest reported 1st rate (18.60%), followed by age 39 (18.56%). This helps demonstrate that course composition does not explain all of the age pattern, but the analysis is secondary and still subject to racer survival/selection, ability, class and event mix. Source: https://note.com/demelab/n/n7724f5b0190d
3. The same 2026 analysis followed adjacent-age performance for racers with >=50 starts at each age. Mean raw-point-score change was +0.348 from age 25→26, +0.081 from 29→30, +0.010 from 32→33, approximately flat at 38→39 (-0.001), then -0.095 from 44→45 and -0.109 from 48→49. The cohorts differ at each age and are not a clean within-racer causal estimate; survivor bias remains. Treat the pattern as a prior to test, not a fixed age curve.
4. Crucial difference between cross-sectional peak and individual aging: a high-performing age band does not imply every racer peaks at that age. Stronger racers may remain active longer; age bands also differ in class, course access, starts, injury/absence and selection. Avoid a blanket penalty at a fixed age.
5. A 2019 cross-sectional peer-reviewed study of 137 racers (24–69 years) found weight and modified postural stability index associated with win rate, while age, sex and one-leg standing were not significant after adjustment. Combined with the 2021 cohort result, this suggests body/functional factors may matter, but samples are small and results are not fully consistent. Do not treat age or balance as standalone causal predictors. Source: https://www.jstage.jst.go.jp/article/ree/21/1/21_21.38/_article/-char/en
6. Official racer directory offers searchable racer profiles and radar-chart style summaries, but profile snapshots are semiannual and should not replace race-level longitudinal records. Source: https://br-racers.jp/ (official launch notice: https://www.boatrace.jp/owsp/sp/site/news/2026/07/50401/)
7. The 1997-onward secondary historical DB reports annual, career, recent-six-month and official half-year term stats. It documents that term stats use the official periods (first half: prior May 1–Oct 31; second half: prior Nov 1–Apr 30), and that year/career win rates are calculated from race-level points rather than averaging term win rates. Course-level data has a shorter coverage window (2016 onward), so long-term and course-specific profiles have different denominators. Source: https://kyoteidb.com/data
8. Recommended growth/decline model: estimate a racer's rolling latent ability from race-level performance residuals after controlling for course, venue, opponent strength, grade, motor, weather/water and race context. Track slope and acceleration over 6/12/24-month windows, uncertainty, starts per window, and change points. Keep age as a weak prior/interaction, not as the trend itself. Compare current form against own baseline and peer cohort.
9. Split dimensions: start skill (mean and tail-risk ST), course-specific execution, turn/exit performance, 1st conversion, top2/top3 retention, motor-adjusted residual and error/recovery consistency. A racer may improve in one dimension while declining in another. Do not collapse all changes into a single raw win-rate delta.
10. Candidate features: racer_ability_residual_6m/12m/24m; racer_ability_slope_6m; racer_ability_acceleration; racer_course_residual_trend; racer_stability_trend; racer_turn_exit_trend; racer_top3_retention_trend; age_spline_prior; starts_count_effective; time_since_class_transition; missingness/absence_flag; posterior_uncertainty. Shrink sparse windows to long-term racer and cohort priors.
11. Validation: chronological within-racer forecasting (predict next 1–3 months using only prior starts); compare static long-term rating vs rolling form vs age-only vs rolling+age; leave racers and venues out where possible. Report calibration and incremental exact six-ticket hit/ROI/profit with confidence intervals. Explicitly test survivor bias by requiring minimum prior/future start coverage and checking results among racers who later reduce starts or retire. Do not adopt age penalties from cross-sectional tables alone.
12. Evidence grade: B for peer-reviewed cohort/cross-sectional association, with limited sample sizes and mixed results; C for large secondary descriptive analysis; A for official term-period definitions and available profile fields. Research only.

Sources:
- Suzuki et al. (2021), 3-year cohort study: https://www.jstage.jst.go.jp/article/ree/23/1/23_2012/_article/-char/ja
- Demelab (2026-12-13), 601k-race age analysis: https://note.com/demelab/n/n7724f5b0190d
- Suzuki et al. (2019), cross-sectional age/weight/balance study: https://www.jstage.jst.go.jp/article/ree/21/1/21_21.38/_article/-char/en
- BOAT RACE official racer directory release (2026-07-01): https://www.boatrace.jp/owsp/sp/site/news/2026/07/50401/
- KyoteiDB data definitions and term windows: https://kyoteidb.com/data


## Batch 019 — Scenario-conditioned rival interactions and finish-order distributions

1. Recent official-result aggregation (2024-10-01 to 2026-12-12; 121,683 races) reports course-specific win-method composition: course 1 winners 95.4% escape; course 2 winners 62.2% sashi / 28.0% makuri; course 3 winners 40.9% makuri / 36.7% makuri-sashi; course 4 winners 47.0% makuri / 25.8% makuri-sashi; course 5 winners 60.8% makuri-sashi; course 6 winners 42.8% makuri-sashi. These are conditional on that course winning, not unconditional win probabilities. Source: https://kyotei-data.com/zenkoku/course/
2. For races where course 1 lost (2018-01 to 2026-12-23, all 24 venues), BOATEC reports 2-course sashi 20.2% of inside-loss races; course 1 finished 2nd 62.8% of those and 4th+ 18.8%. By contrast, 3-course makuri: course 1 2nd 22.4%, 4th+ 56.5%; 2-course makuri: course 1 2nd 11.0%, 4th+ 72.4%; 3-course makuri-sashi: course 1 2nd 62.3%, 4th+ 23.5%. This supports distinct scenario-conditioned 2nd/3rd pools rather than a generic “inside lost” rule. Source: https://boatec.jp/analysis/inside-loss
3. Independent 2016-02-26 to 2026-10-31 aggregation (n=267,473 races where course 1 did not win) reports similar pattern: after 2-course sashi, course 1 was 2nd in 61.6%; after 2-course makuri, 3-course was most common 2nd (35.8%); after 3-course makuri, 4-course most common (29.8%); after 4-course makuri, 5-course most common (33.5%). Different source/method and period, so treat as directional replication rather than pooled sample. Source: https://brc-full-bet.com/guide/second-place-after-in-loss/
4. Another five-year dataset (2021-11-20 to 2026-11-19) reports 2nd-place distribution conditional on a makuri winner: for course-2 makuri, course 3 is 2nd 36.9%; course-3 makuri, course 4 is 29.2%; course-4 makuri, course 5 is 33.7%. This is consistent with “immediately outside the attacker” as a candidate, but not a universal rule; course-1 retention and course-5/6 patterns differ by attack path. Source: https://kyoteizukan.com/terms/makuri
5. Korean K-Motorboat official guide describes strategy labels analogous to inside running, wind-around, cut-in, close-turn and wind-and-cut. This supports the importance of distinguishing tactical paths, but these are not identical to Japanese BOATRACE rules or validated probability classes. Source: https://eng.krace.or.kr/kboat/guide/racing-knowledge/strategies
6. Model the race as scenario branches, not one deterministic “展開”: (a) course 1 escape; (b) course 2 sashi; (c) course 2 makuri; (d) course 3 makuri; (e) course 3 makuri-sashi; (f) course 4/5 outside attack; (g) failed attack / front-pack congestion; (h)抜き or late reversal. Estimate scenario probability from pre-race start distributions, actual-entry probabilities, racer attack tendencies, opponents' defensive/turning tendencies, exhibition and motor profiles, venue/water context.
7. For each scenario, estimate first-place probability, then conditional second/third probabilities. Avoid using winner-method labels as pre-race features: they are post-race outcomes and only valid as historical labels for scenario-specific conditional distributions. Use the historical distributions as priors, then update using racer-specific and venue-specific residuals with shrinkage.
8. Opponent interaction features should be asymmetric: attacker tendency × target vulnerability; attacker ST advantage × adjacent rival ST distribution; outside attack × inner boat's turn-entry/defense residual; sashi opportunity × inside boat's turn/exit line; and following-boat retention × wake/traffic. Pair-specific raw head-to-head remains weak and must shrink toward zero (see Batch 004).
9. Candidate feature structure: scenario_p_escape; scenario_p_2_sashi; scenario_p_2_makuri; scenario_p_3_makuri; scenario_p_3_makuri_sashi; attacker_course_style_residual; target_defense_residual; adjacent_outside_followthrough; first_mark_overlap_pressure; scenario_conditional_p1/p2/p3; scenario_uncertainty. Use separate distributions for 2nd and 3rd, not just runner-up.
10. Validation: chronological walk-forward; split by race/date; compare baseline 6-ticket model vs scenario-conditioned first-place only vs scenario-conditioned 1-2-3 ordering; venue holdouts; measure Brier/log loss and calibration for each finishing position, exact six-ticket hit, ROI/profit and payout-tail retention. Check whether the scenario model improves main/backup role assignment, not only overall accuracy. No production change until out-of-sample evidence.
11. Evidence grade: B for large descriptive official-result aggregations with conditional denominators and partial cross-source replication; C for transfer of tactical labels across rule sets; C for proposed pre-race scenario probability model pending walk-forward validation. Research only.

Sources:
- Kyotei Data Lab course × win-method breakdown (2024-10-01 to 2026-12-12): https://kyotei-data.com/zenkoku/course/
- BOATEC inside-course loss scenarios (2018-01 to 2026-12-23): https://boatec.jp/analysis/inside-loss
- BRC Full-Bet 2nd-place after inside loss (2016-02-26 to 2026-10-31): https://brc-full-bet.com/guide/second-place-after-in-loss/
- Kyotei Zukan makuri and 2nd-place distributions (2021-11-20 to 2026-11-19): https://kyoteizukan.com/terms/makuri
- K-Motorboat official racing strategy guide: https://eng.krace.or.kr/kboat/guide/racing-knowledge/strategies


## Batch 020 — Selecting six trifecta tickets under probability and payout uncertainty

1. Six-ticket selection is a constrained portfolio problem, not simply “take the six highest model scores.” For each ordered trifecta combination i, estimate calibrated win probability p_i and expected gross return per ¥1 stake as p_i × expected final dividend_i / 100 (if dividend is yen per ¥100). For equal ¥100 stakes on six distinct combinations, expected gross return is the sum of six p_i × dividend_i; net expectation subtracts ¥600. This calculation is only valid when the probability and final dividend estimates are aligned to the same prediction timestamp and payout convention.
2. The official BOATRACE guide distinguishes trifecta (exact order) from trio (top three in any order), and describes 3連単 as the hardest bet type; this matters because a 3-boat set probability cannot be substituted for an ordered trifecta probability. Sources: https://www.boatrace.jp/extent/common/en/howto/how-to-make-predictions/ and https://www.heiwajima.gr.jp/en/what/what03.htm
3. Odds are not fixed: Suminoe's official guide says the largest volume of bets is placed just before cutoff and the payout multiple may differ from the odds displayed when the bet was made. Therefore record odds snapshots with timestamps (e.g. early, mid, near cutoff) and final dividend; never backtest using a stale pre-cutoff odds value as if it were final. Source: https://guide.boatrace-suminoe.jp/en/guide_odds.html
4. Japanese boat-race sales return approximately 75% of sales to winning-ticket holders, with the remaining ~25% allocated to statutory payments, costs and operator revenue. This pool-level deduction means a model needs a genuine probability/price edge to achieve positive long-run ROI; high hit rate alone cannot overcome negative expected value. Source: MLIT Maritime Report 2021, https://www.mlit.go.jp/maritime/content/001415968.pdf (p. 11 in PDF).
5. A 2025 peer-reviewed betting-market paper shows normalized inverse odds are not a universally unbiased estimate of true probabilities when favorite-longshot bias is present; equal-weighted loss rates can be higher than the standard overround calculation suggests. Although the study covers soccer/tennis bookmaker markets rather than Japanese pari-mutuel boat racing, it reinforces that market odds should be treated as a comparison benchmark, not ground truth. Source: https://www.tandfonline.com/doi/full/10.1080/00036846.2025.2507979
6. Evaluate forecast probabilities with proper scoring rules (multiclass log loss/Brier score) and calibration by probability band, not just hit rate. Proper scoring rules reward honest probability estimates; a 2022 International Journal of Forecasting study discusses their out-of-sample use and limitations under model misspecification. Source: https://www.sciencedirect.com/science/article/pii/S0169207021000807
7. Proposed ticket-selection pipeline: (a) generate full 120 ordered outcomes (6×5×4); (b) compute scenario-mixture probability for each exact order; (c) calibrate by venue/course/role with shrinkage; (d) attach a time-stamped expected dividend distribution, not only one odds point; (e) compute expected net value and uncertainty; (f) select six under explicit constraints; (g) preserve at least one or more upside tickets only if their expected value and model uncertainty justify the slot. This allows main/backup roles to be based on distinct objectives rather than arbitrary rank cutoffs.
8. Compare at least four selection policies on identical chronological races and fixed ¥600 budget: A) six highest p_i (hit-rate baseline); B) six highest expected value p_i×dividend_i (value baseline); C) hybrid constrained set balancing probability coverage and upside; D) current production selection. Also compare “top 3 main + top 3 backup” role assignment and test whether backup tickets add unique probability mass or merely duplicate correlated scenarios.
9. Avoid naïve diversification: tickets from the same scenario may be highly correlated, and six combinations can cover overlapping finish orders. Calculate total probability coverage as sum of p_i only for mutually exclusive exact trifecta outcomes (distinct exact orders are mutually exclusive); for scenario-based grouping, measure scenario overlap separately. Add a constraint/penalty for concentrating all six on one fragile scenario, but do not force diversification if it lowers expected value without improving robustness.
10. Use payout distribution, not only average: expected value can be dominated by a few rare longshots. Report median/mean dividend conditional on hit, 10th/90th percentiles, contribution from top 1% payouts, drawdown and ROI confidence intervals. Test a capped or robust expected-value criterion (e.g. lower confidence bound on p_i×dividend_i) to reduce overfitting to noisy longshot estimates.
11. Critical backtest safeguards: predictions and odds snapshots must precede cutoff; final payout is outcome-only; scratches/refunds and dead heats follow official rules; all six ticket combinations must be unique; stakes must sum to exactly ¥600; no same-race leakage; compare policies on the same settled race set; use paired bootstrap by race/date and venue-level reporting. Keep no-bet/skip decision research separate if the production contract requires six predictions per race.
12. Evidence grade: A for official ticket definitions and odds-update timing; A/B for official 75% payout allocation; B for general scoring-rule and market-pricing literature (different betting market); C for the proposed six-ticket selection algorithm until boat-race-specific chronological backtests. Research only; no live staking recommendation.

Sources:
- BOAT RACE official prediction guide / trifecta definition: https://www.boatrace.jp/extent/common/en/howto/how-to-make-predictions/
- BOAT RACE Heiwajima official ticket definitions: https://www.heiwajima.gr.jp/en/what/what03.htm
- BOAT RACE Suminoe official odds timing guide: https://guide.boatrace-suminoe.jp/en/guide_odds.html
- MLIT Maritime Report 2021, sales allocation: https://www.mlit.go.jp/maritime/content/001415968.pdf
- Hegarty & Whelan (2025), expected loss rates / favorite-longshot bias: https://www.tandfonline.com/doi/full/10.1080/00036846.2025.2507979
- Martin et al. (2022), proper scoring rules for probabilistic forecasts: https://www.sciencedirect.com/science/article/pii/S0169207021000807

## Batch 021 — Redundant signals, incremental predictive value, and feature-group ablation

1. Correlated predictors make ordinary feature-importance rankings unreliable. Permutation feature importance (PFI) that independently shuffles one feature can create combinations that rarely occur in real races, because it breaks the dependency between that feature and correlated predictors. The resulting score can exaggerate or understate a feature's contribution. A 2023/2024 peer-reviewed paper proposes conditional subgroup PFI to preserve dependencies and make the conditioning interpretable. Source: Molnar et al., *Data Mining and Knowledge Discovery* (online 2023; volume 2024), https://link.springer.com/article/10.1007/s10618-022-00901-9
2. Distinguish at least three questions: (a) marginal usefulness — does a feature/group carry signal by itself? (b) incremental usefulness — does it improve predictions after the current model's information is already present? (c) joint/synergistic usefulness — does a combination help even when its components look weak alone? These are not interchangeable. Conditional mutual information (CMI) and information-decomposition research explicitly discuss relevance, redundancy, and synergy; simple correlation or one-feature-at-a-time screening cannot answer all three. Sources: https://arxiv.org/abs/2105.04187 ; https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART001544560
3. Do not delete a feature solely because it is highly correlated with another. If two exhibition measures overlap, one may still add venue-specific or scenario-specific information; likewise, two individually weak signals may work together (e.g. an attacker's ST edge combined with the target's turn/defense weakness). Test both conditional contribution and interaction contribution. CMI is a useful research diagnostic, but high-dimensional estimates can be noisy and must not replace out-of-time predictive testing.
4. Group related predictors before testing. Candidate groups for this project: (A) racer ability/form/class; (B) start timing and ST distribution/stability/F-holding; (C) entry/course tendency; (D) motor baseline/current-user compatibility/maintenance; (E) exhibition one-lap/turning/straight/time gaps; (F) racer comments; (G) venue/wind/tide/water; (H) race-flow/scenario/opponent interactions; (I) video-derived trajectory/recovery/wake; (J) odds/dividend and ticket-selection variables. Keep outcome labels and post-cutoff information outside pre-race groups.
5. Use nested model stages on identical races and identical prediction timestamps: M0 current baseline; M1 add one group at a time to M0; M2 add the best-supported groups together; M3 test predeclared interactions between groups; M4 remove one group at a time from M2/M3 (group ablation). This distinguishes a group's standalone value from its incremental value in the full model. Also compare replacement variants where two groups measure nearly the same construct (e.g. exhibition rank-only vs multi-dimensional exhibition profile), rather than stacking both and assuming more data is better.
6. Evaluate at multiple levels: probability quality for 1st, 2nd, 3rd separately (log loss/Brier and calibration); exact ordered trifecta probabilities; six-ticket hit rate; ROI/profit under the fixed ticket budget; payout-tail contribution and drawdown. A feature can improve ranking or hit rate while worsening calibration or ROI. Report paired differences on the same settled races, uncertainty intervals, and venue/course slices; do not choose a feature by one metric alone.
7. Use chronological walk-forward splits with all feature construction repeated using only information available at each historical prediction time. Keep a final untouched date block for a single confirmation after feature/group selection. Random k-fold splitting can leak future information in temporal data; temporal validation should train on earlier observations and test on later observations. Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC10562867/ ; Meyer et al. (2018), https://www.sciencedirect.com/science/article/abs/pii/S1364815217310976
8. For feature importance, report both marginal/group importance and conditional/group importance where feasible. For correlated feature groups, jointly permute or conditionally resample the group rather than independently shuffling each member. Interpret low individual importance cautiously when a close substitute is present. The conditional-subgroup approach is methodologically relevant, but computational and sample-size limits may require simpler grouped ablation as the primary practical test.
9. Practical decision rule: retain a group only if it improves out-of-time performance consistently across multiple date windows or venue holdouts, adds value beyond current groups, and does not materially damage calibration or six-ticket economics. If the result is unstable or only in-sample, label it “hold / needs evidence”; do not tune repeatedly against the final holdout.
10. Application examples (hypotheses, not measured findings): (a) exhibition straight and conventional exhibition time may share extension information, but turning/one-lap may add separate turning/exit information; (b) motor win rate and prior-user results overlap but current-racer compatibility may add incremental value; (c) average ST and ST tail-risk overlap, but tail-risk may capture rare early-race disruption; (d) venue baseline and wind/tide interactions overlap, but interactions may add context-specific value; (e) scenario probabilities and raw racer style may overlap, but attacker × target-defense interaction may add synergy.
11. Evidence grade: A/B for methodological warnings and temporal validation principles from peer-reviewed ML/statistics literature; C for transfer to boat-race feature groups until tested on the project's exact chronological race set. Research only; no production change.

Sources:
- Molnar et al. (2023/2024), conditional subgroup feature importance with dependent predictors: https://link.springer.com/article/10.1007/s10618-022-00901-9
- Wollstadt et al. (2021), information-theoretic redundancy/relevance and synergy: https://arxiv.org/abs/2105.04187
- CMIFS, conditional mutual information, feature synergy and redundancy: https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART001544560
- Temporal cross-validation and leakage prevention: https://pmc.ncbi.nlm.nih.gov/articles/PMC10562867/
- Meyer et al. (2018), target-oriented spatio-temporal validation: https://www.sciencedirect.com/science/article/abs/pii/S1364815217310976

## Batch 022 — Probability calibration drift, temporal change, and subgroup reliability

1. Calibration is distinct from discrimination/ranking. A model can continue ranking stronger outcomes above weaker ones while the numerical probabilities stop matching observed frequencies. A systematic review of temporal dataset shift found calibration deterioration more frequently reported than discrimination deterioration in the included clinical prediction studies; this is not boat-race evidence, but it motivates monitoring both separately. Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC8410238/
2. Calibration can be fragile under covariate/distribution shift. Research on uncertainty under dataset shift found that several standard post-hoc calibration methods lose reliability when the test distribution differs from the calibration distribution. Therefore a single global calibrator fitted once should not be assumed valid across future seasons, venues, or changing race populations. Sources: https://arxiv.org/abs/2006.16405 ; https://arxiv.org/abs/1906.02530
3. Temporal shift may come from different mechanisms: (a) covariate shift — the mix of venues, courses, classes, weather, racers or motors changes; (b) prevalence/prior shift — base rates of outcomes change; (c) concept shift — the relationship between pre-race features and results changes, e.g. after a venue layout or equipment/rule change. These mechanisms require different responses; do not automatically retrain or recalibrate on every fluctuation.
4. Keep separate monitoring for discrimination and calibration. Discrimination/ranking: log loss, Brier score, ranking quality and exact trifecta probability ordering. Calibration: reliability diagrams, calibration intercept/slope, observed-to-predicted ratios, and Brier decomposition where appropriate. For ordered 3連単 outcomes, evaluate the full 120-class probability distribution as well as derived 1st/2nd/3rd marginal probabilities; check that all probabilities are nonnegative and sum to one.
5. Calibration sample size is a major constraint. Venue × course × race class × confidence bands can fragment data into tiny cells. Avoid fitting an independent calibrator for every subgroup. Start with a global calibration layer, then partially pool subgroup adjustments (e.g. venue/course intercepts or hierarchical effects) toward the global estimate. Report effective sample size and uncertainty intervals; if evidence is weak, leave the subgroup adjustment at the pooled/global estimate.
6. Proposed chronological calibration protocol: train model on dates up to T0; fit calibration only on a later, disjoint calibration window T1; evaluate once on a still later untouched window T2. Then roll forward the windows. Never fit calibration on the same outcomes used to claim test performance. Preserve exact prediction-time feature snapshots and timestamps.
7. Compare a small set of calibration candidates on identical walk-forward folds: (A) no recalibration; (B) logistic/Platt calibration; (C) isotonic calibration only when sample size supports flexible fitting; (D) beta calibration or intercept-only update; (E) hierarchical/partial-pooling subgroup calibration. Select by out-of-time log loss/Brier and reliability, while checking ranking preservation and downstream six-ticket ROI. More flexible calibration can overfit small samples.
8. Drift monitoring: maintain rolling windows (e.g. recent 7/30/90 settled days, adjusted for available sample size) and compare predicted vs observed rates for 1st, 2nd, 3rd, exact-ticket hits and confidence bands. Track changes in input distributions too: venue/course mix, class mix, motor turnover, missingness, wind/tide, and prediction confidence. A drift alarm should trigger investigation and shadow evaluation, not an automatic production update.
9. Recalibration must not be used to disguise concept drift. If a venue's layout, rules, motor specification or measurement process changes, tag a structural break and test whether the underlying feature-outcome relationships changed. If the model ranking itself degrades, a probability-only calibration map may be insufficient; compare recalibration, model refit and feature/model selection on a later holdout.
10. Project-specific candidate strata (all hypotheses): 24 venues; actual entry course; day/night and race phase; class/grade; motor/boat turnover period; season/month; wind/tide/wave conditions; confidence band; main vs backup ticket role. Begin with a few predeclared high-volume strata and use hierarchical shrinkage rather than exhaustively slicing every combination.
11. Decision rule: adopt a calibration update only if it improves probability quality in multiple later windows, does not merely exploit a single venue/date cluster, preserves or improves ranking, and does not damage six-ticket hit/ROI or payout-tail retention. If the model remains insufficiently sampled, report “not enough evidence” rather than a precise subgroup correction.
12. Evidence grade: A/B for general methodological findings on temporal shift and calibration; C for applying specific recalibration methods and subgroup structure to BOATRACE until exact-input walk-forward tests are completed. Research only; no production change.

Sources:
- Systematic review of temporal dataset shift and model performance maintenance (2021): https://pmc.ncbi.nlm.nih.gov/articles/PMC8410238/
- Pampari & Ermon (2020), calibration under covariate shift: https://arxiv.org/abs/2006.16405
- Ovadia et al. (2019), uncertainty under dataset shift (NeurIPS): https://arxiv.org/abs/1906.02530
- Huang, Ma & Michailidis (2026), online calibration under temporal dependence and distribution shift: https://proceedings.mlr.press/v337/huang26b.html
- Graziani et al. (2021), probabilistic recalibration of forecasts: https://www.sciencedirect.com/science/article/pii/S016920701930158X

## Batch 023 — Error decomposition, failure slices, and separating model misses from race incidents

1. A missed ticket is not a single kind of failure. Separate at least: (a) probability/ranking error — the realized order was assigned too little probability; (b) calibration error — probabilities were systematically too high/low; (c) scenario error — the broad race-flow branch was wrong; (d) ordering error — the likely boats were present but 1st/2nd/3rd order was wrong; (e) coverage/selection error — a plausible exact order existed in the 120-outcome distribution but was omitted from the six tickets; (f) price/EV error — a ticket hit but payout was too small, or a longshot's estimated probability/dividend was misjudged; (g) data/availability error — missing, stale, misaligned or invalid inputs; (h) external incident — collision, equipment failure, false start, adverse wake or other event not reliably inferable pre-race.
2. Proper probabilistic scores can be decomposed into distinct components rather than treated as one undifferentiated loss. Conditional decomposition of proper scores explicitly aims to identify sources of forecast information and compare performance under different conditions. Use score decomposition as a diagnostic alongside exact ticket outcomes; do not attribute every miss to one feature. Source: https://rmets.onlinelibrary.wiley.com/doi/10.1002/qj.4478
3. For probabilistic classifiers, calibration, discrimination and overall predictive value are complementary diagnostics. Reliability curves assess agreement between predicted and observed frequencies; ROC/discrimination assesses ranking separation; Murphy curves and Brier decompositions help show overall value. A model can rank well but be miscalibrated, or be calibrated but have weak discrimination. Sources: Dimitriadis et al. (2024), https://ideas.repec.org/a/eee/intfor/v40y2024i3p1101-1122.html ; BMJ prediction-model guide (2024), https://www.bmj.com/content/386/bmj-2023-078276
4. Systematic error slicing is more informative than reviewing only the overall hit rate. ML systems with good aggregate accuracy can still fail on coherent subgroups; systematic slice discovery is a recognized model-debugging approach. For boat racing, predeclare slices such as venue × course, predicted scenario, wind/tide state, confidence band, racer class mix, motor-change state, and ticket role. Search for slices with enough observations and uncertainty intervals; avoid mining hundreds of tiny slices and treating the largest apparent loss as a real effect. Sources: Stanford Domino overview, https://ai.stanford.edu/blog/domino/ ; SemSlicer (2024), https://arxiv.org/abs/2409.09261
5. Use a two-stage post-race review. Stage A is outcome-blind diagnostic reconstruction: freeze the prediction, feature snapshot, six tickets, odds snapshot and data-availability state; then compare predicted scenario probabilities and per-position probabilities with the official result. Stage B is video/incident review only for selected high-value cases where public footage or records are available. Do not revise the original prediction after seeing the outcome; annotate the explanation separately.
6. Separate “predictable miss” from “low-predictability incident” with evidence labels, not intuition. Suggested labels: pre-race signal overlooked; signal present but underweighted; wrong entry/course scenario; start distribution/tail miss; attack/defense interaction miss; first-turn execution deviation; motor/maintenance response uncertainty; external wake/contact/traffic; equipment/accident/retirement; data error/missingness; ambiguous/unknown. Allow multiple labels and confidence levels. A poor finish alone does not prove driver error or bad motor.
7. For video-based review, require observable evidence: line/trajectory residual, turn-entry or exit deviation, speed-loss/recovery anomaly, wake/traffic exposure, contact or equipment issue, and track/camera confidence. If broadcast perspective or occlusion prevents reliable assessment, label unknown. Do not infer a driver's intent or blame from finish position alone.
8. Build a miss ledger with one row per settled race: race/date/venue; frozen prediction ID and timestamp; predicted scenario distribution; realized official decision method and finish order (outcome-only); whether the exact order was in the 120-outcome candidate set and six tickets; probability assigned to actual order; main/backup miss type; data completeness; incident-review label; reviewer confidence; evidence/source; model version. Preserve immutable raw prediction records and append diagnostic annotations separately.
9. Analyze near misses separately: (a) winner right, 2nd/3rd swapped; (b) top-three set right, exact order wrong; (c) winner right, one of 2nd/3rd absent; (d) predicted top-three set missed one actual finisher; (e) winner wrong; (f) six tickets missed despite one high-probability exact order narrowly outside the cutoff. These categories suggest different fixes: ordering model, retention model, scenario mixture, or six-ticket selection. Do not reward a “near miss” as a hit, but use it to localize the failure.
10. Counterfactual ticket review must be carefully bounded. Calculate what would have happened if the realized exact order had been included, but do not use hindsight to claim the alternative policy was predictable. Alternative six-ticket policies must be replayed from pre-race probabilities and timestamps across the entire chronological sample, not selected manually after individual misses.
11. Report miss counts and rates with denominators, paired date/venue comparisons, and uncertainty intervals. For external incidents, report a separate descriptive proportion; do not simply remove those races from the headline evaluation, because incident exposure is part of real-world performance. A secondary “clean-race” analysis may be useful only if the incident label is independently defined and the full-sample result remains primary.
12. Evidence grade: A/B for general proper-score decomposition and error-slice methodology; C for proposed BOATRACE miss taxonomy until incident labels and predictive usefulness are independently tested. Research only; no production change.

Sources:
- Conditional decomposition of proper scores (2023), https://rmets.onlinelibrary.wiley.com/doi/10.1002/qj.4478
- Dimitriadis et al. (2024), *Evaluating probabilistic classifiers: The triptych*, https://ideas.repec.org/a/eee/intfor/v40y2024i3p1101-1122.html
- BMJ (2024), prediction model evaluation guide, https://www.bmj.com/content/386/bmj-2023-078276
- Stanford (2022), systematic error discovery with Domino, https://ai.stanford.edu/blog/domino/
- Yang et al. (2024), SemSlicer, https://arxiv.org/abs/2409.09261

## Batch 024 — Prioritizing model improvements by impact, repeatability, and fixability

1. Not all errors deserve equal engineering effort. The Angler research (CHI 2023) reports that practitioners use small targeted test sets to estimate an error's nature, scope and impact before prioritizing work; the study emphasizes quantitative summaries plus qualitative inspection rather than simply sorting by raw error count. Transferable lesson: create focused, reproducible test slices for each suspected boat-race failure mode before changing model logic. Source: Robertson et al. (2023), https://arxiv.org/abs/2304.05967
2. A useful error slice should be internally coherent: its races should fail for a similar reason, not merely share a high miss rate. InfEmbed formalizes coherence as a property of slice discovery, while CB-SLICE (ICML 2026) links systematic errors to interpretable concepts and prioritizes slices partly by misprediction coherence and effective sample size. For boat racing, “3-course makuri predicted, but course-1 survival repeatedly overestimated” is more actionable than “venue X has low hit rate” if the latter mixes unrelated scenarios. Sources: https://papers.nips.cc/paper_files/paper/2023/file/8278a2e5f9db8489cd908d20c43f1f87-Paper-Conference.pdf ; https://proceedings.mlr.press/v306/konforti26a.html
3. Prioritize a candidate improvement using a transparent scorecard, not a single leaderboard metric. Suggested dimensions: (a) frequency/exposure — how often does the failure occur? (b) severity — how much does it damage exact-ticket hit, ROI, drawdown or calibration? (c) coherence — do cases share one plausible failure mechanism? (d) fixability — is there a pre-race signal that could realistically address it? (e) evidence confidence — is the diagnosis supported by sufficient, independently labeled cases? (f) implementation/test cost — how much effort and data are required? Keep the dimensions visible; avoid hiding subjective weights inside one opaque score.
4. Estimate opportunity at the decision level. For each proposed fix, replay the full chronological test set using only pre-race information and compare against the unchanged baseline on identical races and the fixed six-ticket budget. A theoretical “recoverable miss count” is not a performance gain: it becomes a gain only if a pre-race rule or model change selects better tickets across the whole test set without hindsight. Measure paired changes in hit rate, net return/ROI, payout-tail contribution, drawdown, log loss/Brier and calibration.
5. Use a staged research funnel to conserve effort: (i) inexpensive summary and slice checks; (ii) targeted case review on a small blinded sample; (iii) hypothesis-specific feature/data audit; (iv) a minimal shadow experiment; (v) full chronological walk-forward and venue holdout; (vi) untouched confirmation window. Stop early when the failure is not coherent, data is unavailable before cutoff, sample size is too small, or a proposed fix has no plausible pre-race signal.
6. Distinguish model defects from irreducible or poorly observable incidents. External contact, severe wake interference, equipment failure and uncertain broadcast-camera evidence may explain a result but may not be predictable before the race. Track these cases for honest error accounting, but do not spend priority budget trying to “learn” an unobservable cause. Conversely, repeated errors in entry, ST tails, scenario probabilities, 2nd/3rd retention or ticket selection are more promising if pre-race data exists.
7. Prioritize by the bottleneck in the prediction pipeline. If the actual winner is usually in the top-three candidate pool but exact order is wrong, improve conditional 2nd/3rd distributions before broad racer-strength features. If likely exact orders are ranked well but omitted from the six tickets, investigate ticket selection/coverage. If the winner itself is often absent, investigate entry, start and first-turn scenario probabilities. If probabilities are poorly calibrated despite reasonable ranking, test calibration before replacing the base model. These are diagnostic routing rules, not assumed findings.
8. Avoid over-prioritizing rare high-payout misses. Longshot misses can have large single-race financial impact, but optimizing around a few exceptional dividends invites overfit. Evaluate contribution across the full sample, report top-1% payout dependence, and require repeated out-of-time evidence. Likewise, frequent low-severity errors may be less valuable than a less frequent but consistently fixable structural error.
9. Use uncertainty-aware ranking of candidate fixes. For each slice and proposed change, report effective sample size, confidence interval on baseline error and paired improvement, number of independent dates/venues represented, and whether effect persists in later windows. A high apparent gain with tiny n or one venue should be “investigate”, not “adopt”.
10. Recommended initial priority order to test (not a claim about measured gains): (A) data integrity and prediction-time leakage/availability; (B) winner/scenario miss rates; (C) 2nd/3rd conditional ordering and retention; (D) six-ticket coverage/role assignment; (E) calibration drift; (F) rare video-only incident explanations. Reorder this list only after the miss ledger and paired backtests show a different bottleneck.
11. Research-only governance: one hypothesis per experiment; freeze baseline and candidate versions; predeclare primary metric and guardrails; use identical settled race sets; maintain an untouched final holdout; no repeated tuning against that holdout; adopt only after stable improvement with uncertainty intervals and no unacceptable ROI/payout-tail trade-off.
12. Evidence grade: B for general ML error-prioritization and coherent slice-discovery methods; C for the proposed BOATRACE priority order until project-specific miss frequencies and replay gains are measured. Research only; no production change.

Sources:
- Robertson et al. (2023), Angler: prioritizing model improvements with targeted test sets, https://arxiv.org/abs/2304.05967
- Wang et al. (NeurIPS 2023), Error Discovery by Clustering Influence Embeddings, https://papers.nips.cc/paper_files/paper/2023/file/8278a2e5f9db8489cd908d20c43f1f87-Paper-Conference.pdf
- Konforti et al. (ICML 2026), CB-SLICE: Concept-Based Interpretable Error Slice Discovery, https://proceedings.mlr.press/v306/konforti26a.html
- Karlaš et al. (ICLR 2024), Data Debugging with Shapley Importance over ML Pipelines, https://proceedings.iclr.cc/paper_files/paper/2024/hash/ccdd1961dcd0245d9dadceccead0fad1-Abstract-Conference.html
- Yang et al. (ASE 2024), SemSlicer, https://doi.org/10.1145/3691620.3695033

## Batch 025 — Estimating latent racer ability separately from race circumstances

1. A finish position is an observation, not a direct measurement of skill. In boat racing, observed outcomes combine racer ability, actual course/entry, opponent field, motor condition, venue/water/weather, race grade and random incidents. A speedboat-racer study explicitly notes that motor performance and lane position affect outcomes alongside racer ability; motors are assigned by lot, which creates a useful but imperfect source of variation. This supports separating racer and motor effects rather than treating raw win rate as pure skill. Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC7670284/
2. Multi-competitor race outcomes can be modelled directly as ordered ranks. Glickman & Hennessy (2015) propose a Bayesian state-space rank-ordered logit model for multi-competitor sports: each competitor has latent ability that evolves over time (Gaussian random walk), while observed race ranks arise probabilistically from those abilities. It explicitly accommodates tied/non-finishing outcomes and offers an approximate filter for ongoing updates. This is a strong methodological match to six-boat ordered finishes, although BOATRACE-specific performance remains untested. Source: https://doi.org/10.1515/jqas-2015-0012
3. State-space rating should distinguish filtering from smoothing. Filtering estimates ability at the prediction date using only information observed up to that date; smoothing can use later observations to revise earlier estimates. Historical backtests must use filtered estimates only, otherwise future race results leak into past predictions. Duffield, Power & Rimella (2024) review online skill-rating methods and state-space inference for evolving sports abilities. Source: https://doi.org/10.1093/jrsssc/qlae035
4. A single overall racer score hides distinct abilities. Proposed latent dimensions: start execution (ST mean and tail risk), entry/course adaptability, first-turn/attack execution, turn/exit recovery, first-place conversion, and 2nd/3rd retention. Estimate each from outcome residuals or validated event labels after controlling race context; combine them only when predicting a specific scenario. This is a BOATRACE design hypothesis, not an established published effect.
5. Recommended race-level outcome model: latent performance utility = time-varying racer ability + actual-course/venue effect + motor residual + racer×course/venue interaction + pre-race condition features + race-level noise. For rank order, use Plackett–Luce / rank-ordered logit rather than treating 1st/2nd/3rd as independent binary labels. Add separate latent component models for ST, first-mark execution and retention if the data supports them.
6. Estimate motor contribution separately from racer ability. Use motor IDs across multiple users and user IDs across multiple motors; adjust for course, venue, opponent strength, grade and conditions. Motor assignment by lot can help identify motor effects in aggregate, but maintenance, non-random availability, racer adaptation and sample imbalance still need controls. Avoid attributing all within-meet performance to the racer or motor.
7. Use hierarchical partial pooling. Sparse racer×venue×course cells should shrink toward broader racer, course or venue estimates; new/low-start racers should carry wider uncertainty. Extreme raw rates based on a few starts should not become extreme skill ratings. Empirical Bayes and hierarchical sports metrics literature supports shrinkage as a way to reduce noise and improve stability, but the amount of shrinkage must be learned from BOATRACE data. Sources: https://vsokolov.org/html/664/bayes/qmd/bl.html ; https://www.degruyterbrill.com/document/doi/10.1515/jqas-2016-0098/html
8. Model change over time at more than one speed. Use a persistent baseline ability plus a faster recent-form state, each with its own process variance; allow uncertainty to grow during long absences and after structural breaks (class/rule/venue/measurement changes). Do not force every recent result to move the long-term rating sharply. Dynamic Bradley–Terry/state-space research provides precedent for time-varying skill, but the exact two-timescale specification is a project hypothesis. Sources: https://rss.onlinelibrary.wiley.com/doi/full/10.1111/j.1467-9876.2012.01046.x ; https://link.springer.com/article/10.1186/s40537-026-01486-6
9. Separate observed ability from confidence. Every rating should expose posterior mean, uncertainty interval, effective starts, recency and last-update date. Two racers with the same mean but different uncertainty should not be treated as equally reliable; uncertain ratings should be shrunk in downstream prediction and flagged.
10. Candidate features: racer_latent_overall_ability; racer_latent_start_skill; racer_latent_entry_adaptability; racer_latent_turn_execution; racer_latent_exit_recovery; racer_latent_win_conversion; racer_latent_top3_retention; racer_recent_form_state; racer_ability_uncertainty; racer_effective_starts; racer_days_since_start; motor_latent_residual; racer_course_venue_interaction; model_state_timestamp.
11. Validation sequence: (a) compare raw national/local/course rates with context-adjusted static residual ratings; (b) compare static rating with dynamic filtered rating; (c) compare one overall ability with separate component abilities; (d) test partial pooling for sparse cells; (e) compare rank-ordered probabilities and per-place marginals. Use chronological walk-forward and venue holdouts, report log loss/Brier/calibration, exact six-ticket hit, ROI/profit and uncertainty. Keep a final untouched date block.
12. Important failure modes: actual course or post-start data leaking into pre-race estimates; using smoothed future-informed states in backtests; confounding racer with motor/user assignment; treating a no-finish/incident as ordinary low skill; mixing class/era changes without break indicators; allowing tiny samples to create extreme ratings. Keep ambiguous incidents separate and preserve headline all-race evaluation.
13. Evidence grade: B for dynamic rank/state-space and hierarchical shrinkage methods in general sports analytics; C for BOATRACE transfer and the proposed component decomposition until chronological project tests confirm incremental value. Research only; do not replace production ratings without paired out-of-time evidence.

Sources:
- Racers’ attractive looks, popularity, and performance: https://pmc.ncbi.nlm.nih.gov/articles/PMC7670284/
- Glickman & Hennessy (2015), stochastic rank ordered logit model: https://doi.org/10.1515/jqas-2015-0012
- Duffield, Power & Rimella (2024), state-space online skill rating: https://doi.org/10.1093/jrsssc/qlae035
- Cattelan et al. (2012), dynamic Bradley–Terry modelling: https://rss.onlinelibrary.wiley.com/doi/full/10.1111/j.1467-9876.2012.01046.x
- Hierarchical sports metrics / empirical Bayes shrinkage: https://www.degruyterbrill.com/document/doi/10.1515/jqas-2016-0098/html
- Bayesian dynamic Bradley–Terry (2026): https://link.springer.com/article/10.1186/s40537-026-01486-6

## Batch 026 — Early detection of racer form changes without reacting to noise

1. Distinguish gradual drift from abrupt change. A racer may improve gradually through adaptation or recovery, while a sudden change may follow motor/parts work, class/term transition, injury/absence (if reliably documented), or a change in start risk. A single short-window spike cannot distinguish a real change from random variation. Use separate slow baseline and fast recent-state estimates, with explicit uncertainty.
2. Online change-point detection differs from retrospective segmentation: it may use only observations available up to the current prediction time. Offline methods that identify a historical break using future races are useful for research descriptions but must not feed past predictions. Survey source: Aminikhanghahi & Cook, “A Survey of Methods for Time Series Change Point Detection”, https://pmc.ncbi.nlm.nih.gov/articles/PMC5464762/
3. Bayesian Online Changepoint Detection (BOCPD) maintains a posterior distribution over run length (time since the last change) and updates it as each new observation arrives. This provides a probability-like signal for a new regime rather than a hard “form changed” label. Adams & MacKay (2007): https://www.cs.princeton.edu/~rpa/pubs/adams2007changepoint.pdf ; restarted variant: https://proceedings.mlr.press/v119/alami20a/alami20a.pdf
4. CUSUM-style sequential detectors accumulate evidence that a monitored statistic has shifted. They make the trade-off explicit: stricter false-alarm control generally delays detection; more sensitivity detects earlier but creates more false alerts. For a racer model, tune false-alert frequency and detection delay on historical chronological simulations rather than choosing a threshold by intuition. Sources: https://www.tandfonline.com/doi/full/10.1080/07474946.2023.2276170 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC5514354/
5. Monitor context-adjusted residuals, not raw finish ranks. Candidate streams: race-performance residual vs expected ability/course/opponents/motor; ST residual and tail-risk; exhibition dimension residuals vs own baseline; turn/exit residuals where reliable video/measurement exists. A raw 1st followed by 6th is not automatically “form collapse”; compare each performance with its expected difficulty and uncertainty.
6. Use multiple time scales: (a) persistent ability state (months/terms), (b) recent form state (last several comparable starts), (c) abrupt-change probability. Keep separate indicators for start execution, course response, turn/exit, first-place conversion and top-three retention. A shift in one component should not automatically lower every ability dimension.
7. Trigger a “watch” state before changing predictions. Suggested tiers: normal; watch (one signal moves); corroborated shift (two independent signal families agree); confirmed change (sustained out-of-time residual shift). Example: ST tail risk worsens and exhibition/turning residual worsens after a motor change. These are proposed operational tiers, not validated thresholds.
8. Event metadata helps explain but must not dictate the sign: motor replacement, parts change, racer change of motor, long absence, class transition, venue/measurement structural change. Do not assume a parts change improves or worsens performance. Use the event to reset/raise uncertainty or start a new comparison window, then wait for evidence.
9. Separate a change in mean from a change in variability. A racer may keep the same average ST but develop a heavier slow-start tail; mean-only monitoring misses this. Monitor mean/median residual, dispersion (MAD/IQR), upper quantiles and P(ST >= 0.20) separately. For outcomes, monitor both mean residual and calibration/error rate.
10. Reduce false alarms from sparse or dependent data. Consecutive races within a meet share motor, venue and conditions; do not treat them as fully independent evidence. Use effective sample size, meet/date clustering, partial pooling and cooldown/minimum-evidence rules. Avoid dozens of uncorrected parallel alerts across 24 venues and many racer dimensions.
11. Evaluate detectors on chronological replay: known simulated or independently annotated change periods; detection delay in starts/days; false alerts per racer-month or per 100 starts; missed changes; posterior calibration; and whether adding the alert/state improves downstream top1/top2/top3 probabilities, exact six-ticket hit, ROI/profit and drawdown. Compare fixed rolling windows, EWMA, CUSUM and BOCPD; use an untouched final period.
12. Critical leakage rule: an alert at race t may use only information timestamped before that race's prediction cutoff. If an exhibition measurement is only available shortly before start, it cannot explain a prior alert. Store alert timestamp, input snapshot, monitored dimension, baseline, evidence count, uncertainty and algorithm version.
13. Recommended use: initially use change detection as an uncertainty/risk flag or shadow feature, not as an automatic ability bonus/penalty. Promote it to prediction logic only if it improves chronological probability calibration and six-ticket economics without excessive false alarms or sacrificing profitable longshot coverage.
14. Evidence grade: B for general online change-point and sequential monitoring methods; C for boat-race transfer and the proposed signal combination until validated with racer-level chronological data. Research only; no production change.

Sources:
- Aminikhanghahi & Cook, 2017, survey of time-series change-point detection: https://pmc.ncbi.nlm.nih.gov/articles/PMC5464762/
- Adams & MacKay, 2007, Bayesian Online Changepoint Detection: https://www.cs.princeton.edu/~rpa/pubs/adams2007changepoint.pdf
- Alami et al., 2020, restarted Bayesian online change-point detector: https://proceedings.mlr.press/v119/alami20a/alami20a.pdf
- CUSUM online change-point detection and false-alarm/delay trade-off: https://www.tandfonline.com/doi/full/10.1080/07474946.2023.2276170
- Detecting changes in real-time data: https://pmc.ncbi.nlm.nih.gov/articles/PMC5514354/
- Online forecast inadequacy detection after structural breaks: https://onlinelibrary.wiley.com/doi/10.1111/jtsa.12843

## Batch 027 — Separating motor strength, racer extraction skill, and racer×motor compatibility

1. Motor quality and racer ability are distinct sources of performance. A peer-reviewed Japanese speedboat-racing study describes motor units as randomly assigned by lottery and notes that motor performance differences arise through maintenance and deterioration; both motor and lane conditions influence race outcomes. This supports treating motor identity/condition as a separate effect rather than attributing all results to the racer. Source: Yamamura et al. (2022), https://pmc.ncbi.nlm.nih.gov/articles/PMC7670284/
2. Random allocation creates a useful quasi-experimental structure, but not a license to assume every observed comparison is perfectly randomized. Check venue, motor-cycle, assignment timing, racer eligibility, race-programming and missingness; account for actual course and opponent strength. RIETI's 2024 study uses lottery-assigned motors to study early-career luck and reports that early favorable motor allocation was followed by persistent opportunity/performance differences over four years among male racers (69% more cumulative wins and 48% more cumulative earnings in the treated group). This is a career-path effect, not an estimate of the immediate effect of today's motor or an individual compatibility coefficient. Source: https://www.rieti.go.jp/jp/publications/summary/24030007.html
3. Three quantities must be estimated separately: (a) motor baseline quality — how the motor performs across different users after context adjustment; (b) racer extraction/adjustment skill — how much a racer tends to outperform their own expected baseline across motors; (c) compatibility — whether a particular racer performs unusually well or poorly with a motor/profile beyond the sum of the first two effects.
4. A suitable crossed-effects model is: race performance residual = global mean + racer effect + motor effect + venue/course/opponent/context effects + racer×motor interaction + meet-level state + noise. Because racers use multiple motors over time and motors are used by multiple racers, racer and motor are crossed rather than simply nested. Mixed-effects methods distinguish population-average effects from individual deviations and can include random slopes/interactions when supported by repeated observations. Method reference: https://allanhewitt.quarto.pub/mixed-effects-models-in-sport-data-analytics/
5. Do not estimate a racer×motor pair from raw win rate. First estimate expected performance using information available before the race: racer ability, actual course/entry probability, venue, grade, opponent strength, motor baseline, weather/water, and race phase. Aggregate residuals across starts, then estimate interaction with strong shrinkage toward zero. Sparse pairs should remain uncertain, not be labeled “相性抜群/最悪”.
6. “Extraction skill” should be estimated from a racer's adjusted residual across several different motors, not from one good motor stint. “Motor strength” should be estimated across multiple racers, not from one strong user. A racer's within-meet improvement after adjustment changes may reflect adaptation, maintenance, weather or opponent/course mix; do not assign it automatically to extraction skill.
7. Add a motor profile rather than only one scalar: start acceleration, straight extension, turn/drive, exit recovery, rideability/stability, and condition persistence. Estimate each dimension from standardized within-race/venue measurements and adjusted race residuals. Then compatibility can be dimension-specific: racer start profile × motor acceleration; racer turn/exit profile × motor turning/drive; racer style × motor straight/turn balance. Treat these as hypotheses until out-of-time tests show interaction value.
8. Track motor identity by venue and motor-cycle/version. Motor numbers are reused after replacement cycles; do not pool old and new cycles as the same physical motor. Record installation/cycle date, maintenance/parts changes, prior users, meet dates and available pre-race exhibition measurements. Motor baseline should reset or use a new identity at replacement.
9. Distinguish direct current-motor effect from accumulated career consequences of earlier luck. RIETI's finding implies early favorable assignments may affect later opportunities and risk-taking; a current ability rating may partly reflect this accumulated path. For present-race prediction, keep current latent skill and current motor state separate; for long-term development analysis, model career opportunity/experience as a separate mediator rather than treating it as an innate racer trait.
10. Candidate features: motor_latent_baseline_overall; motor_latent_acceleration; motor_latent_straight; motor_latent_turning; motor_latent_exit; motor_condition_change; racer_extraction_skill; racer_adjustment_residual_recent; racer_motor_interaction_overall; racer_motor_interaction_acceleration; racer_motor_interaction_turning; motor_cycle_id; maintenance_since_last_start; interaction_effective_sample_size; interaction_posterior_uncertainty.
11. Validation sequence: M0 racer/context baseline; M1 add motor main effect; M2 add racer extraction/adjustment skill; M3 add shrunk racer×motor interaction; M4 add dimension-specific motor profile interactions. Evaluate chronological walk-forward and venue/motor-cycle holdouts. Compare log loss/Brier/calibration for 1st/2nd/3rd and exact trifecta, six-ticket hit, ROI/profit, payout-tail contribution and drawdown. Check that interaction improves beyond motor-only and does not merely memorize repeat pairs.
12. Negative controls and robustness: shuffle motor IDs within valid venue-cycle/assignment strata; check whether estimated interaction disappears; compare random-effects and regularized fixed-interaction estimates; repeat excluding tiny pairs; test whether the same racer's estimated extraction skill persists across different motors. If compatibility estimates do not survive these tests, retain motor baseline only.
13. Evidence grade: B for separate motor/racer effects and the lottery-based natural-experiment setting; B for the RIETI career-luck result within its study scope; C for racer×motor compatibility and dimension-specific interactions until BOATRACE chronological tests validate them. Research only; no production change.

Sources:
- Yamamura et al. (2022), speedboat racing and motor/lane influences: https://pmc.ncbi.nlm.nih.gov/articles/PMC7670284/
- Koizumi (2024), RIETI, motor lottery and cumulative effects of early-career luck: https://www.rieti.go.jp/jp/publications/summary/24030007.html
- Mixed-effects models in sport analytics, crossed effects and random slopes: https://allanhewitt.quarto.pub/mixed-effects-models-in-sport-data-analytics/

## Batch 028 — Modelling the start-to-first-mark phase as interacting boats

1. The start and first turn should not be modelled as six independent racer scores. The relative outcome depends on coupled positions, speeds, trajectories and reactions: one boat's move changes the options and risks of adjacent boats. Research on competitive sailing starts describes paired boats as informationally coupled, co-adapting systems whose trajectories and starting positions emerge from interacting task, personal and environmental constraints. This is a useful conceptual analogy, not direct proof for six-lane BOATRACE starts. Source: Araújo et al. (2015), https://doi.org/10.1080/17461391.2014.928749
2. Japanese speedboat-racing research describes the premature-start system, the standby warm-up period and racers' ability to change their starting lane during pit-out. Therefore distinguish assigned boat number, predicted/actual entry course, and start-line position. The actual course is an outcome of pre-start decisions and must not be used as a pre-race feature unless it is genuinely observed before the prediction cutoff. Source: https://www.econstor.eu/bitstream/10419/161007/1/dp10384.pdf
3. Decompose the phase into three prediction states: (a) pre-start setup — likely entry, lane occupation, start profile and wind/current; (b) slit/start crossing — relative start timing, lateral position, speed/acceleration and line; (c) approach/first mark — overlap, inside/outside positioning, attack/defense, turn-entry angle and traffic/wake. Each state should update the probability distribution for the next state rather than collapse immediately to one deterministic scenario.
4. ST is not identical to start advantage. A faster ST can be offset by distance travelled, angle/line, speed at crossing, lateral placement, acceleration, wind/current and neighboring boats. Where physical tracking is unavailable, do not pretend ST alone measures all these components; use ST distribution as one signal and retain uncertainty for unobserved geometry/speed.
5. Represent relative features, not only absolute values: adjacent-lane ST difference and uncertainty; probability each boat obtains inside overlap; predicted lateral gap at first mark; outside boat's speed advantage; inside boat's defense/turning residual; attacker's first-turn execution residual; likely wake exposure. Interactions should be directional (attacker → target) and course-specific.
6. Build explicit first-mark scenarios: clean inside lead/escape; inside boat holds while outside overlaps; 2-course sashi opportunity; 2-course makuri attempt; 3-course makuri/makuri-sashi; outside attack with a follow-through boat; attack fails and creates congestion; no clear overlap with order preserved. Scenario probabilities must sum to one and be conditioned on information available before the start.
7. Model scenario transitions. For example: pre-start entry distribution → slit advantage distribution → first-mark overlap/line distribution → first-turn result distribution. A scenario can branch or fail: an outside attack may not complete; a failed attack may still alter the inside boat's line and allow a follower through. Avoid using winning-method labels as input; they are post-race outcomes used only for training labels/evaluation.
8. Use an interaction graph: six nodes (boats) and directed edges for adjacent-lane influence or likely attack/defense relationships. Edge attributes can include relative ST, likely overlap, attack style vs defense weakness, motor straight/turn balance, course geometry and wind/wake direction. Start with a small interpretable adjacent-pair model; a full graph neural network is not justified until a sufficiently large, well-labelled trajectory dataset exists.
9. The tactical importance of responding to opponents is supported by sailing agent-based simulations: strategies incorporating opponent behaviour outperformed strategies that did not in the study's simulated match-racing setting. This is a method analogy only; match racing has different rules and one-on-one dynamics, so its effect sizes must not transfer to BOATRACE. Source: https://research.chalmers.se/en/publication/531213
10. Video-derived geometry would improve observability if it can be acquired reliably: boat centroid/hull orientation, calibrated position, velocity, lateral separation, relative bearing, overlap duration, turn-entry angle, and track confidence. Without camera calibration and motion compensation, pixel positions/velocities are not physical distances/speeds. If automated public footage is unavailable, keep these as future research variables and do not create a manual-upload dependency.
11. Candidate features: predicted_entry_course_distribution; racer_start_time_residual_distribution; adjacent_lane_st_delta; start_acceleration_residual; start_line_lateral_position; first_mark_inside_overlap_probability; outside_attack_advantage; inside_defense_residual; attacker_target_interaction; first_mark_traffic_density; wake_exposure_probability; turn_entry_angle_residual; scenario_transition_probability; trajectory_observation_confidence.
12. Validation: (a) baseline using current course/ST/venue inputs; (b) add adjacent-pair interactions; (c) add scenario transitions; (d) add video geometry only if automatically available and independently labelled. Use chronological date splits and venue holdouts. Evaluate first-mark scenario calibration if labels exist, then 1st/2nd/3rd probabilities, exact trifecta probabilities, six-ticket hit, ROI/profit and payout-tail contribution. Compare against the same six-ticket budget and identical settled races.
13. Labeling rules: distinguish actual entry, start crossing, first-mark position and official winning method; do not infer first-mark order from final result. If no reliable first-mark annotation exists, mark unknown rather than fabricate it. For video labels, blind annotators to result/payout and record inter-rater agreement, occlusion and camera quality.
14. Evidence grade: B for coupled tactical decision-making in sailing and documented BOATRACE pre-start lane choice; C for proposed transfer to BOATRACE first-mark probabilities and interaction graph until direct race replay tests validate it. Research only; no production change.

Sources:
- Araújo et al. (2015), coupled trajectories and decision-making in sailing starts: https://doi.org/10.1080/17461391.2014.928749
- Speedboat racing in Japan, pre-start/pit-out lane changes: https://www.econstor.eu/bitstream/10419/161007/1/dp10384.pdf
- Lidström et al. (2022), agent-based match-racing start simulations: https://research.chalmers.se/en/publication/531213

## Batch 029 — Post-first-mark position transitions, 2nd/3rd retention, and overtake risk

1. Final rank alone does not reveal where a position change occurred. Separate the race into first-mark exit, backstretch, second-mark entry/exit, subsequent straights and final lap. For each boat, model both rank and inside/outside track position; two boats at the same rank can have very different vulnerability depending on their lateral line and turn-entry order.
2. A recent BOATEC aggregation (all 24 venues, Jan 2018–Dec 23 2026) reports, conditional on course 1 losing: when course 2 wins by sashi, course 1 is runner-up 62.8% and finishes 4th+ 18.8%; when course 3 wins by makuri, course 1 is runner-up 22.4% and 4th+ 56.5%; when course 3 wins by makuri-sashi, course 1 is runner-up 62.3% and 4th+ 23.5%; when course 2 wins by makuri, course 1 is runner-up 11.0% and 4th+ 72.4%. These are post-outcome conditional descriptions, not pre-race probabilities; use them as targets for scenario-conditioned retention modelling, not as direct betting rules. Source: https://boatec.jp/analysis/inside-loss
3. A separate Kyotei Log analysis (2024-01-01 to 2026-12-16; 72,279 races in its stated scope) reports among defeated course-1 boats: after a sashi win, course 1 was 2nd 52.3%, 3rd 20.1%, 4th–6th 27.6%; after makuri-sashi, 2nd 49.4%, 3rd 17.6%, 4th–6th 33.0%; after makuri, 2nd 21.2%, 3rd 21.8%, 4th–6th 57.0%. The denominator excludes some winning-method groups from the chart and must be checked before combining. Directionally this reinforces that “course 1 lost” is not one homogeneous failure state. Source: https://kyoteilog.com/kiji/i89/
4. Historical method-conditioned runner-up distributions (2014-04-01 to 2022-12-31, entry changes excluded) report for 2-course sashi winners: course 1 was second in 60% of 3,589 races; for 3-course sashi winners: course 2 was second in 36% of 563 races; for 4-course sashi winners: course 1 was second in 37% of 723 races. These are older conditional results and some cells are smaller; treat as priors to reproduce, not fixed rules. Source: https://hitsuzi-boatrace.com/race-trick-win-tendency/
5. A recent practitioner analysis argues that backstretch inside/outside position after the first mark, not just longitudinal gap, shapes second-mark passing opportunities; a boat that exits wide can expose an inside route, while an outside boat following an inside boat may face its wake. This is a plausible video-review hypothesis, not yet validated statistical evidence. Source: https://note.com/boatrace_yosoku/n/na9125b61b1b4
6. Another practitioner analysis recommends evaluating both first- and second-mark turning, hull attitude, turn-entry speed/angle and post-turn acceleration; repeatability across laps is more informative than one visually impressive turn. Treat as a feature-generation checklist, not proof of predictive lift. Source: https://note.com/boatrace_yosoku/n/nb03e2182f921
7. Define a transition matrix by state: P(next position/state | current rank, inside/outside lane, longitudinal gap, speed/turning residual, wake/traffic, venue, lap phase, racer skill, motor profile). Include “holds”, “gains one”, “loses one”, “loses multiple”, “retirement/incident” and “unknown”. Model transitions between mark exits rather than assuming final rank is fixed after the first turn.
8. Separate 2nd/3rd retention from overtaking ability. Retention features: inside track at exit, gap to follower, turn stability, acceleration after apex, low wake exposure, consistent second-mark line. Overtake features: speed/acceleration advantage, inside overlap, opponent's wide/unstable turn, clean water/line, ability to avoid wake. A racer may be good at one and average at the other.
9. Use multi-state or competing-risk models for the remainder of the race. At each mark, estimate probabilities of holding position, gaining, losing and incident; update after new observations. A hidden Markov / state-space approach can represent unobserved boat state (speed/line/handling) with observed positions and video features. Do not overcomplicate before enough timestamped labels exist; a discrete transition table with hierarchical shrinkage is the practical baseline.
10. Candidate features: first_mark_exit_rank; first_mark_exit_inside_outside; longitudinal_gap_to_ahead/behind; second_mark_entry_overlap; second_mark_exit_rank; backstretch_speed_residual; turn_entry_angle_residual; turn_speed_loss; exit_speed_recovery; wake_exposure; traffic_density; racer_position_hold_rate_adjusted; racer_overtake_rate_adjusted; course_scenario_retention_prior; lap_phase; tracking_confidence.
11. Data-label protocol: annotate positions at fixed landmarks (start line, first-mark exit, backstretch midpoint, second-mark entry, second-mark exit, final lap) with timestamps; record rank and lateral/inside-outside order separately. Use official results only for final outcome, not as a substitute for intermediate positions. Blind annotators to payout and model prediction; record occlusion, perspective and confidence; use multiple annotators on a sample to assess agreement.
12. Validation: compare (a) final-order model only, (b) add first-mark scenario-conditioned runner-up/third-place distributions, (c) add mark-to-mark transition probabilities, (d) add video geometry only if automated and calibrated. Chronological and venue holdouts; report transition log loss/calibration, top1/2/3 probabilities, exact trifecta, six-ticket hit, ROI/profit, payout-tail contribution and drawdown. Evaluate conditional slices only with adequate effective sample size and uncertainty intervals.
13. Critical leakage rule: official winning method (sashi/makuri etc.) is assigned after the event and cannot be a pre-race feature. It may define a retrospective diagnostic slice or target label only. Likewise, actual intermediate positions are available only after those landmarks; a pre-race forecast must predict their distribution, not use realized positions.
14. Evidence grade: B for repeated descriptive association between winning method and defeated inside boat's retention; C for practitioner video hypotheses and proposed mark-to-mark transition model until timestamped BOATRACE trajectory labels and walk-forward tests establish incremental value. Research only; no production change.

Sources:
- BOATEC, course-1 loss and runner-up/4th+ conditional distributions: https://boatec.jp/analysis/inside-loss
- Kyotei Log, course-1 finish position by winning method: https://kyoteilog.com/kiji/i89/
- Hitsuji Boat Race, historical method-conditioned runner-up distributions: https://hitsuzi-boatrace.com/race-trick-win-tendency/
- Kyotei Data Lab, backstretch inside/outside and second-mark hypotheses: https://note.com/boatrace_yosoku/n/na9125b61b1b4
- Kyotei Data Lab, first/second-mark turn and exit observations: https://note.com/boatrace_yosoku/n/nb03e2182f921

## Batch 030 — Building a joint six-boat finish-order probability model

1. Predicting a trifecta requires a joint ordered-finish distribution, not six independent “top-three scores”. For six boats there are 6! = 720 complete finish orders; the first-three exact orders are 6×5×4 = 120. A model should assign a coherent probability to each possible order, with total probability mass equal to one, and derive win/top2/top3 marginals from that same distribution.
2. Plackett–Luce (PL) is a useful transparent baseline for multi-competitor rankings. It models a ranking as sequential selections from the remaining field: probability of first place is proportional to each boat's positive worth, then second place is selected from the remaining boats, and so on. It naturally generates complete-order and partial-order probabilities. Sources: Turner et al., PlackettLuce package overview https://hturner.github.io/PlackettLuce/articles/Overview.html ; Glickman & Hennessy (2015) https://doi.org/10.1515/jqas-2015-0012
3. PL's main limitation for BOATRACE is its basic Luce/independence-of-irrelevant-alternatives structure: relative odds between two boats are assumed not to depend on which other boats are present in the choice set. But adjacent-lane attack, inside defense, wake, overlap and failed attacks create opponent-dependent interactions. Therefore PL should be a baseline, not assumed to be the final model. Test rank-ordered logit with covariates/interactions, scenario-mixture models, or transition-based models against it. Source for the PL choice-set assumption: https://link.springer.com/article/10.1007/s00180-020-00959-3
4. Recommended hybrid architecture:
   (A) Pre-race state encoder: latent racer abilities and uncertainty, entry-course distribution, ST distribution/tail risk, motor baseline/compatibility, exhibition dimensions, comments, venue/wind/tide, grade/series context.
   (B) Scenario model: probability of escape, 2-course sashi/makuri, 3-course makuri/makuri-sashi, outside attack/follow-through, failed attack/congestion, and calm order-preservation. Scenario probabilities must be based only on information available before the cutoff and sum to one.
   (C) Phase/transition model: conditional distributions for start/slit, first-mark exit, backstretch/second mark and later position changes; include attacker→defender and wake/traffic interactions.
   (D) Finish-order head: for each scenario and transition path, produce a joint ordered finish distribution. Use PL/rank-ordered logit as the simplest baseline, with interaction terms or a learned transition model where validated.
   (E) Mixture: final P(order) = sum_s P(scenario=s | pre-race data) × P(order | scenario=s, pre-race data). This preserves uncertainty across possible developments instead of committing to one guessed展開.
   (F) Ticket selector: rank 120 exact trifecta probabilities, combine with timestamped dividend/odds distributions and the six-ticket budget; keep probability estimation and ticket selection as separate modules.
5. Avoid a common mistake: independently estimate P(1st), P(2nd), P(3rd) then multiply them. Places are mutually exclusive and dependent; the same boat cannot occupy two places, and the probability of second depends on who wins. Derive marginals by summing the joint 120 exact-order probabilities instead.
6. A practical two-stage alternative when full 720 ranking data is too complex: estimate first-place probability for each boat; conditional on each possible winner, estimate second-place distribution among the remaining five; conditional on the first two, estimate third among the remaining four. This sequential factorization gives a coherent exact-order probability. It is conceptually aligned with PL, but conditional models can include scenario, opponent and position-transition interactions.
7. Keep outcome levels distinct: 1st/2nd/3rd marginal calibration; 120 exact trifecta calibration/ranking; six-ticket hit rate; economic return. Good top-three set prediction does not guarantee exact-order accuracy. Evaluate exact-order log loss/top-k coverage and six-ticket results separately.
8. Model comparison ladder: M0 current baseline; M1 static PL/rank-ordered logit with context-adjusted racer and motor strengths; M2 dynamic latent abilities; M3 scenario-conditioned finish-order distributions; M4 opponent-interaction and mark-to-mark transition model; M5 mixture of scenarios with uncertainty; M6 separate six-ticket EV/coverage selector. Add one layer at a time to identify incremental contribution and failure regressions.
9. Handle ties/non-finishers explicitly. Race models may need partial rankings or tie handling for non-finish/accident states; do not silently convert retirements or disqualifications into ordinary last-place skill observations. The PlackettLuce framework supports partial rankings and ties, while the Glickman–Hennessy state-space rank model explicitly discusses ties from non-finishing competitors. Sources: https://hturner.github.io/PlackettLuce/articles/Overview.html ; https://doi.org/10.1515/jqas-2015-0012
10. Calibration protocol: train ranking model on earlier dates; fit any probability calibration on a later disjoint window; evaluate on a final untouched window. Check probability mass sums to one, no duplicate/invalid orders, each boat's win/top2/top3 marginals sum correctly, and the 120 trifecta probabilities sum to one when considering only first-three orders.
11. Economic evaluation: compare all candidates on identical settled races and exactly six unique ¥100 tickets. Record hit rate, ROI/profit, payout distribution, top-1% payout dependence, drawdown and uncertainty intervals. Never choose a model solely by rank loss if it worsens six-ticket return; never choose solely by ROI if gains are driven by one exceptional payout.
12. Recommended near-term implementation: keep current production predictions unchanged; use exact-input shadow rows to test whether the existing probability outputs can be converted into a coherent joint ranking distribution. Start with PL/rank-ordered logit as baseline, then add scenario-conditioned 2nd/3rd transitions. The previously observed 180-row exact-input replay and zero settled joined rows means no performance adoption conclusion is possible until the minimum multi-date settled sample is available.
13. Evidence grade: B for ranking distributions and dynamic rank-ordered models in sports; C for the proposed BOATRACE hybrid architecture and its incremental value until chronological shadow tests validate it. Research only; no production change.

Sources:
- Turner et al., PlackettLuce ranking model overview: https://hturner.github.io/PlackettLuce/articles/Overview.html
- Glickman & Hennessy (2015), stochastic rank-ordered logit model: https://doi.org/10.1515/jqas-2015-0012
- Turner et al. (2020), Modelling rankings in R: https://link.springer.com/article/10.1007/s00180-020-00959-3
- Glickman & Hennessy preprint: https://www.glicko.net/research/multicompetitor.pdf

## Batch 031 — Probability-to-ticket conversion under pari-mutuel payout uncertainty (2026-12-25)

Purpose: connect the joint finish-order probabilities from Batch 030 to a six-ticket portfolio without confusing a high hit probability with a positive expected return. Research only; no production change.

1. Separate the prediction layer from the purchase layer. The ranking model estimates probabilities for the 120 ordered first-three outcomes. A ticket selector then uses those probabilities plus a time-stamped distribution of likely dividends. Do not let payout chasing rewrite the underlying race probabilities.
2. For a ¥100 trifecta ticket i, let p_i be the model probability of that exact ordered finish and D_i the gross dividend per ¥100 if it wins. If the dividend were known and stable, its expected gross return contribution would be p_i × D_i; for six distinct tickets with equal ¥100 stakes, total expected return is the sum over the six tickets, and expected net profit subtracts ¥600. This is only a baseline calculation: in a pari-mutuel pool, the final dividend is not fixed when the bet is placed.
3. Treat D_i as a random variable conditional on the snapshot time, current pool/odds, ticket combination and remaining time to close. The more correct expression is E[payout_i] = p_i × E[D_i | information available at decision time], with uncertainty bands or quantiles for D_i. Do not substitute the final realized dividend into a pre-race decision replay; that is future information leakage.
4. Pari-mutuel payouts are pool-dependent: money is pooled, deductions are applied, and winning tickets share the remaining pool. The final price depends on the distribution of all bets, including bets placed after the snapshot. Thus a displayed current dividend is an estimate, not a guaranteed executable return. Sources: Ottaviani & Sørensen (2009), “Surprised by the Parimutuel Odds?”; Handbook of Sports and Lottery Markets discussion of pari-mutuel pool shares and takeout.
5. Build a payout forecast from repeated pre-close snapshots, where available: record timestamp, each trifecta combination's displayed odds/dividend, pool totals or available market indicators, and minutes to close. Fit a simple baseline first (last snapshot carried forward / time-to-close bucket / recent change rate), then test whether a richer model improves out-of-time payout error. Keep unavailable pool information explicitly missing; do not infer it.
6. Market odds can be a useful information source, but not ground truth. Compare model probabilities against market-implied probabilities only after accounting for the pari-mutuel structure and takeout. For fixed-odds markets, normalized inverse odds can be a probability estimate under assumptions; this normalization does not transfer mechanically to Japanese pari-mutuel trifecta dividends. Research comparing market-efficiency tests finds normalized probabilities preferable to raw inverse odds for the tested fixed-odds setting. Sources: Sports Economics Review (2024), “Comparing two methods for testing the efficiency of sports betting markets”; Štrumbelj (2014), “On determining probability forecasts from betting odds.”
7. Shrink uncertain model probabilities toward a market baseline only if chronological validation shows better calibration and ticket performance. A tunable blend p*_i = w p_model_i + (1-w) p_market_i can be tested, but w must be learned on past dates only, with separate evaluation by venue, odds band and time-to-close. Never assume market consensus is always superior, especially for low-liquidity combinations.
8. Six-ticket selection should be multi-objective, not simply “take the six largest p_i” or “take the six largest p_i × displayed dividend.” Candidate policies to compare: (A) six highest p_i (hit-rate baseline); (B) six highest conservative expected-return estimates; (C) probability coverage subject to minimum expected-value constraints; (D) hybrid portfolio with a core of higher-probability tickets plus a limited number of value/longshot tickets. Preserve the existing main-three / backup-three reporting format, but evaluate the combined six-ticket portfolio and each group separately.
9. Define a conservative value score using a lower confidence bound for expected dividend, not just the point estimate: score_i = p_i × Q_low(D_i), where Q_low is a predeclared lower payout quantile. This penalizes combinations whose apparent value depends on unstable late pool movement. Also report the point-estimate EV and payout uncertainty so the conservative score is interpretable, not a hidden arbitrary penalty.
10. Avoid double-counting overlapping tickets. Six combinations may share the same first-place axis or depend on the same race scenario; their hit events are mutually exclusive for exact trifecta outcomes, but their failure modes can be highly correlated through the scenario. Measure portfolio scenario coverage: sum probability mass of selected orders overall and by escape/sashi/makuri/outside-attack/congestion scenario. A portfolio with the same nominal coverage may be more fragile if nearly all tickets require one narrow scenario.
11. Evaluate on identical settled races with frozen decision-time snapshots and six unique ¥100 tickets (¥600 total). Record: six-ticket hit rate; main-three and backup-three hit rates; expected gross return at decision time; realized gross return; ROI/net; payout error; calibration; scenario coverage; share of profit from top 1% payouts; maximum drawdown; and confidence intervals. Include a no-bet/skip option in research when all six choices fail a predeclared value or uncertainty threshold; report race coverage separately so skipping cannot artificially inflate hit rate.
12. Use walk-forward evaluation by date. At each historical decision time, expose only information then available; freeze model probabilities, market snapshot and predicted payout distribution; select tickets; then reveal final result and dividend. Fit payout models, market blending weights and thresholds only on earlier data. Include a strict timestamp audit to prevent late odds/result leakage.
13. Adoption gate: a selector must improve the intended metric on multiple later date blocks, retain acceptable hit rate, and show that ROI gains are not driven by one or two extreme payouts. Report paired differences versus the current six-ticket baseline with uncertainty intervals. A higher simulated EV alone is not proof of realized profit; until adequate settled multi-date evidence exists, retain shadow-only status.
14. Practical staged implementation: first persist timestamped trifecta odds/dividend snapshots and the exact six selections; second establish payout forecast baselines; third compare A–D ticket policies on the same frozen probabilities; fourth test conservative payout quantiles and scenario coverage; only then consider any live selector change. If historical snapshots are unavailable, mark the payout-risk analysis untestable rather than backfilling final dividends.

Evidence grade: B for the general pari-mutuel pool mechanics and the need to distinguish market prices from objective probabilities; C for the proposed six-ticket payout-aware selector until BOATRACE-specific timestamped snapshots and walk-forward results exist.

Sources:
- Ottaviani & Sørensen (2009), “Surprised by the Parimutuel Odds?”, American Economic Review: https://doi.org/10.1257/aer.99.5.2129
- Handbook of Sports and Lottery Markets, pari-mutuel pools, takeout and market shares: https://bettingbooks.org/books/Handbook-of-Sports-and-Lottery-Markets.pdf
- “Comparing two methods for testing the efficiency of sports betting markets” (2024): https://www.sciencedirect.com/science/article/pii/S2773161824000193
- Štrumbelj (2014), “On determining probability forecasts from betting odds”: https://doi.org/10.1016/j.ijforecast.2014.02.008
- Ichinomiya (2006), “Power-law distribution in Japanese racetrack betting”: https://doi.org/10.1016/j.physa.2005.12.027

## Batch 032 — Timestamped odds snapshot protocol and payout forecast evaluation (2026-12-25)

Purpose: specify the minimum data and tests needed to learn whether pre-close trifecta dividend movement adds actionable information. Research only; no production change.

1. Store snapshots as immutable observations, not overwritten “latest odds”. One row per race × snapshot time × trifecta combination. Preserve race date, venue, race number, official race identifier if available, snapshot timestamp with timezone, minutes-to-close estimate, combination (ordered 1st-2nd-3rd), displayed odds/dividend and unit, source endpoint/page, retrieval status, and whether the value is missing, stale, suspended or estimated.
2. Store race-level context alongside, or in a linked table: scheduled start, actual start if later known, field size, scratched/non-starters, pool totals or other market-size fields only when actually published, and source timestamps. Never fill missing pool totals or odds by inference. Record schema/version and retrieval time so parser changes can be audited.
3. Use a fixed snapshot schedule as a starting point, not as a claim about an optimal frequency: e.g. 30, 15, 10, 5, 3 and 1 minutes before scheduled close/start, plus the latest available pre-close observation. If the source only updates irregularly, retain every observed timestamp and mark the schedule deviation. Do not fabricate snapshots by copying the same stale quote into several time buckets.
4. Capture both a broad market view and selected-ticket detail if the source makes them available. Full 120 ordered trifecta combinations per snapshot is preferable for distribution-level tests. If collection/storage limits require a subset, retain all six model-selected tickets plus a reproducible sample of unselected combinations and explicitly mark that market coverage is incomplete; never treat the subset as a complete probability distribution.
5. Distinguish odds from dividends. Store the source's exact field name and unit; document whether it is an estimated gross payout per ¥100, odds multiple, or another representation. Apply any conversion only in a versioned derived field, preserving the raw value. Check a sample manually against the official display before using the data.
6. Snapshot quality checks: race key uniqueness; monotonic timestamps; valid ordered combinations with three distinct boats; nonnegative numeric values; expected coverage count; no post-close observations in decision features; quote age; impossible jumps; duplicate payloads; and missingness by venue/time bucket. A missing or stale quote is a state, not a zero.
7. Build simple payout baselines before complex models: (A) last valid pre-decision snapshot carried forward; (B) same time-to-close bucket historical median; (C) time-to-close bucket plus current level and recent percentage/log change; (D) a regularized model with venue, combination market share proxy and pool-size fields only if reliably observed. Compare on later dates; retain a no-change baseline.
8. Treat payout forecast as a distribution, not just a point. Report median, lower and upper quantiles, interval coverage and interval width. Evaluate log/absolute error on a stable transformed scale (e.g. log dividend) because raw payout errors are highly skewed; also report errors in yen so operational impact remains interpretable. Handle missing or censored values explicitly.
9. Separate three tasks: (i) forecast the displayed pre-close estimate at a later timestamp; (ii) forecast final dividend at the close using only earlier snapshots; (iii) estimate expected return for a selected ticket. Success on (i) does not prove (ii), and success on (ii) does not prove a profitable ticket policy.
10. Compare each snapshot horizon separately: 30/15/10/5/3/1 minute and “latest available before close”. Use paired race samples where possible. Do not pool different horizons as if they were independent observations. Report whether a later snapshot improves forecast error and whether it leaves enough practical time for a decision.
11. For final dividend forecasts, compare against the last pre-close displayed estimate and simple historical bucket baselines. Report MAE/median absolute error, log-scale MAE, quantile loss, prediction-interval coverage, and calibration of any predicted payout distribution. For ticket decisions, add expected-return error and portfolio-level realized ROI; these are separate scorecards.
12. Odds movement features should be descriptive until validated: log change between snapshots, slope/velocity, acceleration, volatility/range, late-vs-early movement, and change relative to venue/time-to-close historical norms. A movement can reflect information, pool size, bettor composition or noise; do not label it “informed money” without independent evidence.
13. Published pari-mutuel research warns that interim odds are snapshots of cumulative wagers while final odds determine payouts; one 2025 working paper on JRA data examines whether late trajectories add information, but reports that much of the apparent relation is in-sample and ex-ante predictability from information available five minutes before start is limited. Therefore, test trajectory features out-of-time and do not assume a late plunge is a profitable signal. Source: https://www.mdc.e.u-tokyo.ac.jp/wp/wp-content/uploads/2025/09/UTMD-093.pdf
14. Research on fixed-odds sportsbook line movement finds forecast reliability need not improve monotonically as start time approaches; however, this is a different market structure and should be used only as a warning against assuming “closer is always better”, not as direct evidence about BOATRACE. Source: Simon (2023), https://doi.org/10.1287/mnsc.2022.00456
15. Probability forecast evaluation must remain separate from payout evaluation. Use proper scoring rules such as multiclass Brier score and log loss for finish-order probabilities; check calibration by probability band and scenario. Use payout quantile loss/interval coverage for dividend forecasts. Use ROI, hit rate, drawdown and payout concentration for the final six-ticket portfolio. Do not collapse these into one opaque score.
16. Strict replay protocol: freeze the model probability vector and all available odds snapshots at a declared decision timestamp; generate exactly six unique tickets; store the six combinations and predicted dividend distributions; then reveal final result and dividend. Exclude snapshots after the declared decision time. Use chronological walk-forward blocks, and report paired differences on the same settled races.
17. Minimum operational recommendation: implement append-only snapshot storage and quality auditing first. If the data source does not expose historical snapshots, collect prospective snapshots going forward; do not reconstruct them from final dividends. If reliable automated collection cannot be achieved, omit the odds-trajectory feature rather than burdening the user with repetitive manual screenshots.
18. Adoption gate: require improved out-of-time payout forecast quality and an independent improvement in the intended six-ticket metric across multiple date blocks, without a material hit-rate collapse or profit concentration in a few extreme payouts. Otherwise keep the feature as descriptive research only.

Evidence grade: B for the distinction between interim and final pari-mutuel odds and the need for time-stamped evaluation; C for the exact BOATRACE snapshot schedule and whether trajectory features improve ticket outcomes until prospective shadow data are collected.

Sources:
- University of Tokyo working paper (2025), “Are Final Market Prices Sufficient for Information Aggregation? Evidence from Last-Minute Dynamics in Parimutuel Betting”: https://www.mdc.e.u-tokyo.ac.jp/wp/wp-content/uploads/2025/09/UTMD-093.pdf
- Simon (2023), “Inefficient Forecasts at the Sportsbook: An Analysis of Real-Time Betting Line Movement”: https://doi.org/10.1287/mnsc.2022.00456
- Štrumbelj (2014), “On determining probability forecasts from betting odds”: https://doi.org/10.1016/j.ijforecast.2014.02.008

## Batch 033 — Detecting genuine racer-form changes versus noise (2026-12-25)

Purpose: design a racer-specific longitudinal form monitor that distinguishes persistent ability/condition shifts from ordinary race-to-race variation. Research only; no production change.

1. Do not define “form” as a raw recent win rate or a short moving average. Estimate each racer's expected performance conditional on context, then monitor the residual: observed performance minus expected performance for that course, class/period, venue, field strength, motor, weather and race role. Otherwise a run of easier courses or better motors can masquerade as a form change.
2. Build a stable individual baseline with partial pooling. A racer with few recent starts should be shrunk toward their longer-term and population/peer baseline; a racer with many observations can have a more individualized estimate. Avoid abrupt conclusions from one or two races.
3. Track multiple outcomes separately rather than collapsing them immediately: start timing / ST rank and false-start risk; first-mark entry and exit position; escape/attack success conditional on opportunity; top-two/top-three retention; execution-error and recovery indicators; and finish-order residual. This helps locate *which skill or phase* changed.
4. Use context-adjusted residuals and their uncertainty. A Bayesian hierarchical longitudinal model can estimate a latent racer state that evolves over time, while accounting for measurement noise and differing observation counts. Sport-performance research illustrates hierarchical Bayesian trajectories with athlete-specific smooth trends, seasonal effects and heteroskedastic errors; transfer to BOATRACE is a modeling hypothesis, not validated evidence. Source: https://link.springer.com/article/10.1007/s10260-022-00656-z
5. Represent the latent state as at least two timescales: a slowly changing baseline/ability component and a faster temporary condition component. One possible state-space form is ability_t = ability_(t-1) + small drift, temporary_form_t = rho × temporary_form_(t-1) + innovation. Estimate persistence and noise from historical data rather than fixing arbitrary decay windows. Include period/age development separately so long-run improvement is not confused with short-lived form.
6. Add change-point probability rather than a binary hot/cold label. Estimate P(change point at current observation | history) or P(latent state shift exceeds a meaningful threshold | history). A multivariate online change-point framework has been developed for repeated sports-activity measurements, accounting for serial dependence and cross-metric dependence; it is a methodological reference, not a ready-made BOATRACE model. Source: https://doi.org/10.1214/22-AOAS1724
7. Compare the current observation to the racer's own expected variability. A one-unit change may be important for a consistent racer but ordinary for a volatile racer. The 2025 individual-athlete Bayesian monitoring preprint demonstrates probabilistic comparison of serial changes against an individualized meaningful-change threshold and recommends displaying uncertainty rather than a simple yes/no flag. It is a preprint and its thresholds must not be copied directly into racing. Source: https://doi.org/10.1101/2025.09.22.25336149
8. Use persistence and independent corroboration. A tentative state shift should strengthen when it repeats across multiple races and/or appears in independent indicators (e.g. start consistency plus first-mark execution). Correlated metrics from the same race phase should not count as independent confirmation. A single exceptional result should usually produce “watch” rather than “confirmed shift”.
9. Separate racer state from equipment and external state. Track motor ID, motor replacement/maintenance, propeller/parts changes if reliably recorded, boat assignment, course, venue, weather, tide and field. Estimate racer × motor compatibility separately. If performance improves only with one motor or venue, do not generalize it to the racer's global form.
10. Use missingness and data quality as model inputs/flags. Missing exhibition data, uncertain ST extraction, incomplete video coverage or changed source definitions should widen uncertainty or suppress the alert; never interpret missing values as poor performance. Version every feature and retain source timestamps.
11. Distinguish positive and negative shifts and their practical size. Report posterior probability of meaningful improvement, meaningful deterioration and no practically important change, along with estimated magnitude and interval. Avoid arbitrary “hot” labels without showing the baseline and uncertainty.
12. Guard against regression to the mean and multiple testing. If hundreds of racers are monitored every day, some will show extreme short-term residuals by chance. Use hierarchical shrinkage, calibrated alert thresholds, false-discovery monitoring or a predeclared alert budget; validate the alert rate on historical stable periods.
13. Evaluate alerts prospectively in walk-forward replay. At each date, fit/update only with prior races; generate the racer-state estimate and alert; then assess whether the alert predicts later context-adjusted performance over fixed horizons (e.g. next 3/5/10 starts). Compare against simple baselines: long-term mean, recent weighted mean, and exponentially weighted residual average. Choose horizons before examining test outcomes.
14. Evaluate by calibration and usefulness, not just detection count: probability calibration for future improvement/deterioration; precision/recall at predeclared alert thresholds; lead time; false alerts per racer-month; persistence; and incremental effect on race prediction log loss, ranking calibration, six-ticket hit rate and ROI. A form alert is useful only if it adds predictive value beyond existing features.
15. Test subgroup reliability: experienced vs developing racers, high- vs low-volume racers, course specialists vs generalists, different venues and classes/periods. A method that works only for high-volume racers must abstain or widen uncertainty for sparse profiles.
16. Proposed output state machine: “no material shift” when posterior evidence is weak; “watch” after one unusual observation or moderate probability; “provisional improvement/deterioration” after stronger evidence; “confirmed persistent shift” only after predeclared repeated corroboration. Exact probability thresholds and minimum counts must be learned/calibrated on chronological validation, not selected to make historical examples look good.
17. Implementation sequence: first build context-adjusted per-racer residual history; next add a shrunk dynamic state estimate; then add online change-point probability; finally test whether state features improve the joint finish-order model and six-ticket policy. Keep raw recent form as a baseline for comparison.
18. Adoption gate: no form feature enters production solely because it identifies visually convincing streaks. Require out-of-time improvement in probability calibration or race prediction and no material deterioration in hit rate/ROI; report effect by sample size and racer subgroup. Until then, research-only.

Evidence grade: B for individual longitudinal monitoring, hierarchical trajectories and probabilistic change-point methods in sports/serial data; C for their transfer to BOATRACE racer form and any resulting betting improvement.

Sources:
- Bayesian GARCH modelling of functional sports data (shot-put athlete longitudinal performance): https://link.springer.com/article/10.1007/s10260-022-00656-z
- Stival, Bernardi & Dellaportas (2023), “Doubly-online changepoint detection for monitoring health status during sports activities,” Annals of Applied Statistics: https://doi.org/10.1214/22-AOAS1724
- “Did a true change occur? Improving analytical decisions for serial performance testing in sport” (2025 preprint): https://doi.org/10.1101/2025.09.22.25336149
- Hopkins (2017), “A Spreadsheet for Monitoring an Individual's Changes and Trend”: https://sportsci.org/2017/wghtrend.htm

## Batch 034 — Time-varying racer × motor compatibility (2026-12-25)

Purpose: distinguish a motor's general quality from how well a particular racer extracts its performance, and test whether compatibility persists or changes over time. Research only; no production change.

1. Separate three effects: racer baseline ability, motor baseline quality, and racer × motor compatibility. A strong motor can improve many racers' outcomes; a skilled racer can perform well on many motors; compatibility is the extra effect specific to that pairing. Do not credit all strong outcomes to the motor or all to the racer.
2. Use a crossed hierarchical model where possible: outcome = context + racer effect + motor effect + racer×motor interaction + time-varying state + residual. Partial-pool sparse pairings toward zero interaction; do not rank a pairing from one or two starts. Mixed-effects models are widely recommended for repeated, imbalanced sport data because athlete, team and match effects can all contribute to variation. Source: https://pubmed.ncbi.nlm.nih.gov/35894986/
3. Treat motor identity and history as essential keys. Store motor number/ID, assigned racer, race date, venue, maintenance/parts-change events if available, replacement/retirement and the date the motor entered service. A motor's “form” may shift after maintenance, parts replacement, break-in or prolonged use; if event data are missing, uncertainty must widen.
4. Decompose motor performance into measurable components instead of one aggregate score: acceleration/伸び, 出足, 回り足, exhibition time and position, start response if available, and observed race-phase outcomes. Keep source definitions and measurement timing; exhibition values and race outcomes are not interchangeable.
5. Model extraction, not just raw finishing rank. Compare a racer's observed phase performance against the expected performance of that motor under similar course, venue and conditions. If the same motor repeatedly performs above its pooled baseline with one racer but not others, that is evidence for a possible compatibility effect, not proof until confounding and sample size are addressed.
6. Account for assignment selection. Better racers may receive or select particular motors, and motor assignment may be non-random. Include racer skill, class/period, venue, course, race date, field strength, motor age and observed assignment process where available. Use within-racer changes across motors and within-motor changes across racers as complementary evidence; neither alone fully removes confounding.
7. Use time-varying compatibility rather than assuming a permanent pairing advantage. A dynamic interaction state can evolve gradually, with possible resets at motor maintenance/parts changes or racer form changes. Compare static interaction, slowly drifting interaction and event-reset interaction models using chronological holdouts.
8. Distinguish “motor improved” from “racer learned to extract motor”. If several different racers improve after a motor maintenance event, a motor-state change is plausible. If only one racer improves on that motor while its pooled performance stays stable, a pairing/extraction effect is more plausible. These are diagnostic patterns, not causal conclusions without a stronger design.
9. Include environmental and venue interactions. Motor response can depend on water/wind/current/tide and course/venue geometry; a pairing may be effective only under certain conditions. Estimate racer×motor×venue or racer×motor×condition effects only when sample size supports them; otherwise use regularized partial pooling and report uncertainty.
10. Use race-video or telemetry observations only when consistently available and timestamped. Motorsport research emphasizes that driver performance depends on adapting to vehicle response, controlling instability and reproducing inputs over time; vehicle and driver should be treated as an interacting system rather than independent scorecards. This is conceptual support from car racing, not direct empirical evidence for boat racing. Sources: https://www.sciencedirect.com/science/article/pii/S1369847821001005 ; https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01294/full
11. Avoid a naive “motor win rate by racer” table as the final model. It is useful for descriptive inspection but vulnerable to low sample size, selection, course mix and opponent strength. Show raw counts, uncertainty intervals, adjusted pairing estimate and the motor's overall baseline together.
12. For each racer×motor pairing, display: starts; venues/courses represented; observed and adjusted performance; posterior interaction estimate and interval; evidence count; time since last maintenance/event; whether the pairing effect is stable, improving, deteriorating or unknown. Sparse pairings should explicitly say “insufficient evidence”.
13. Test predictive value on future races, not historical fit. At each race date, estimate racer, motor and pairing effects using only prior data; compare baseline racer+motor model against a model adding the pairing interaction. Evaluate joint finish-order log loss/Brier score, calibration, six-ticket hit rate and ROI on identical races.
14. Use ablation and negative controls. Remove motor main effect, racer main effect, pairing interaction and event reset one at a time. Check whether “compatibility” also appears for randomly permuted motor IDs or future motor assignments; such placebo effects indicate leakage or confounding.
15. Practical staged build: (A) normalize motor identity and service history; (B) calculate context-adjusted motor baseline; (C) estimate racer baseline independently; (D) add shrinkage-based racer×motor interaction; (E) add dynamic drift/maintenance reset only if it improves out-of-time prediction. Keep current motor top-rank feature as a simple benchmark.
16. Adoption gate: only promote pairing features if they improve out-of-time probability calibration or ranking and six-ticket performance across multiple date blocks, remain stable under venue/course subgroup checks, and are not driven by a few high-volume pairings. No causal claim or production update from descriptive correlations alone.

Evidence grade: B for mixed-effects modeling of repeated/imbalanced sports data and the general driver–vehicle interaction principle; C for racer×motor compatibility and its temporal dynamics in BOATRACE until validated on sufficiently dense pairing histories.

Sources:
- “The Utility of Mixed Models in Sport Science: A Call for Further Adoption in Longitudinal Data Sets” (2022): https://pubmed.ncbi.nlm.nih.gov/35894986/
- Doubek, Salzmann & de Winter (2021), “What makes a good driver on public roads and race tracks? An interview study”: https://www.sciencedirect.com/science/article/pii/S1369847821001005
- “The Racer's Mind—How Core Perceptual-Cognitive Expertise Is Reflected in Deliberate Practice Procedures in Professional Motorsport” (2018): https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01294/full
- Braghin et al. (2008), “Race driver model”: https://doi.org/10.1016/j.compstruc.2007.04.028
- “Precision Sports Science: What Is Next for Data Analytics for Athlete Performance and Well-Being Optimization?” (2024): https://www.mdpi.com/2076-3417/14/8/3361

## Batch 035 — Opponent-specific interaction and tactical matchup effects (2026-12-25)

Purpose: model how the other five entrants change a racer's tactical opportunity and outcome, beyond independent racer strength. Research only; no production change.

1. Avoid a static head-to-head win-rate table as the main feature. Boat races are six-way, role- and course-dependent contests; two racers may rarely meet in comparable lanes, motors, venues or field strength. Raw pairwise records confound ability, assignment and opportunity.
2. Represent each race as a directed interaction graph: nodes are boats/racers with pre-race attributes; edges encode how one boat can constrain, pressure, cover, block, follow or create a wake/space opportunity for another. Edge effects should depend on relative course, entry, start distribution, motor response, style and expected first-mark route. Keep edge direction because “A pressures B” need not equal “B pressures A”.
3. Estimate pairwise effects conditionally, not as universal rival labels. For each racer pair, learn only whether the interaction changes under a specified context (e.g. inside escape boat vs adjacent outside makuri threat, or inside boat with slow ST vs sashi-capable second boat). Use strong shrinkage toward zero for sparse pair/context combinations.
4. Treat the six-boat finish order as a joint outcome. Pairwise probabilities need not be mutually consistent: A may be favored over B, B over C, and C over A. Intransitive pairwise models such as Pairwise-Elo explicitly allow opponent-specific advantages, but a BOATRACE adaptation must still generate a coherent six-boat ranking distribution rather than independently multiplying pair scores. Source: https://doi.org/10.1515/jqas-2025-0150
5. Include race context in matchup models. Research on context-aware pairwise prediction shows that weather or other context can modify matchup outcomes rather than simply shifting a player's global strength. For BOATRACE, candidate context includes course/entry, venue, wind/current/tide, start gap, motor state, exhibition and scenario. Source: Chen & Joachims, “Predicting Matchups and Preferences in Context”: https://www.cs.cornell.edu/~tj/publications/chen_joachims_16b.pdf
6. Focus on tactical opportunity chains: outside boat's start/acceleration creates an attack threat; adjacent inside boat may defend or be forced to widen; a second-course boat may gain a sashi window; the attack may succeed, stall or create congestion; boats behind may benefit from the opening or lose speed in disturbed water. These are hypotheses to encode as scenario transitions, not deterministic rules.
7. Model relative geometry/role, not just racer identity. Useful pre-race relations include adjacent lanes, one-lane separation, inner/outer role, likely attack boat, likely defender, potential sashi boat, and boats likely to follow the same line. Identity-specific interaction should be added only after role-based effects are established.
8. Distinguish direct matchup effect from common-opponent effects. If A often beats B because both repeatedly face a weak C in different contexts, naive head-to-head summaries can mislead. Estimate conditional effects using the full field strength and opponent configuration, and validate on future races.
9. Use a staged architecture: (A) independent context-adjusted racer and motor strengths; (B) lane/role interaction features; (C) scenario-level opponent pressure and opportunity; (D) sparse racer-specific pair interactions; (E) full graph or set-based interaction model only if simpler layers add predictive value. This supports ablation and limits overfitting.
10. Graph/set models must respect permutation structure: reordering the input list of boats should reorder outputs consistently, not change the predicted race. Boat number/course remains a meaningful feature, but arbitrary input-array order must not. Use permutation tests as a software and model validation check.
11. Treat video observations as interaction evidence only when consistently available: relative trajectories, wake exposure, route overlap, turn-entry spacing, and whether one boat's maneuver changes another's line or speed. Avoid interpreting a single replay as a stable racer-vs-racer trait; separate driver execution, motor response, water conditions and incident effects.
12. Use sailing research as conceptual support for dynamic coupling: competitive boats can continuously adapt their trajectories to one another, and opponent-relative position can alter optimal risk-taking. These studies concern sailing/match racing, not six-boat Japanese motorboat racing, so they motivate interaction features but do not establish effect sizes or specific BOATRACE tactics. Sources: https://doi.org/10.1080/17461391.2014.928749 ; https://doi.org/10.1016/j.oceaneng.2014.07.020
13. The Oxford–Cambridge Boat Race study found early position and later checkpoint position strongly associated with outcomes over its historical rowing sample. This supports tracking position transitions rather than treating competitors as independent, but its long-course rowing context is not directly transferable to BOATRACE. Source: https://pubmed.ncbi.nlm.nih.gov/27012970/
14. Evaluation must be chronological and field-level. At each race, build interaction estimates using only earlier races; compare baseline independent model, role-interaction model, scenario-interaction model and racer-specific matchup model on identical races. Evaluate joint ranking log loss/Brier, calibration, exact trifecta top-k coverage, six-ticket hit rate and ROI.
15. Use negative controls: shuffle racer identities while preserving lane/role; shuffle opponent pairings within venue/date strata; test whether alleged pair effects persist when the pair never actually interacted in the same race. Unexpected predictive power under these controls signals leakage or a proxy/confounding problem.
16. Report pair evidence with counts and uncertainty. A matchup card should show number of comparable joint starts, context coverage, adjusted interaction estimate, interval, stability over time and whether it generalizes across venues. If evidence is sparse, label “unknown”; do not invent a rivalry or “苦手” story from a few races.
17. Adoption gate: require incremental out-of-time value over the Batch 030 joint-ranking/scenario model, robust across date blocks and context strata, with no meaningful calibration or ROI deterioration. A visually plausible tactical story is not enough. Keep all matchup features shadow-only until then.

Evidence grade: B for opponent/context-dependent pairwise modeling and dynamic boat coupling in adjacent sports; C for BOATRACE-specific racer matchup effects and their betting value until tested on full-field chronological data.

Sources:
- Pairwise-Elo rating system (2026), Journal of Quantitative Analysis in Sports: https://doi.org/10.1515/jqas-2025-0150
- Chen & Joachims (2016), “Predicting Matchups and Preferences in Context”: https://www.cs.cornell.edu/~tj/publications/chen_joachims_16b.pdf
- Santos et al. (2014), “Ecological dynamics of continuous and categorical decision-making: the regatta start in sailing”: https://doi.org/10.1080/17461391.2014.928749
- Tagliaferri et al. (2014), “On risk attitude and optimal yacht racing tactics”: https://doi.org/10.1016/j.oceaneng.2014.07.020
- Edwards, Guy & Hettinga (2016), “Oxford and Cambridge boat race: performance, pacing and tactics between 1890 and 2014”: https://pubmed.ncbi.nlm.nih.gov/27012970/

## Batch 036 — Quantifying trajectories and interactions from start to the first mark (2026-12-25)

Purpose: define a practical, uncertainty-aware feature set for measuring six-boat geometry, route choice and tactical interaction between the start and first-mark exit. Research only; no production change.

1. Use a race-relative coordinate system, not raw screen pixels. Calibrate a stable track reference from visible fixed landmarks/known course geometry; transform boat positions into normalized longitudinal/lateral coordinates. If full camera calibration is unavailable, use a fixed-camera homography or a documented approximate coordinate map and carry larger measurement uncertainty. Camera pan, zoom, cuts and perspective changes must be detected; never compare raw pixel distances across different camera views.
2. Track each boat as a time series: timestamp/frame index, boat identity/course, bounding-box center or hull reference point, detection confidence, visibility/occlusion state and source frame. Preserve raw detections separately from smoothed tracks. Interpolate only short gaps with explicit flags; long occlusions must remain missing rather than invented trajectories.
3. Normalize time to meaningful race events as well as clock/frame time: last pre-start interval, start-line crossing/slit, acceleration immediately after start, approach to first mark, turn initiation, apex/closest passage, turn exit and first straight after the mark. Event times should be detected or annotated with confidence. The same elapsed time after start can represent different tactical phases across races.
4. Derive kinematic features: longitudinal/lateral position, speed, acceleration, heading, heading-change rate, curvature, lateral displacement, path length, and speed loss/recovery through the turn. Smooth noisy detections with a causal filter for prediction-time replay; a non-causal smoother may be used only for retrospective annotation, never as an input available before that timestamp.
5. Derive relative-geometry features for every relevant boat pair: signed longitudinal gap, lateral gap, Euclidean distance, relative velocity, relative bearing, closing/separation rate, projected closest-approach distance and time-to-closest-approach. Preserve direction and lane roles; boat A closing on B is not equivalent to B closing on A.
6. Quantify route choice around the first mark: turn-entry position, entry heading, turn initiation point, minimum-radius/curvature proxy, lateral sweep, apex location, exit heading, exit position and time-to-clear. These features help distinguish a clean inside turn, a wide outside route, a cut-in/sashi-like line and a delayed or blocked turn, but labels should be assigned only when the geometry supports them.
7. Quantify speed retention: compare pre-turn speed, minimum speed during turn, speed at exit and acceleration after exit. Use within-race normalized ratios and context-adjusted residuals; absolute pixel-derived speed is unreliable without spatial and temporal calibration. Do not equate a faster-looking camera-relative movement with true speed.
8. Quantify tactical pressure and opportunity: whether an adjacent outside boat gains overlap before turn entry; whether the inside boat changes heading/line or loses speed; whether a gap opens on the inside; whether a following boat enters the gap; and whether multiple boats converge into a congestion zone. These are measurable event candidates, not causal proof that one boat forced another.
9. Build interaction features dynamically. At each time step, create a directed graph of six boats with edges weighted by proximity, closing speed, projected path conflict and role/context. Update edges over time rather than fixing “rival” relationships before the start. Graph trajectory research shows that agent tasks and interactions can improve multi-agent motion prediction over kinematics-only approaches in its tested sports/robotics datasets; BOATRACE transfer remains a hypothesis. Source: https://ieeexplore.ieee.org/abstract/document/9517404
10. Use multiple plausible future trajectories, not one deterministic line. Before the first mark, a boat may hold course, attack, abort, widen, or be displaced; model a small set of tactical modes and output probabilities for each boat's path/role. Dynamic interaction-graph methods explicitly model changing relation strengths and multiple plausible futures in sports trajectories; they motivate this architecture but do not establish BOATRACE performance. Sources: https://jiachenli94.github.io/publications/Evolvegraph/ ; https://www.sciencedirect.com/science/article/pii/S0893608023006299
11. Marine-vessel tracking research provides a useful baseline vocabulary: constant velocity, constant acceleration and curvilinear motion can serve as simple maneuver hypotheses, with model probabilities updated as new observations arrive. In the first-mark approach, constant-velocity extrapolation alone is likely inadequate once a turn begins; use maneuver-conditioned predictions and mark uncertainty. Source: https://www.mdpi.com/2079-9292/8/7/723
12. Do not assume camera-only tracks reveal true intent. A heading change may reflect tactical choice, wake response, water condition, camera perspective or detection jitter. Separate observed geometry from inferred maneuver label; record the evidence supporting each label and its confidence.
13. Use a layered annotation protocol for a small gold-standard sample: (A) boat identity and visibility; (B) track points; (C) event timestamps; (D) maneuver/route labels; (E) interaction consequence (line change, speed loss, gap created, overtake attempt). Have a second annotator review a subset; report identity, event-time and label agreement before training a model.
14. Evaluate track quality before race prediction. Report detection precision/recall where labels exist, identity switches, track fragmentation, positional error in normalized coordinates, event-time error, and uncertainty calibration. Poor track quality should suppress downstream interaction features rather than silently produce confident outputs.
15. Compare model layers on identical chronological races: static pre-race features; plus start-to-mark event times; plus individual trajectory features; plus relative geometry; plus dynamic interaction graph; plus multi-modal scenario trajectories. Evaluate first-mark position/exit prediction and final joint ranking separately, then six-ticket hit rate/ROI.
16. Avoid leakage from retrospective full-race smoothing or labels. For a prediction at time t, use only frames up to t and causal state estimates. Future frames may be used to create training labels for what happened next, but never as input features for that same decision timestamp.
17. Data feasibility rule: begin with publicly accessible replay/video only if acquisition is stable and permitted. If camera angle, frame rate, identity visibility or automated capture are inadequate, keep video as qualitative research and prioritize structured official data; do not create a workflow that requires the user to manually upload many clips.
18. Adoption gate: only retain video-derived features if track reliability is adequate, they add out-of-time predictive value beyond structured race data, and gains persist across venues/camera layouts and date blocks. Otherwise use them for error analysis and explanation, not production prediction.

Evidence grade: B for general multi-agent trajectory and vessel-tracking methods; C for the proposed feature definitions and their predictive value in BOATRACE until camera-calibrated replay data are validated.

Sources:
- Li et al. (2021), “Multi-Agent Trajectory Prediction Based on Graph Neural Network,” IEEE RCAR: https://doi.org/10.1109/RCAR52367.2021.9517404
- EvolveGraph (NeurIPS 2020), “Multi-Agent Trajectory Prediction with Dynamic Relational Reasoning”: https://jiachenli94.github.io/publications/Evolvegraph/
- DynGroupNet, dynamic group-aware multi-agent trajectory prediction: https://www.sciencedirect.com/science/article/pii/S0893608023006299
- M3C vessel tracking and maneuvering prediction: https://www.mdpi.com/2079-9292/8/7/723
- ComVis-Sail, comparative sailing performance visualization: https://doi.org/10.1111/cgf.14722
- Choi & Moon (2024), “A Study on Ship Path Following System Utilizing a Small Model Boat”: https://doi.org/10.13000/JFMSE.2024.2.36.1.21

## Batch 037 — 追い抜きの成立時間・接近余力・艇間干渉を分離する後半戦モデル

### 目的
Batch 029 の「1マーク後の順位遷移・2着3着維持・追い抜かれリスク」と、Batch 036 の「映像軌跡・相対位置・相互作用特徴」を一段深める。単に追走艇が速いかではなく、残り区間内に差を詰め切れるか、追い抜き動作に入る余地があるか、並走局面で双方の艇速・進路がどう変化するかを分離して扱う。

### 参考知見（一般競技・船舶研究）
- モータースポーツの追い抜き研究では、追い抜きの前提は後続側の実走ペース優位だが、実際の成立はコースの追い抜きやすさ、車両間の後流、両者の状態、相対位置など複数条件に依存する。速度差だけで成立を決めない。F1研究は「追い抜き機会の発生」と「機会を実際の追い抜きに変える確率」を分ける考え方の参考になる。
- 船舶の追い越し相互作用レビューでは、縦方向の相対位置・横方向の離隔・速度・加速度・船体形状などによって相互作用力とヨー方向の影響が変わり、影響は追い越し過程で時間的に変化する。したがって「接近中」「船首が並ぶ」「船体が重なる」「離脱」の局面を同一の相互作用として扱わない。
- ただし大型船の閉鎖水路・船体流体力の結果を、競艇の小型艇・旋回・プロペラ後流・開放水面へ数値ごと直接転用してはならない。ここから採用するのは、相対位置と局面に応じて相互作用を条件分けする設計思想のみ。

### 競艇向けに検証する特徴量
1. **相対接近率**：追走艇と前艇の縦方向距離差の時間微分。距離が縮んでいるか、縮む速度が増減しているかを記録する。
2. **追い抜き所要時間の推定**：現在の距離差を相対接近率で割る単純推定は、接近率が安定している短時間に限る。旋回・加速・減速が入る場合は、直近の速度変化を使った複数シナリオで推定し、単一の確定値にしない。
3. **残り機会数**：残り周回・直線・旋回出口など、追い抜きが成立し得る局面の数。残り時間が短いのに所要時間が長い候補は、順位逆転確率を下げる。
4. **追い抜き可能性と実行可能性の分離**：速度優位があっても、前艇との距離・横方向の余地・進路の重なり・旋回局面が悪ければ実行できない。『追いつく確率』と『追い抜いて前に出る確率』を別ターゲットにする。
5. **局面別艇間干渉**：接近、船首並び、艇身重複、通過後の各局面で、両艇の進路変化・艇速変化・外側への膨らみ・内側の失速を別々に計測する。
6. **攻め側・守り側の非対称性**：攻め側の加速・旋回出口速度だけでなく、守り側の進路維持、減速、立て直し、相手の接近に対する反応を別特徴にする。
7. **終盤の速度維持**：レース前半の最高速度だけでなく、同じ艇の局面別速度の落ち幅と回復時間を測る。艇・選手・モーターの持続性を切り分ける仮説として扱い、映像から測れない場合は欠損のままにする。

### モデル化案
- 状態を「追いつけない」「接近中」「追い抜き機会あり」「並走・競り合い」「前後入れ替わり」「追い抜き失敗・後退」に分けた離散時間状態遷移モデルを候補とする。
- 追い抜きの有無だけでなく、追い抜きまでの時間・距離、追い抜き失敗後の順位変化を記録する。追い抜き未発生を一律に失敗とせず、レース終了時点で機会が消えたケースは右打ち切りとして扱う。
- 選手の攻め傾向、守り傾向、艇・モーターの加速特性、会場・コース・水面条件は階層効果または交互作用として分ける。サンプルが少ない選手・会場の係数は強く縮約し、過学習を抑える。
- 追い抜き確率の推定は、距離・相対速度・残り機会・局面・相手の守り性能を入力とする。確率校正と時系列ホールドアウトを行い、的中率だけでなくBrier score、log loss、校正曲線も見る。

### 競艇での検証設計
- まず映像を追跡できるレースだけで、1マーク後からゴールまでの順位・艇間距離・相対速度を時系列化し、追い抜きイベントの定義を固定する。順位表示だけでなく、実際に艇身が前後入れ替わった時点をイベントとする。
- 追走艇が前艇より速かったのに抜けなかった例を、①距離を詰められなかった、②追いついたが横の余地がなかった、③並走したが出口で負けた、④一度前に出たが差し返された、に分解する。
- 同一レース内の複数艇ペアは独立標本ではない。レース単位でクラスタ化し、同一レース情報の学習・評価分割漏れを防ぐ。
- 選手・会場・開催日で時間順に分割し、過去で学習、未来で評価する。映像追跡品質が低いフレームは除外または信頼度重みを下げる。
- 最終着順の改善が確認されても、既存予測への反映は別段階。既存モデルに対する追加特徴量のアブレーションと、6点買い目の同一レース対比較を行う。

### 採用判定
- **研究知見の採用**：相対速度・距離・コース条件・相互作用を組み合わせる設計は一般競技研究と船舶操縦研究の両方に整合する。
- **競艇への適用**：仮説段階。競艇映像の実測データで予測力が確認されるまで、本番モデルの重み・買い目ロジックには反映しない。
- **重要な注意**：『追いつく』と『抜く』を混同しない。速度差が大きいだけで逆転を予測しない。映像由来の追跡誤差、カメラ角度、艇の重なりによる誤認を別途管理する。

### 参考資料
- Overtaking in Formula 1 during the Pirelli era: A driver-level analysis (2021): https://journals.sagepub.com/doi/10.3233/JSA-200466
- A Review of Ship-to-Ship Interactions in Calm Waters (2022): https://www.mdpi.com/2077-1312/10/12/1856
- Real-time simulation of ship overtake maneuvering at different water depths with a ship motion controller (2024): https://www.sciencedirect.com/science/article/pii/S002980182402359X
- A Decision Model for Ship Overtaking in Straight Waterway Channels (2024): https://www.mdpi.com/2077-1312/12/11/1976

## Batch 038 — 逆転までの時間・競合イベント・打ち切りを扱う順位変動モデル

### 目的
Batch 029・037の追い抜き分析を、時間情報と「別の決着要因」まで含めて扱う。レース終了まで逆転が起きなかった艇、追い抜きに失敗した艇、事故・失格等で順位が変わった艇を単純に同じラベルへまとめない。映像で観測できる追い抜き機会と、最終着順への影響を区別する。

### 参考知見
- 生存時間分析は、あるイベントが起きるまでの時間をモデル化し、観測終了までイベントが起きなかった例を打ち切りとして扱える。追い抜き時間を単なる成功／失敗ラベルに潰さず、成立までの時間分布として推定する考え方が使える。
- 追い抜き以外のイベントが先に発生し、追い抜きの可能性を変えてしまう場合は競合リスクとして扱う。たとえば、追い抜き成立、追い抜き機会の消失、事故・失格等による順位変動、レース終了を別イベントとして記録する。
- 船舶の追い越し研究では、接近・並走・通過の局面で相互作用が変化し、追い越される側に大きな変動荷重が生じる場合がある。相互作用は時間と局面に依存するため、最終的な順位だけでは途中の過程を十分に表せない。
- これらは一般的な統計・船舶研究からの方法論的示唆であり、競艇の艇・水面・旋回挙動に同じ係数や物理量が適用できることを意味しない。

### 競艇向けイベント定義
1. **追い抜き成立**：追走艇の艇体基準点が前艇を前後方向で明確に越え、その状態が複数フレームまたは一定の観測時間維持された場合。単一フレームの交差やカメラ視差だけでは成立と判定しない。
2. **追い抜き機会発生**：相対距離・相対速度・横方向の余地から、追い抜き動作へ移れる状態になった時点。追い抜き成立とは別イベントにする。
3. **機会消失・断念**：速度差の縮小、進路の閉塞、旋回局面の終了などで、当該機会が消えた状態。機会がなかったことと、機会を逃したことも分ける。
4. **差し返し・再逆転**：一度前後が入れ替わった後、元の艇が再び前に出た状態。最初の逆転だけでレースの最終順位を説明しない。
5. **外因による順位変動**：転覆・落水・失格・接触など、通常の追い抜きとは異なるイベント。公式結果・映像で確認できないものを推測で分類しない。
6. **観測終了**：ゴール、映像欠落、艇の遮蔽、カメラ切替等を区別する。ゴールまで追い抜きがなかったケースは、追い抜き時間の推定では右打ち切りとして扱う。映像欠落はゴールによる打ち切りと同一視しない。

### 推奨するモデル構造
- 第一段階：各艇ペアについて「追い抜き機会が発生する確率」を推定する。
- 第二段階：機会発生後の「追い抜き成立までの時間」を生存時間モデルで推定する。時間依存共変量として相対接近率、横方向余地、旋回局面、残り距離、両艇の速度変化を使う。
- 第三段階：追い抜き成立、機会消失、差し返し、外因による順位変動などの競合イベントを多状態・競合リスクモデルで扱う。
- 同じ艇が複数回追い抜きを試みる場合は、反復イベントとして扱う。ただし同一レース内の複数ペア・複数試行は独立ではないため、レース単位のクラスタ効果や階層効果を検討する。
- 残り時間・残り距離が少ないほど成立機会が減るという時間制約を明示する。単純な現在速度差の外挿だけで「逆転可能」と断定しない。

### 特徴量とデータ品質
- 時点ごとの前後距離、横方向距離、相対速度、相対加速度、艇の向き、旋回局面、残り周回・残り距離。
- 攻め側の接近速度・進路変更・加速と、守り側の進路維持・速度変化・再加速を分離する。
- イベント時刻の不確実性を記録する。映像フレームレートや艇体の遮蔽によって発生時刻が幅を持つ場合、誤差範囲または区間打ち切りとして扱う。
- 映像が途中で切れた艇ペアを「逆転なし」とラベル付けしない。追跡不能区間を欠損・打ち切りとして明示する。
- 事故・失格等は公式結果や信頼できる記録との照合を優先し、映像だけで原因を断定しない。

### 検証方法
- イベント定義を固定し、追い抜き機会の検出精度、追い抜き成立時刻の誤差、イベント種別の分類精度を別々に評価する。
- 時間依存予測は、各時点で利用可能だった情報だけを使う。レース終了後に分かる結果・最終着順・後続映像の情報を入力へ混ぜない。
- 学習・検証分割はレース単位かつ時系列で行い、同一レースの艇ペアが学習側と評価側に分かれないようにする。
- 生存時間モデルでは時間依存の校正、時間別Brier score、順位逆転確率の校正を確認する。競合イベントの分類性能も別途測る。
- 最終的な6点買い目への寄与は、既存モデルと同じレース・同じ入力時点で比較する。追い抜き予測の精度向上だけで、舟券成績の改善を主張しない。

### 採用判定
- **方法論として採用候補**：追い抜き機会、成立時間、競合イベント、打ち切りを分ける設計。
- **競艇への適用**：仮説段階。競艇映像と公式結果の時刻付きデータでイベント定義の再現性を確認する必要がある。
- **本番反映**：未実施。十分な映像標本・時系列ホールドアウト・既存モデル比較が揃うまでは本番ロジックへ反映しない。

### 参考資料
- Modeling duration of overtaking between non-motorized vehicles: A nonparametric survival analysis based approach (2021): https://pmc.ncbi.nlm.nih.gov/articles/PMC7845977/
- Experimental and numerical study of ship-to-ship interactions in overtaking manoeuvres (2019): https://pmc.ncbi.nlm.nih.gov/articles/PMC6545055/
- A Review of Ship-to-Ship Interactions in Calm Waters (2022): https://www.mdpi.com/2077-1312/10/12/1856
- Weibull Racing Survival Analysis (2023): https://jmlr.org/papers/volume24/22-0833/22-0833.pdf

## Batch 039 — 映像追跡のIDスイッチ・遮蔽復帰・信頼度管理

### 目的
Batch 036〜038の映像軌跡・艇間相互作用・追い抜き時刻推定の前提となる、艇の同一性をフレーム間で維持する品質管理を整理する。艇の位置を正しく検出できても、艇番・艇IDを取り違えれば、速度・加速度・進路・追い抜き・選手別傾向のすべてが誤る。したがって「検出精度」と「同一艇を追跡し続ける精度」を別に測る。

### 参考知見
- Multi-object tracking（MOT）では、検出（対象が見つかったか）と関連付け（同じ対象を時間方向につなげられたか）は別の誤差源であり、MOTAだけではID維持の品質を十分に表せない。
- HOTAは検出精度・関連付け精度・位置合わせを組み合わせて評価する指標で、誤検出・見逃し・IDスイッチのどれが問題かを分解して確認できる。IDF1は軌跡単位の同一性維持を重視する補助指標として有用。
- スポーツ映像の追跡研究では、対象同士の重なり、似た外観、高速な非線形運動、カメラのパン・ズーム・切替がIDスイッチや軌跡分断を生む。フィールド／コート座標への登録を先に行う方式は、カメラ移動や切替への頑健性を高める可能性がある。
- 船舶追跡でも遮蔽中の運動情報と過去の外観特徴を保持し、再出現後に再識別する仕組みがIDスイッチと軌跡断片化の抑制に使われている。
- これらの研究は競艇映像での性能を保証しない。競艇艇体の形状・色・番号表示、波しぶき、反射、艇同士の重なり、カメラ構図に合わせた評価が必要。

### 競艇向けの誤差分類
1. **検出漏れ**：艇が存在するのに検出されない。波しぶき・遮蔽・画面端・低解像度など原因を記録する。
2. **誤検出**：波しぶきやブイ、テロップ等を艇として検出する。
3. **IDスイッチ**：追跡中の艇IDが別の艇へ入れ替わる。特に接近・重なり・旋回・カメラ切替の直後を重点監査する。
4. **軌跡断片化**：同じ艇が遮蔽や画面外退出の前後で別IDの軌跡に分かれる。
5. **位置ずれ**：艇IDは正しいが、艇体中心・船首・船尾等の基準点がずれて速度や距離が誤る。
6. **艇番誤認**：映像上の艇の色・艇番と公式出走表の艇番の対応を取り違える。レース単位の初期対応表と、途中の再識別を分けて管理する。
7. **カメラ座標変化**：パン・ズーム・カットで画面座標が変わる。カメラ移動を補正せずにピクセル移動を艇の速度として扱わない。

### 追跡・再識別の設計案
- 各艇について位置・速度・加速度・向きの運動状態を予測し、次フレームの候補検出との距離・方向・大きさ・時間連続性を照合する。
- 外観情報は艇体色・番号表示・形状等を利用候補とする。ただし水しぶき、照明、画質、角度で変化するため、外観だけでIDを確定しない。
- 位置・運動・外観・レース内の艇配置制約を組み合わせた関連付けを検討する。物理的に不可能な急加速・瞬間移動・艇同士のID交換は低い尤度として扱う。
- 遮蔽中は追跡を即時終了せず、最後に確からしかった状態と不確実性を保持する。再出現時は過去の軌跡・外観・周囲艇との相対位置を照合し、確信が足りなければIDを保留する。
- カメラ切替前後は別の座標系として扱い、共通のコース基準点や幾何変換が十分に得られない場合、無理に連続軌跡を接続しない。
- 艇ID・艇番対応の確信度を明示し、低信頼フレームを速度・加速度・追い抜きイベント計算から除外または低重み化する。欠損をゼロ速度や停止として埋めない。

### 品質指標と監査
- 検出品質：precision、recall、誤検出数、見逃し数。
- ID維持品質：IDF1、ID switches（IDSW）、軌跡断片化数、HOTAおよびその検出・関連付け・位置合わせ成分。
- 位置品質：基準点の画素誤差、コース座標へ変換した位置誤差、速度・相対距離の誤差。
- 競艇固有の重点スライス：艇同士の重なり、1マーク旋回、バックストレッチ、2マーク、波しぶき、画面端、ズーム・カット、夜間・低照度、遠景。
- 平均スコアだけでなく、IDスイッチが発生した区間と、その後の派生特徴量（速度、相対距離、順位遷移、追い抜きラベル）がどの程度壊れたかを追跡する。
- 人手の正解ラベルを少数でも作り、艇ID対応・位置・イベント時刻の基準データとして使う。ラベル担当者間の不一致も記録する。

### 予測モデルへの接続
- 追跡信頼度を特徴量の信頼性として伝播させる。追跡が不確かな艇の速度差を、確かな艇の速度差と同じ重みで扱わない。
- 低信頼区間で算出された「追い抜き」「失速」「旋回半径」等は確定ラベルにしない。モデル学習から除外するか、信頼度に応じた重み付けを検証する。
- 選手別・モーター別の能力値を更新する際は、映像追跡エラーが能力変化として混入していないかを監査する。
- 追跡器の改善だけで舟券成績が改善したとは言わない。まず追跡品質、次に動作特徴量の再現性、最後に予測・買い目成績の順で段階評価する。

### 採用判定
- **方法論として採用候補**：検出・関連付け・位置推定を分けた評価、IDスイッチ監査、遮蔽後の再識別、信頼度の伝播。
- **競艇への適用**：仮説段階。競艇映像に正解IDラベルを付けた小規模評価セットが必要。
- **本番反映**：未実施。追跡精度の検証と派生特徴量の再現性が確認されるまで、映像特徴量を本番モデルの確定入力にしない。

### 参考資料
- Luiten et al. (2021), “HOTA: A Higher Order Metric for Evaluating Multi-object Tracking”: https://link.springer.com/article/10.1007/s11263-020-01375-2
- “A deep learning framework for multi-object tracking in team sports videos”: https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/cvi2.12266
- “FieldMOT: A Field-Registered Multi-Object Tracking for Sports Videos” (CVPRW 2025): https://openaccess.thecvf.com/content/CVPR2025W/CVSPORTS/papers/Chen_FieldMOT_A_Field-Registered_Multi-Object_Tracking_for_Sports_Videos_CVPRW_2025_paper.pdf
- “A Multi-Object Tracking framework with feature backtracking under severe occlusion” (2026): https://www.sciencedirect.com/science/article/abs/pii/S0029801826000090

## Batch 040 — 風・波・流れ・引き波を分離する水面環境コンテキスト

### 目的
選手・モーターの能力と、レース時点の水面環境が艇の動きに与える影響を分離する。風速・風向だけの一括補正ではなく、艇の進行方向に対する相対風、波の向き・高さ、流れ、他艇が作る引き波、会場・コース・局面との相互作用を扱う。ただし競艇場の水面は海域・大型船航路とは異なるため、外部研究の係数や効果量を直接転用しない。

### 参考知見
- 船舶の操縦運動は、風・波・潮流等の外力に加えて、船体・推進・操舵特性と相互作用する。環境条件を無視した軌跡モデルは、同じ操船入力でも条件が変わると予測誤差を生む。
- 波中操縦の研究では、波浪中の運動は耐航性（seakeeping）と操縦性（maneuvering）が結び付いた問題として扱われ、波・風・流れの荷重を操縦モデルへ含める必要性が示されている。
- 船舶軌跡予測のcontext-aware研究では、水深・波向・波高などの環境コンテキストを付与し、特徴選択を経て予測へ統合する方法が検討されている。これは「環境値をただ追加する」だけでなく、時刻・位置を合わせて関連する変数を選ぶ重要性を示す。
- 近接船舶の追い越し研究では、船体間の距離・速度差に加え、自由表面の変形や船体が作る波の干渉が相互作用を変えることが示されている。競艇の引き波・波立ちを検討する動機にはなるが、艇サイズ・速度域・旋回・水面条件が異なるため定量値の移植は不可。
- 船の対地軌跡は、船首方位と対地進行方向が一致しない場合があり、風・流れによる横流れや漂流を考慮する必要がある。競艇でも映像上の進行方向だけから、選手の操舵・旋回性能を即断しない。

### 競艇向け環境特徴量の候補
1. **相対風向**：会場の風向を艇の進行方向・艇首方向に対する角度へ変換する。向かい風・追い風・横風を艇ごと・局面ごとに定義し、単なる方位ラベルにしない。
2. **風の時間変化**：レース直前の一点値だけでなく、展示・レース間・レース中の風速変化、突風の有無、観測時刻を記録する。観測更新頻度より細かい変化は推測しない。
3. **波の向き・高さ・周期**：公表されている場合に限り、値と観測時刻を保持する。未観測なら映像からの定量推定を確定値にせず、波立ち・白波・艇の上下動などの視覚的代理特徴として別管理する。
4. **流れ・潮汐**：会場で流向・流速が観測または公表される場合のみ採用する。潮汐時刻を流速の代用にしない。水面の流れが不明なときは欠損として扱う。
5. **引き波・他艇の航跡**：先行艇の通過後、後続艇がその航跡へ入ったか、横切ったか、避けたかを位置・時間差で表す。波の強さを映像から測れない場合は「航跡との相対位置」までに留め、艇速への因果効果は未確定とする。
6. **環境×局面の交互作用**：同じ風でもスタート、1マーク進入、旋回中、出口、バック、2マークで影響が異なる可能性を分ける。環境×コース×艇の進行方向を候補交互作用にする。
7. **環境×艇特性**：軽量・重量、旋回特性、モーター出力、選手の操縦スタイルとの交互作用は仮説として検証する。体重・整備重量など正確なデータがない場合、推定値を作らない。

### データ統合と時間整合
- 出走表・展示・気象・水面情報・映像の各データに取得時刻と対象レース時刻を付ける。
- 気象観測点が競艇場から離れている場合、距離・観測時刻・代表性を記録し、場内実測値と同じ信頼度にしない。
- 風向は角度データとして扱い、0度と360度の境界を通常の数値差として扱わない。風向・艇の進行方向の差から相対風向を作る。
- 展示時点の環境を本番レースへ流用する場合は、時間差と環境変化を記録する。レース後に確定した観測値を事前予測入力へ混ぜない。
- 映像由来の波・引き波特徴は、Batch 039の艇ID・追跡信頼度と結び付ける。追跡が不確かな区間で、特定艇が波を受けたと断定しない。

### モデル化・検証案
- まず環境値の有無・品質を監査し、欠損率・観測遅延・会場ごとの観測条件を確認する。
- ベースラインとして環境を含まないモデルを固定し、相対風、波、流れ、引き波特徴を一群ずつ追加するアブレーションを行う。
- 会場別・コース別・局面別に効果の符号と大きさが安定するか確認する。全会場をまとめた平均効果だけで結論を出さない。
- 開催日・レース単位の時系列ホールドアウトを行い、同じ日の近接レース情報が学習側と評価側へ漏れないようにする。
- 予測対象は、艇速・旋回出口速度・位置変化などの中間指標と、着順確率を分けて評価する。中間指標が改善しても舟券成績改善とは限らない。
- データ量が少ない会場・気象条件では階層モデルで部分プーリングを検討し、個別条件の偶然の偏りを過大評価しない。

### 採用判定
- **方法論として採用候補**：環境条件を時間・位置に合わせ、艇の向きに対する相対値へ変換し、局面別に検証すること。
- **競艇への適用**：仮説段階。場内環境データの可用性・精度と、映像由来の引き波特徴の再現性を確認する必要がある。
- **本番反映**：未実施。外部船舶研究の係数は転用せず、競艇データで時系列ホールドアウトと追加予測力を確認するまで本番ロジックへ入れない。

### 参考資料
- Xie, Falzarano & Wang (2020), “A Framework of Numerically Evaluating a Maneuvering Vessel in Waves”: https://www.mdpi.com/2077-1312/8/6/392
- “A context-aware approach for vessels’ trajectory prediction” (2023): https://www.sciencedirect.com/science/article/pii/S0029801823013008
- “Experimental and numerical study of ship-to-ship interactions in overtaking manoeuvres” (2019): https://pmc.ncbi.nlm.nih.gov/articles/PMC6545055/
- “Dynamic manoeuvres of KCS with CFD free-running computation and system-based modelling” (2021): https://www.sciencedirect.com/science/article/pii/S0029801821013731
- “A Review of Ship-to-Ship Interactions in Calm Waters” (2022): https://www.mdpi.com/2077-1312/10/12/1856
- “A deep learning method for the prediction of 6-DoF ship motions in real conditions” (2023): https://journals.sagepub.com/doi/10.1177/14750902231157852

## Batch 040: Propagating visual tracking uncertainty into race-state and finish-order predictions

### Core idea
A video-derived trajectory is not a ground-truth path. Detection localization error, identity-association ambiguity, occlusion, camera motion, and temporal gaps should be represented as uncertainty and carried into downstream motion features and race-outcome probabilities, rather than silently converted into precise coordinates.

### Research-backed methods
- Represent each observed boat state as a distribution (for example, position/velocity mean plus covariance), not only a single point estimate.
- Combine detection/localization uncertainty and association uncertainty; the law of total variance is one principled way to keep both sources visible.
- Use observation uncertainty as measurement noise in state estimation (e.g. Kalman filtering), so weak detections do not pull the estimated path as strongly as reliable detections.
- Propagate track uncertainty into trajectory forecasts and downstream event probabilities. If two boats' plausible position ranges overlap, do not treat their order or gap as certain.
- Calibrate uncertainty: among events assigned 80% confidence, approximately 80% should occur over a sufficiently large, representative evaluation set. Check calibration separately by camera angle, occlusion, race phase, and venue when sample size permits.
- Preserve an abstain/unknown state for identity swaps, prolonged occlusion, and camera cuts. Do not force a confident boat identity or pass/overtake label where the evidence is ambiguous.

### Proposed boat-race implementation
- For every tracked frame/segment, retain boat-ID confidence, localization covariance or an interpretable quality score, occlusion flag, and camera-motion/scene-cut flag.
- Derive uncertain relative gap, closing speed, overlap, turn-entry position, and speed-loss features; avoid hard thresholds when uncertainty intervals straddle the threshold.
- Calculate event probabilities such as "boat A passes boat B before the next mark" by sampling plausible trajectories or using a probabilistic state model, rather than deciding from one smoothed path.
- Aggregate frame-level uncertainty over a maneuver; a short identity ambiguity should not invalidate the whole race, but should widen uncertainty for affected features and intervals.
- Compare deterministic features against uncertainty-aware features in paired chronological holdouts. Evaluate tracking ID switches/localization error, event Brier score/log loss and calibration, then finish-order probability calibration, hit rate, and ROI separately.
- Run sensitivity checks by injecting realistic localization jitter, missed detections, and identity swaps into otherwise clean tracks. Confirm that confidence falls when evidence is degraded and that predictions do not become spuriously more certain.
- Keep visual features missing/uncertain rather than imputing a precise value when source quality is inadequate; compare with a non-video baseline to establish incremental value.

### Evidence and limits
- General tracking literature supports using localization/association uncertainty in tracking and trajectory forecasting; some studies report fewer identity switches or improved localization on autonomous-driving datasets.
- These results do not establish that video-derived features improve Japanese boat-race prediction. The transfer is methodological, and all boat-race effects remain unverified.
- Avoid copying numerical gains from external benchmarks into expected boat-race performance.

### Adoption decision
- **Methodology candidate:** retain uncertainty at detection, tracking, feature, event, and outcome stages; calibrate it on held-out data.
- **Boat-race hypothesis:** untested until suitable replay data, reliable boat identity labels, and enough independent races are available.
- **Production:** no change. Do not alter picks or confidence scores until a paired chronological validation demonstrates incremental predictive value and stable calibration.

### References
- IEEE (2024), "Uncertainty Quantification for Adaptive Measurement Noise in Kalman Filter Based Object Tracking": https://ieeexplore.ieee.org/abstract/document/10773809
- Lee & Waslander (2024), "UncertaintyTrack: Exploiting Detection and Localization Uncertainty in Multi-Object Tracking": https://arxiv.org/abs/2402.12303
- Su et al. (2024), "Collaborative Multi-Object Tracking with Conformal Uncertainty Propagation": https://arxiv.org/abs/2303.14346
- Martins et al. (2026), "Uncertainty-Aware Trajectory Forecasting from Imperfect Tracking": https://arxiv.org/abs/2608.30899

## Batch 041: Detecting model degradation and concept drift without reacting to noise

### Core idea
A model can degrade because the input distribution changes, because the relationship between inputs and outcomes changes, or because data collection/label quality changes. These causes should be distinguished before adapting the model. A short run of poor results is not sufficient evidence of drift.

### Drift categories to monitor
- **Covariate shift:** input mix changes (venue, course, weather, motor distribution, racer mix), while the conditional relationship may remain similar.
- **Concept drift:** the relationship between pre-race signals and outcomes changes.
- **Prior/label shift:** outcome frequencies change, for example a different mix of race conditions or incident rates.
- **Measurement/process drift:** source schema, missingness, timing, camera, exhibition collection, or result-joining method changes.
- **Recurring drift:** an older condition returns; a model that discarded prior regimes may fail to recover.

### Monitoring design
- Track feature distributions and missingness by date, venue, course, and model version; use a small set of interpretable indicators rather than dozens of uncorrected alarms.
- Monitor outcome performance only after results settle and joins pass validation. Keep data-quality alarms separate from predictive-performance alarms.
- Use rolling and cumulative views together: rolling windows respond faster, while cumulative views reduce overreaction to small samples.
- Apply sequential/change detectors (e.g. DDM/EDDM or window-based methods) as alarms, not as automatic permission to retrain. Compare abrupt, gradual, and recurring change behavior.
- Monitor probability calibration (Brier score, log loss, reliability bins) as well as hit rate and ROI. A model may retain hit rate while becoming overconfident, or ROI may swing because of payout variance.
- Compare the live model with a frozen reference model on the same settled races. Preserve paired predictions and exact pre-race inputs so changes in data and changes in logic can be separated.
- Require minimum sample sizes and persistence across more than one window; account for multiple subgroup checks to avoid false discoveries.
- After an alarm, diagnose the affected slice and source first. Then run a shadow candidate with chronological holdout; do not update the production model solely because a detector fired.
- Retain historical regime snapshots and versioned baselines so recurring conditions can be tested without leaking future information.

### Proposed boat-race monitoring panel
- Data integrity: race coverage, six-boat completeness, source freshness, duplicate rate, result-join validity, missingness.
- Input drift: venue/course/weather/motor/racer mix and key signal distributions.
- Prediction quality: exact six-ticket hit rate, main/backup hit rates, ROI/profit, calibration, longshot contribution, and uncertainty by confidence band.
- Slice stability: venue, course, class/period, motor band, confidence band, and main vs backup; suppress conclusions where sample size is inadequate.
- Decision log: alarm date, suspected cause, evidence, candidate tested, holdout period, paired baseline comparison, adopt/hold/reject decision.

### Evidence and limits
- Concept-drift research distinguishes changes in input distributions from changes in the predictive relationship and documents trade-offs in detection delay, false alarms, memory, and runtime.
- No single detector is best for every drift type or stream. Detector choice and thresholds must be validated on the actual data-generating process.
- Boat-race data has high event variance and subgroup sparsity; payout/ROI swings alone should not trigger drift adaptation.

### Adoption decision
- **Methodology candidate:** separate data-quality, input-drift, and outcome-performance monitoring; use alarms to initiate diagnosis and shadow validation.
- **Boat-race hypothesis:** detector thresholds, window lengths, and minimum samples require retrospective chronological testing.
- **Production:** no automatic retraining or pick changes. Preserve the frozen baseline and require paired out-of-time evidence before adoption.

### References
- Bayram, Ahmed & Kassler (2022), "From concept drift to model degradation: An overview on performance-aware drift detectors": https://www.sciencedirect.com/science/article/pii/S0950705122002854
- Mahdi et al. (2024), "Online Concept Drift Detector: Optimally Balancing Delay Detection, Runtime, Memory, and Accuracy": https://www.sciencedirect.com/science/article/pii/S1877050924011566
- "Benchmarking Change Detector Algorithms from Different Concept Drift Perspectives" (2023): https://www.mdpi.com/1999-5903/15/5/169
- "One or two things we know about concept drift—a survey on monitoring in evolving environments. Part A: detecting concept drift" (2024): https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2024.1330257/full

## Batch 042: Calibrating visual prediction intervals to observed tracking error

### Core idea
A trajectory model can produce uncertainty estimates that are too narrow or too wide. Calibration should test whether observed localization and trajectory errors match the stated uncertainty, while sharpness measures whether the intervals remain useful rather than trivially broad.

### Research-backed methods
- Conformal prediction can construct prediction sets with finite-sample marginal coverage under exchangeability; scaled intervals can adapt width to an input-dependent uncertainty estimate.
- For object detection, calibrate box coordinates jointly or with a correction that accounts for multiple coordinates; independent coordinate intervals do not automatically guarantee whole-box coverage.
- For multi-agent trajectories, evaluate joint coverage over time and across boats, not only frame-by-frame marginal coverage.
- Report both coverage and interval width/sharpness. High coverage achieved by extremely wide intervals is not operationally useful.
- Stratify calibration by meaningful regimes (occlusion, camera angle, race phase, venue) only when enough calibration examples exist; otherwise subgroup estimates become unstable.
- When input distributions shift, monitor coverage and recalibrate on a recent, strictly pre-evaluation calibration window; do not use the evaluation race outcomes to tune the interval.

### Proposed boat-race implementation
- Define targets separately: boat localization, relative gap, pass-before-next-mark event, and finish-order/rank probabilities. Each needs its own calibration target.
- Use chronological calibration: earlier races train the tracker/predictor, the next time block calibrates interval widths, and later races evaluate coverage and sharpness.
- For the six-boat race, test whether a joint prediction region contains the actual relative configuration or whether predicted rank distributions cover observed outcomes at the claimed rate.
- Track empirical coverage, mean interval width, interval score, event Brier score/log loss, and reliability by race phase and visual quality.
- Compare global calibration with condition-aware scaled calibration; adopt the more complex version only if it improves sharpness without losing coverage on later dates.
- Keep a separate calibration reserve so tuning multiple methods does not consume the final untouched test period.

### Evidence and limits
- 2026 work on probabilistic object detection with conformal prediction evaluates scaled versus unscaled intervals and class-wise calibration, including cross-domain conditions.
- 2023 multi-agent reachability work combines quantile regression and conformal prediction to calibrate trajectory error sets.
- These papers establish transferable uncertainty-calibration methods, not improved boat-race hit rate or ROI.

### Adoption decision
- **Methodology candidate:** evaluate uncertainty using coverage plus sharpness, with chronological calibration and a final untouched test.
- **Boat-race hypothesis:** untested until labeled replay trajectories and sufficient independent races are available.
- **Production:** no change to picks, probabilities, or stake allocation.

### References
- Ries et al. (2026), "Probabilistic Object Detection with Conformal Prediction": https://proceedings.mlr.press/v329/ries26a.html
- Muthali et al. (2023), "Multi-Agent Reachability Calibration with Conformal Prediction": https://ieeexplore.ieee.org/abstract/document/10383723
- Hourani et al. (2026), "Lightweight Online Multivariate Conformal Prediction": https://proceedings.mlr.press/v329/hourani26a.html

## Batch 043: Time dependence and regime shift in uncertainty calibration

### Core idea
Prediction errors across consecutive frames and races are not independent. A calibration method that assumes exchangeable, independent errors may become unreliable when errors cluster by race phase, venue, weather, or a changing camera/recording setup.

### Research-backed methods
- Treat temporal correlation explicitly when calibrating multi-step trajectory regions; the error at a later horizon can depend on earlier prediction errors.
- Distinguish marginal coverage over all observations from conditional coverage in important regimes. Overall coverage can look acceptable while a difficult subgroup is systematically under-covered.
- Use rolling or adaptive calibration only with delayed labels that have actually become available; never calibrate on future or unsettled outcomes.
- Monitor calibration residuals and interval coverage over time. A coverage alarm should trigger diagnosis, not automatic widening or model replacement.
- Under distribution shift, report that classical exchangeability-based guarantees may no longer apply without additional assumptions or adaptation.

### Proposed boat-race implementation
- Use the race, not individual video frames, as the primary independent evaluation unit; frames from one race must not be split across train/calibration/test.
- Evaluate separate horizons (next frames, next mark, finish) and phases (start, first turn, backstretch, final turn) because uncertainty growth differs.
- Compare a race-level calibration score with a temporally joint score that penalizes a trajectory interval missing the boat path for long consecutive segments.
- Maintain venue/camera/recording-version metadata. Recalibrate only after confirming a persistent coverage shift and retaining a future holdout.
- For finish-order probabilities, monitor multiclass calibration by date and venue; for ticket outcomes, report hit rate and payout metrics separately from probability calibration.
- Do not use per-frame sample counts as if they were independent races; confidence intervals should account for clustering by race.

### Evidence and limits
- Research on conformal prediction for long-horizon planning explicitly models temporal correlations along trajectories.
- Recent work on invariant-measure conformal prediction highlights that ordinary exchangeability assumptions can fail for temporally dependent dynamical systems and evolving state distributions.
- These methods are not turnkey for boat racing; the dependence structure and calibration window must be tested on race-level data.

### Adoption decision
- **Methodology candidate:** race-grouped chronological splits, horizon/phase-specific calibration checks, and explicit monitoring of temporal dependence.
- **Boat-race hypothesis:** untested until sufficient sequential replay data and settled race outcomes are available.
- **Production:** no automatic recalibration or prediction changes.

### References
- Tonkens et al. (2023), "Scalable Safe Long-Horizon Planning in Dynamic Environments Leveraging Conformal Prediction and Temporal Correlations": https://motionpredictionicra2023.github.io/proceedings/tonkens2023LHMPws.pdf
- Bakhtiaridoust et al. (2026), "Uncertainty Quantification via Invariant-Measure Conformal Prediction": https://arxiv.org/abs/2606.31607
- Dixit et al. (2022), "Adaptive Conformal Prediction for Motion Planning among Dynamic Agents": https://arxiv.org/abs/2212.00278

## Batch 044: Treating market odds as a calibrated consensus signal, not ground-truth probability

### Core idea
Pari-mutuel odds aggregate wagers and may contain useful collective information, but implied probabilities are not automatically unbiased estimates of true outcome probabilities. They also reflect takeout, bettor preferences, private information, pool size, and the set of competing outcomes.

### Research-backed methods
- Convert odds or pool shares into market-implied probabilities using the correct payout convention and takeout treatment; do not mix displayed gross odds with net probabilities.
- Evaluate calibration empirically: group predictions into probability bands and compare predicted probability with observed frequency, using chronological out-of-sample data.
- Test favorite/longshot bias rather than assuming its direction or magnitude transfers from another sport, country, or era.
- Estimate calibration separately by odds band, market type, pool size/liquidity, venue, and time-to-close when sample size supports it.
- Market probability is a useful benchmark and possible feature, but the market's forecast and the model's independent forecast should remain separately observable.
- Compare market-only, model-only, and combined forecasts. Combination weights must be learned only on past data and re-evaluated over time.

### Proposed boat-race implementation
- Preserve raw odds snapshots, pool shares if available, timestamp, market type, and source; document whether the displayed figure is provisional or final.
- For each trifecta combination, estimate empirical hit frequency by market-implied probability band and by favorite/longshot composition of the combination.
- Compare the independent racer/flow model against market implied probabilities using Brier score, log loss, calibration slope/intercept, and ranking metrics.
- Test whether market information adds value conditional on the existing model, using paired chronological holdouts and ablation.
- Separate predictive value from ticket value: a combination can be likely but poor value at its eventual payout; expected return calculations must account for takeout and uncertain final odds.
- Do not infer an individual racer is underrated merely because a combination has long odds; combination odds also depend on all other racers and the pool distribution.

### Evidence and limits
- Pari-mutuel research documents favorite-longshot bias and explains that final odds can reveal aggregated private information, while the market share is not necessarily an unbiased probability.
- Research findings vary by market, period, betting structure, and information environment. Studies of horse racing are methodological references, not direct evidence about Japanese boat racing.
- The project must estimate its own calibration curves for boat-race combination markets.

### Adoption decision
- **Methodology candidate:** keep market-implied probability as an independent benchmark and test its incremental value and calibration.
- **Boat-race hypothesis:** unknown until combination-level odds and settled outcomes are joined with correct timestamps.
- **Production:** no change to probability model or ticket selection.

### References
- Ottaviani & Sørensen (2009), "Surprised by the Parimutuel Odds?": https://www.aeaweb.org/articles?id=10.1257/aer.99.5.2129
- Smith & Vaughan Williams (2010), "Forecasting horse race outcomes: New evidence on odds bias in UK betting markets": https://www.sciencedirect.com/science/article/pii/S0169207009002155
- Hurley & McDonough (1996), "The favourite-longshot bias in parimutuel betting": https://www.sciencedirect.com/science/article/pii/S0165176596008701
- Kurihara & Tutiya (2021), "Efficient Micro-Behaviors in Pari-mutuel Betting System and FL Bias": https://unryu.org/top-english/keiba/

## Batch 045: Separating informative late market movement from random pool noise

### Core idea
In pari-mutuel markets, odds are provisional because later wagers change the pool and final payout. A late movement may contain information, but it can also reflect low liquidity, concentration of a few large bets, or ordinary volatility. The movement itself must be measured relative to its timing and market depth.

### Research-backed methods
- Store multiple time-stamped snapshots and calculate changes in implied probability or pool share, not just raw odds differences.
- Distinguish direction, magnitude, acceleration, and persistence of a move; a brief spike that reverses is different from a sustained repricing.
- Condition on pool size or available turnover where possible. The same percentage move in a small pool and a large pool need not carry the same information.
- Compare early, intermediate, and near-close market states. The final price can aggregate information unavailable in earlier snapshots, but should not be used as a pre-race feature if it was not available at the prediction timestamp.
- Test whether late movement predicts outcomes after controlling for the model's pre-market probability and baseline market probability.
- Avoid look-ahead leakage: predictions must use only odds snapshots captured before the declared decision cutoff; realized payout is an evaluation outcome, not a feature.

### Proposed boat-race implementation
- Define fixed snapshot windows relative to the official betting close (for example, several minutes before close and the final available pre-close snapshot); record actual timestamp and missingness rather than assuming every race has every snapshot.
- Derive normalized log-odds or implied-probability changes, rank changes, and persistence/reversal indicators for each combination.
- Add race-level pool concentration and market turnover if reliable data is available; mark unavailable pool data rather than proxying it with final odds.
- Evaluate incremental value in nested models: racer/flow model; model plus early market; model plus late movement. Keep each prediction timestamp explicit.
- Report Brier/log loss and calibration for probability forecasts, plus hit rate and ROI for the fixed six-ticket strategy. Pair all comparisons on the same settled races.
- Test whether late movement helps only certain categories (e.g. combinations containing a longshot) and correct for multiple subgroup comparisons.
- Evaluate final payout separately from forecast probability: a late odds shortening may improve estimated chance while reducing expected return.

### Evidence and limits
- A 2025 Japanese horse-racing study using interim odds reports that last-minute odds changes are associated with realized returns and can attenuate patterns seen using final odds alone.
- This is suggestive evidence that the path of odds can matter, but it concerns Japanese horse racing, not boat racing; it does not establish that a late move is a profitable or stable signal in boat-race markets.
- The boat-race project must test whether the effect survives chronological holdout, pool-size controls, and comparison with its existing independent model.

### Adoption decision
- **Methodology candidate:** timestamped market-path features and strict decision-time replay.
- **Boat-race hypothesis:** unverified; requires historical interim odds, timestamps, and market-depth data.
- **Production:** no change. Do not chase late odds movements or alter picks until out-of-time incremental performance is demonstrated.

### References
- Hanyu, Ishii, Otani & Teramoto (2025), "Are Final Market Prices Sufficient for Information Aggregation? Evidence from Last-Minute Dynamics in Parimutuel Betting": https://arxiv.org/abs/2509.14645
- Sørensen, "The Timing of Bets and the Favorite-Longshot Bias": https://web.econ.ku.dk/sorensen/Papers/tobaflb.pdf

## Batch 046: Testing ranking-model assumptions before using a six-boat finish-order distribution

### Core idea
A ranking model such as Plackett-Luce can convert boat-level strengths into a coherent probability distribution over complete finish orders. However, it assumes a particular sequential-choice structure: at each rank, the next finisher is selected from the remaining boats according to their relative worth. This structure is useful, but it may not capture race-specific pair interactions, tactical interference, or shared environmental shocks.

### Research-backed methods
- Treat a full finish order as a ranking observation, not as six unrelated independent position labels.
- Use Plackett-Luce as a transparent baseline because it yields a normalized probability distribution over permutations and can be extended to ties and partial rankings.
- Test its assumptions using pairwise residuals and subgroup calibration: if two boats' relative order changes systematically with the presence/style/course of a third boat, a simple independent-worth model may be inadequate.
- Compare with richer models that include covariates, latent groups, race-specific effects, or pairwise interaction terms; complexity must earn its place through out-of-time improvement.
- Use regularization or hierarchical shrinkage for sparse racer/course combinations. Ranking models can become unstable when the comparison network is disconnected or observations are sparse.
- Evaluate the full distribution with log loss or ranked probability scores where appropriate, and evaluate exact trifecta probabilities separately; top-1 accuracy alone is insufficient.

### Proposed boat-race implementation
- Fit a Plackett-Luce-style baseline using only pre-race inputs and a clearly defined race-level feature snapshot.
- Compare baseline ranking probabilities against an interaction-aware alternative that incorporates course matchup, first-mark route conflict, and racer-pair tendencies only when those features are available before the prediction cutoff.
- Test whether the implied pairwise probabilities are coherent and calibrated across venue, course, class, and confidence groups.
- Run posterior or bootstrap sampling of latent worth parameters to estimate uncertainty in exact first-three and trifecta probabilities.
- Check residual pairwise outcomes for systematic matchup effects; add interaction terms only for repeatable effects supported by adequate data.
- Use chronological race-level splits; never split boats or finish positions from the same race across train and test.
- Report full-order log score, top-3 set probability, exact trifecta calibration, six-ticket hit rate, and ROI as distinct metrics.

### Evidence and limits
- Plackett-Luce is a well-established ranking distribution and its extensions handle ties and partial rankings; Bayesian approaches can provide uncertainty estimates and have been demonstrated on sports-driver rankings.
- The core model's independence/choice assumptions are substantive, not guaranteed truths. Boat races are interactive physical contests, so it should be a baseline to challenge rather than a final assumed structure.
- A ranking distribution can be mathematically coherent yet poorly calibrated or economically unprofitable.

### Adoption decision
- **Methodology candidate:** add a ranking-distribution baseline and compare it with interaction-aware alternatives.
- **Boat-race hypothesis:** untested; no claim that Plackett-Luce will improve current predictions.
- **Production:** no change until chronological validation demonstrates incremental benefit.

### References
- Turner et al. (2020), "Modelling rankings in R: the PlackettLuce package": https://link.springer.com/article/10.1007/s00180-020-00959-3
- Guiver & Snelson (2009), "Bayesian Inference for Plackett-Luce Ranking Models": https://mlanthology.org/icml/2009/guiver2009icml-bayesian/
- Aoki-Sherwood et al. (2025), "When the Universe is Too Big: Bounding Consideration Probabilities for Plackett-Luce Rankings": https://proceedings.mlr.press/v258/aoki-sherwood25a.html

## Batch 047: Handling partial, tied, and disrupted race outcomes without creating biased training labels

### Core idea
Not every observed race produces a clean, comparable complete ranking for all six boats. Disqualifications, non-finishes, dead heats/ties, abandoned races, incomplete source joins, and missing result fields represent different data-generating situations. Converting all of them into ordinary last-place finishes or dropping them without analysis can bias estimates.

### Research-backed methods
- Distinguish a genuine observed low rank from a missing or censored rank; missingness is not itself a finishing position.
- Ranking methods can model partial rankings and ties, but the meaning of a partial order must be defined from the event rules and data source.
- Use explicit outcome states for ordinary classified finish, tie/dead heat, disqualification/penalty, non-finish, race abandonment/void, and unknown/missing result. Do not collapse categories without a documented rule.
- Model ordinary finish order separately from incident/administrative outcome when the prediction target requires it; a two-stage or competing-outcome structure may be more interpretable.
- Check whether excluded or partial-result races differ systematically by venue, course, weather, racer, or model confidence. Complete-case evaluation can be biased if exclusions are not random.
- Keep official settlement and betting-return treatment separate from sporting-order labels; the ticket settlement source is authoritative for financial evaluation.

### Proposed boat-race implementation
- Build a result-state taxonomy from official result fields and settlement records before training; record source field, mapping rule, and unresolved categories.
- Preserve raw official status codes alongside normalized categories so mapping changes can be audited.
- For each race, record whether the complete six-boat order is valid, partially observed, tied, disrupted, void, or unresolved.
- Use complete classified finishes for the primary full-order model, then conduct sensitivity analysis with suitable partial-ranking or competing-event methods for other categories.
- Evaluate incident/disruption prediction separately from clean-race finish-order prediction; do not let incident outcomes masquerade as racer skill.
- Compare included versus excluded race profiles and publish coverage rates by date, venue, and class.
- For ROI, use the actual official settlement result and actual stake/void rules; do not infer payouts from a reconstructed sporting rank.
- Freeze label mappings and test them against manually audited samples before any model comparison.

### Evidence and limits
- Ranking-data literature provides principled methods for ties and partial rankings, but does not decide how a specific sport's official statuses should be interpreted.
- Censoring and missing-data assumptions matter: treating an unobserved rank as if it were observed can distort both ability estimates and model calibration.
- The correct boat-race taxonomy must be derived from authoritative official result and settlement definitions; this note does not assert a mapping for any specific status code.

### Adoption decision
- **Methodology candidate:** preserve raw status, distinguish partial/tied/disrupted outcomes, and report complete-case coverage plus sensitivity analyses.
- **Boat-race hypothesis:** taxonomy and impact remain to be verified against official result/settlement records.
- **Production:** no changes to picks or labels until mappings are audited and the evaluation impact is measured.

### References
- Turner et al. (2020), "Modelling rankings in R: the PlackettLuce package": https://link.springer.com/article/10.1007/s00180-020-00959-3
- "An R package for analyzing and modeling ranking data" (2013): https://pmc.ncbi.nlm.nih.gov/articles/PMC3665468/
- Guiver & Snelson (2009), "Bayesian Inference for Plackett-Luce Ranking Models": https://mlanthology.org/icml/2009/guiver2009icml-bayesian/

## Batch 048: Point-in-time feature provenance and exact prediction-time replay

### Core idea
A feature is valid only if both the underlying event and the value's availability to the prediction system precede the declared prediction cutoff. Historical databases often contain corrected or finalized values that were not available at the time. Rebuilding old predictions from today's latest records can therefore create hindsight leakage even when the event date is in the past.

### Research-backed methods
- Define a forecast contract for every model: target, prediction timestamp, allowed information cutoff, and intended decision/execution time.
- Store event time, source publication/update time, ingestion/received time, and revision/version time separately.
- Build point-in-time features with an as-of rule: use only the latest valid record whose availability timestamp is no later than the prediction cutoff.
- Treat odds, exhibition times, weather, racer comments, motor maintenance updates, and entry/status changes as time-varying observations; the final settled value is not automatically valid for an earlier forecast.
- Historical aggregates must be computed from prior eligible observations only. Fit imputation, scaling, target encoding, feature selection, and other learned transforms inside the training period.
- Preserve the original prediction input snapshot and transformation/model version so a historical forecast can be replayed exactly.
- A corrected source value should create a new version, not silently overwrite the value that was visible to the original prediction.

### Proposed boat-race implementation
- Attach prediction_at, feature_cutoff_at, source timestamp, ingestion timestamp, and data-version identifiers to every race prediction.
- Define distinct forecast modes if the system makes predictions at different times (e.g. before exhibition, after exhibition, near betting close); each mode has its own valid information set.
- For every feature, document its earliest reliable availability and whether it can be revised after publication.
- Build an as-of snapshot for each prediction and store a content hash; replay must reproduce the same feature values and candidate rankings.
- Keep final result, final payout, post-start events, and later odds snapshots strictly in evaluation tables, never in pre-race feature joins.
- Add automated leakage tests: perturb or delete all post-cutoff records and confirm the historical prediction does not change; insert a later source revision and confirm the old snapshot remains unchanged.
- If source timestamps are missing or unreliable, mark the field unavailable for strict historical replay rather than assuming it was known.

### Evidence and limits
- Sports-analytics methodology reviews identify timing mismatch, leakage, and dependent observations as major causes of optimistic evaluation; model usefulness depends on matching the actual decision moment.
- Point-in-time data design is a general engineering principle. It does not by itself improve predictive accuracy, but it makes measured performance credible.
- The boat-race source-specific publication and correction delays need to be measured rather than guessed.

### Adoption decision
- **Methodology candidate:** explicit forecast contract, event/availability/revision timestamps, immutable snapshots, and leakage perturbation tests.
- **Boat-race hypothesis:** source-specific timing quality remains to be audited.
- **Production:** no pick changes; snapshot/provenance controls are research infrastructure and must be validated separately.

### References
- "Deployability of machine-learning prediction models in elite and high-level team sports: a task-specific systematic review" (2026): https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2026.1920214/full
- "Methodology and evaluation in sports analytics: challenges, approaches, and lessons learned" (2024): https://link.springer.com/article/10.1007/s10994-024-06585-0
- "Sports Prediction Model Validation: Backtesting Without Leakage" (2026): https://sportsdataapi.cloud/resources/sports-prediction-model-validation/
- Kaufman et al. (2012), "Leakage in Data Mining: Formulation, Detection, and Avoidance": https://dl.acm.org/doi/10.1145/2382577.2382579

## Batch 049: Evaluating dependent races, repeated racers, and shared series conditions

### Core idea
Race records are not always independent. The same racer may appear repeatedly, several races may share a venue-day weather regime or series context, and multiple rows may be generated from the same race (different prediction times, combinations, or video frames). Randomly splitting these records can place highly related information on both sides of evaluation and exaggerate generalization.

### Research-backed methods
- Identify the unit of dependence before splitting: race, racer, venue-day, series, and prediction snapshot can all create clusters.
- Keep all rows derived from one race in the same fold; do not split boats, combinations, frames, or prediction snapshots from that race across train and test.
- Use chronological blocked evaluation for future-race performance, and add grouped stress tests when the intended claim concerns unseen racers, venues, or series.
- Distinguish two deployment questions: predicting future races involving familiar racers (time-forward split) and generalizing to racers or venues not represented in training (group-held-out split). These are different estimands.
- When estimating uncertainty in performance metrics, use race- or day-level clustering/bootstrap rather than treating every combination or video frame as independent.
- For repeated appearances, ensure racer-history features are built only from races completed and published before the target prediction cutoff.
- Avoid leakage through series-level aggregates that include later races from the same series or same-day outcomes.

### Proposed boat-race implementation
- Assign stable IDs for race, venue-day, series, racer, prediction snapshot, and video segment.
- Primary evaluation: chronological race-level walk-forward, keeping all derived rows for a race together.
- Secondary robustness evaluations: hold out entire venue-days or series blocks; optionally hold out racer IDs to test cold-start generalization, while acknowledging this is not the same as normal deployment.
- Calculate confidence intervals for hit rate, ROI, calibration, and subgroup differences by resampling race-days or race clusters.
- Compare per-race and per-day metrics; do not count six tickets, 20 combinations, or thousands of frames as independent observations.
- Construct racer trend, period/class, motor-use, and series-form features with strict as-of histories. Verify that no later race in the same series contributes to an earlier prediction.
- Report performance separately for familiar versus rarely seen racers and for well-covered versus sparse venue/course groups.
- Preserve a fixed final chronological test block that is not repeatedly consulted during model iteration.

### Evidence and limits
- Sports analytics research emphasizes temporal and subject dependence; ordinary random folds can overstate performance when related observations cross train/test boundaries.
- Grouped validation answers a different question from time-forward validation. A model can perform well on future races with familiar racers yet poorly on unseen racers, or vice versa.
- Cluster-aware uncertainty estimates improve honesty of reported precision but do not make a weak model predictive.

### Adoption decision
- **Methodology candidate:** race-level grouping, chronological primary evaluation, venue-day/series robustness tests, and cluster-aware uncertainty intervals.
- **Boat-race hypothesis:** the magnitude of dependence must be measured in the actual race history.
- **Production:** no change until a paired, leakage-safe comparison establishes a durable improvement.

### References
- "Methodology and evaluation in sports analytics: challenges, approaches, and lessons learned" (2024): https://link.springer.com/article/10.1007/s10994-024-06585-0
- Scikit-learn, "Cross-validation: evaluating estimator performance — grouped data": https://scikit-learn.org/stable/modules/cross_validation.html
- "Deployability of machine-learning prediction models in elite and high-level team sports: a task-specific systematic review" (2026): https://pmc.ncbi.nlm.nih.gov/articles/PMC13661197/

## Batch 050: Converting prediction quality into an explicit bet / no-bet decision

### Core idea
A probability forecast is not itself a betting decision. The action depends on the forecast, the available payout, uncertainty in both, the fixed ticket budget, and the consequences of a losing stake. A model can rank outcomes well yet fail to identify any ticket with positive expected value after takeout and payout uncertainty.

### Research-backed methods
- Separate predictive evaluation from decision evaluation: probability calibration and proper scoring rules assess forecasts; expected utility or net-benefit criteria assess actions.
- Define the action set explicitly, including no bet. A model should be allowed to decline when the expected advantage is too small or too uncertain.
- Use decision-curve / utility analysis to compare strategies over a range of plausible cost-benefit assumptions rather than selecting a threshold solely to maximize historical hit rate.
- Distinguish association from intervention: feature importance does not show that changing or selecting a feature causes a better outcome.
- Account for uncertainty in probability estimates and payout estimates. A positive point estimate of expected value is not enough if plausible estimation error makes the edge disappear.
- Compare against simple baselines: always use the fixed six-ticket policy, market-only selection, model-only selection, and no-bet / selective prediction at matched race coverage.

### Proposed boat-race implementation
- For each candidate trifecta, estimate hit probability and expected gross payout separately; calculate expected net return after stake and applicable settlement rules.
- Define a pre-registered edge threshold and uncertainty requirement. If the lower confidence bound of expected net value does not exceed the chosen margin, classify as no-bet or research-only rather than forcing a ticket.
- Because the user's established research format is three main plus three backup tickets, evaluate both fixed six-ticket coverage and selective subsets without silently changing the requested format.
- Report coverage (fraction of races on which a strategy bets), hit rate conditional on betting, profit/ROI per race and per yen staked, and results on all races including no-bet cases.
- Run sensitivity analysis across conservative, central, and optimistic payout estimates; use only payout information available at the decision cutoff for forecasts.
- Compare the strategy on the same chronological race set and account for selection bias from tuning thresholds on repeated backtests.
- Keep a transparent reason code for every no-bet decision: low estimated probability, poor price, high uncertainty, missing data, or model disagreement.

### Evidence and limits
- Sports-forecasting research distinguishes predictive accuracy from profitability and recommends reporting both.
- Decision-curve analysis offers a framework for evaluating the net benefit of actions across thresholds, but its utility assumptions must be made explicit and adapted to the betting context.
- This is a decision framework, not evidence that abstaining or any particular threshold will make boat-race betting profitable.

### Adoption decision
- **Methodology candidate:** explicit no-bet option, uncertainty-aware edge threshold, coverage reporting, and forecast-vs-action metrics.
- **Boat-race hypothesis:** whether selective betting improves realized ROI without unacceptable coverage or upside loss is untested.
- **Production:** no change to the existing six-ticket format or stake allocation without paired out-of-time evidence and explicit approval.

### References
- "Artificial data in sports forecasting: a simulation framework for analysing predictive models in sports" (2022): https://link.springer.com/article/10.1007/s10257-022-00560-9
- "From Prediction to Decision Support: A Critical Review and Six-Layer Framework for Responsible Artificial Intelligence in Sport Science" (2026): https://www.mdpi.com/2673-2688/7/9/343
- "Methodology and evaluation in sports analytics: challenges, approaches, and lessons learned" (2024): https://link.springer.com/article/10.1007/s10994-024-06585-0

## Batch 051: Measuring ticket overlap and diversification under uncertain race outcomes

### Core idea
Six tickets are not six independent chances. Combinations can share the same axis boat, the same first-two order, or the same race scenario. A ticket set may look varied while all six lose under one common race development. Portfolio-style diversification should therefore be measured against joint race scenarios and payout outcomes, not by counting distinct combinations alone.

### Research-backed methods
- Evaluate a candidate set as a portfolio of mutually exclusive outcome claims with shared underlying race uncertainty.
- Measure overlap at several levels: shared boats, shared ordered pairs, shared first-three subsets, and shared tactical scenario assumptions.
- Estimate joint ticket-set performance under complete finish-order scenarios; do not multiply ticket probabilities as if the tickets were independent.
- Under uncertain probability and payout estimates, compare expected return with robust or distributionally robust objectives that examine plausible alternative outcome distributions.
- Diversification can improve the chance that at least one candidate performs well in some portfolio-selection problems, but it is not guaranteed to improve expected return and can be harmful when it dilutes the strongest edge.
- Report concentration and downside exposure as well as hit rate and mean ROI; high average return can conceal a strategy dependent on rare, high-payout outcomes.

### Proposed boat-race implementation
- For each six-ticket set, calculate a structural overlap profile: common axis racer, shared pair order, shared top-three membership, and common first-mark / escape / attack scenario.
- Build a scenario matrix where rows are plausible full six-boat finish orders and columns are the six tickets; compute ticket-set hit, payout, and loss for each scenario.
- Compare the current main-three / backup-three set with alternatives under identical predicted probabilities, odds snapshots, and race outcomes.
- Measure probability mass covered by the six tickets, probability of at least one hit, expected payout, expected net return, worst-case or lower-tail return, and concentration in high-payout outcomes.
- Use uncertainty sets around finish-order probabilities and final payout estimates; select only ticket sets whose performance is not dependent on a single fragile probability estimate.
- Preserve the role of the backup group: determine whether it contributes genuinely different scenario coverage or merely duplicates the main group at a lower confidence.
- Evaluate paired by race and chronological holdout; do not optimize the six-ticket overlap on the same period used for final reporting.
- Keep the requested six-ticket output intact in user-facing predictions while using overlap analysis as an internal evaluation layer.

### Evidence and limits
- Portfolio optimization research shows that selecting a small set of candidates can be framed as a diversification problem under uncertain payoffs; the benefit depends on the objective and uncertainty assumptions.
- Multiple-outcome betting research shows that bets can interact through shared wealth and mutually exclusive outcomes; analyzing each ticket in isolation can miss portfolio effects.
- These studies do not prove that a diversified trifecta set outperforms a concentrated set in boat racing. Exact race-order probabilities and payout distributions must be evaluated empirically.

### Adoption decision
- **Methodology candidate:** scenario-based joint evaluation of all six tickets, overlap metrics, and robust sensitivity analysis.
- **Boat-race hypothesis:** the backup tickets' incremental coverage and value remain to be measured.
- **Production:** no ticket-construction changes until the current set is compared on paired chronological holdouts.

### References
- Liu, Liu & Teo (2023), "Picking winners: Diversification through portfolio optimization": https://journals.sagepub.com/doi/10.1111/poms.14013
- Whelan (2024), "On Optimal Betting Strategies With Multiple Mutually Exclusive Outcomes": https://www.karlwhelan.com/Papers/BER.pdf
- "Artificial data in sports forecasting: a simulation framework for analysing predictive models in sports" (2022): https://pmc.ncbi.nlm.nih.gov/articles/PMC9199346/

## Validation rules for future notes
1. Separate facts available before betting close from post-race facts.
2. Record source, observation window, sample size, exclusions, and calculation method.
3. Treat venue/operator descriptions as hypotheses, not measured predictive effects.
4. Require chronological holdout testing; never use random splits that leak future conditions.
5. Report hit rate, ROI/profit, calibration, and longshot performance separately.
6. Keep production predictions unchanged until an independently validated improvement is approved.


## Batch 052 — Forecast ensemble diversity, disagreement, and recalibration

### Research question
When several research models or specialist modules disagree, does combining them improve the full race-order probability distribution, or does it merely average correlated errors and create overconfident probabilities?

### Evidence from forecasting research
- Forecast-combination research identifies diversity of forecast errors—not simply different model names—as a key potential source of combination gains. Highly correlated errors make nominally different models redundant and can make estimated weights unstable.
- Probability forecasts cannot safely be assumed to remain calibrated after a simple weighted average. Even individually calibrated probability forecasts can become miscalibrated when pooled; post-combination calibration should therefore be tested.
- Time-varying component skill motivates chronological, rolling evaluation of combination weights rather than permanently fixed weights. Bayesian model averaging and nonlinear recalibration are candidate methods, not guaranteed improvements for boat racing.

### Boat-race application
1. Preserve separate probability outputs from distinct components: baseline/race-order model, venue-course flow model, racer-form model, motor/exhibition model, and video-derived state model when available.
2. On identical prediction-time rows, calculate each component's forecast error and pairwise error correlation. Also record how often components make materially different top-three, first-place, and ordered-trifecta forecasts.
3. Distinguish useful disagreement from random noise: a component is valuable only if its unique information improves chronological holdout scores or captures outcomes missed by the others.
4. Compare equal-weight pooling, historically skill-weighted pooling, regularized stacking trained only on past out-of-fold predictions, and a simple strongest-component baseline.
5. Calibrate the combined probabilities on a separate earlier calibration window; evaluate calibration on a later untouched window. Never calibrate on the same outcomes used to report final performance.
6. Use rolling weights with shrinkage toward equal weights so small samples cannot cause a specialist module to dominate abruptly. Set minimum sample and stability thresholds before testing.
7. Evaluate full finish-order probabilities with proper scoring rules where possible, plus top-three and trifecta hit rate, ROI, drawdown, and longshot contribution. Report each component and the combined model side by side.
8. Run ablations: remove one component at a time, and compare the combined forecast with/without it. A component that changes ticket picks but does not improve probability scores or decision value is not automatically useful.
9. Record model disagreement as an uncertainty flag. If disagreement is high and historical calibration is weak in that subgroup, lower confidence or abstain rather than force a confident six-ticket set.
10. Do not interpret component disagreement as evidence that one model has spotted a hidden race factor; inspect the input provenance and pre-race availability first.

### Proposed experiment
- Freeze component predictions for each race before the result is known.
- Build out-of-fold historical component predictions using chronological folds.
- Estimate error correlations and compare the four combination strategies above on the same races.
- Use date-block bootstrap or another time-aware uncertainty estimate for differences in log score/Brier score and downstream ticket performance.
- Require improvement over the strongest single component on later chronological holdouts, with no material deterioration in calibration, ROI, or drawdown.
- Keep the user-facing three-main/three-backup format unchanged; ensemble research changes internal probability estimation only.

### Adoption decision
- **Methodology candidate:** measure error diversity, use leakage-safe out-of-fold stacking, and recalibrate pooled probabilities.
- **Boat-race hypothesis:** specialist disagreement may add useful information, but its value is unproven until paired chronological tests.
- **Production:** no ensemble-weight or ticket changes until the experiment passes the predeclared holdout and stability criteria.

### References
- "Forecast combinations: An over 50-year review" (International Journal of Forecasting, 2023): https://www.sciencedirect.com/science/article/abs/pii/S0169207022001480
- Ranjan & Gneiting (2010), "Combining probability forecasts": https://academic.oup.com/jrsssb/article/72/1/71/7076442
- van der Meer et al. (2024), "CRPS-based online learning for nonlinear probabilistic forecast combination": https://www.sciencedirect.com/science/article/pii/S0169207023001371
- Raftery et al. (2005), "Using Bayesian Model Averaging to Calibrate Forecast Ensembles": https://journals.ametsoc.org/doi/full/10.1175/MWR2906.1


## Batch 053 — Delayed result labels and leakage-safe sequential learning

### Research question
How should the research pipeline evaluate and update predictions when race results, payouts, corrections, or joined source records arrive later than the original prediction?

### Evidence from forecasting and stream-learning research
- Online-learning theory treats delayed feedback as a distinct problem: an algorithm cannot safely behave as if every prediction's true outcome is immediately available. Delay can affect learning performance and update timing.
- Research on delayed-label data streams proposes evaluation procedures that explicitly account for verification latency, rather than silently treating not-yet-labelled cases as failures or dropping them without accounting.
- Prequential evaluation follows a test-then-train discipline: score a forecast using its eventual truth before allowing that observation to influence later model updates. Sliding windows can help monitor non-stationary streams, but window choice must be validated rather than assumed optimal.

### Boat-race application
1. Give every race prediction a stable race key and immutable prediction timestamp; separately record when the official result, payout, and any correction became available.
2. Maintain explicit result states: pending, settled-valid, cancelled/invalid, corrected, and source-join-failed. Never merge these states into one generic missing value.
3. Do not count pending races as misses, wins, or zero-return bets. Report prediction coverage and settlement coverage alongside hit rate and ROI.
4. When a result arrives, evaluate the frozen prediction made before the cutoff. Only after evaluation may the result enter a future training window.
5. If a result or payout is later corrected, preserve the original record and append a versioned correction event; recompute affected metrics with an auditable correction trail.
6. Track label latency by venue, race, source, and outcome type. A systematic delay or missing join may create apparent performance differences if some race groups settle later than others.
7. For rolling updates, define the eligible training set as records whose labels were available before the next prediction timestamp—not simply races that occurred earlier.
8. Compare fixed-window, sliding-window, and fading-weight evaluations on chronological data. Avoid allowing the latest unsettled races to distort the apparent recent hit rate or ROI.
9. Freeze a reporting cutoff for every evaluation snapshot. Late-arriving labels should update a new snapshot, not silently rewrite a previously reported result.
10. Keep the current model frozen while evaluating a candidate online-update policy; compare both on the same future races and the same label-availability rules.

### Proposed experiment
- Replay historical predictions in timestamp order using each result's actual availability time where recorded.
- Compare a naive immediate-label simulation with a delay-aware test-then-train replay.
- Measure coverage, label latency distribution, score/ROI changes, and how often the eligible training set differs.
- Test sliding windows and fading weights only after the delay-aware baseline is correct.
- Require exact prediction-time feature availability and preserve pending/unsettled races in the denominator of coverage, not the hit-rate denominator.

### Adoption decision
- **Methodology candidate:** versioned outcome events, explicit pending/settled states, and delay-aware prequential replay.
- **Boat-race hypothesis:** settlement and source-join delays may distort recent performance summaries; quantify before adapting the model.
- **Production:** no online learning or automatic retraining until delayed-label replay is implemented and independently validated.

### References
- Joulani, György & Szepesvári (2013), "Online Learning under Delayed Feedback": https://proceedings.mlr.press/v28/joulani13.html
- Grzenda, Gomes & Bifet (2020), "Delayed labelling evaluation for data streams": https://link.springer.com/article/10.1007/s10618-019-00654-y
- "Experimenting with prequential variations for data stream learning evaluation" (2018): https://onlinelibrary.wiley.com/doi/10.1111/coin.12208

## Batch 054 — Informative missingness and source-availability bias

### Research question
When exhibition times, racer comments, motor details, odds snapshots, or video-derived observations are absent, is the absence random—or does it systematically reflect the source, venue, race type, timing, or operational conditions?

### Evidence from missing-data research
- Missingness can itself carry information when the observation process depends on the underlying state or on decisions about what to measure. However, using missingness as a predictor can also reduce transportability when source or recording procedures change.
- Empirical studies of missing indicators show that adding a missingness flag does not reliably improve performance in every setting. It should be tested as a candidate feature, not adopted as a universal rule.
- Imputation and complete-case analysis can produce different stability profiles; a pipeline must preserve which values were observed, inferred, or unavailable.

### Boat-race application
1. For each feature, store value, observed/missing status, missing reason when known, source, retrieval timestamp, and source-version/provenance.
2. Separate structural absence (feature not offered for that race), source failure (request or parser error), delayed publication, and genuine unavailable data.
3. Never replace missing exhibition or motor information with zero. Zero is a real value and must remain distinguishable from absence.
4. Compare complete-case, training-fold-only imputation, and missingness-indicator variants using the same chronological holdouts.
5. Test whether missingness rates vary by venue, date, race number, source, class, or market state; report subgroup coverage before interpreting model performance.
6. If missingness is predictive, check whether the relationship persists when the source pipeline, publication schedule, or venue mix changes.
7. Keep imputation parameters learned only from the training period. Do not use future race values or full-dataset averages to fill earlier predictions.
8. Add source-coverage and feature-availability dashboards so a model improvement cannot be caused merely by evaluating an easier subset of races.
9. For video-derived features, distinguish no footage, footage inaccessible, poor visibility, occlusion, and tracking failure; do not conflate these with a neutral race-state measurement.
10. Report both full eligible-race performance and performance on the subset with complete data, with clear coverage denominators.

### Proposed experiment
- Build a missingness audit by feature × venue × date × source.
- Compare imputation and missing-indicator variants against a no-indicator baseline using time-ordered training and holdout windows.
- Run a source-shift test: train under one coverage regime and evaluate under another.
- Measure predictive score, calibration, hit rate, ROI, sample coverage, and variance across dates.
- Reject any apparent gain that disappears after matching the race population or controlling for coverage differences.

### Adoption decision
- **Methodology candidate:** preserve missingness reasons and provenance; test indicators and imputation separately.
- **Boat-race hypothesis:** source availability may create selection bias in current race samples; its magnitude is unknown until audited.
- **Production:** no blanket missing-indicator or imputation change until chronological and source-shift validation passes.

### References
- Weiskopf & Weng (2013), "Methods and dimensions of electronic health record data quality assessment": https://academic.oup.com/jamia/article/20/1/144/2909199
- "Informative presence and observation in routine health data: A review of methodology for clinical risk prediction" (2021): https://academic.oup.com/jamia/article/28/1/155/5961436
- "Imputation and Missing Indicators for Handling Missing Longitudinal Data" (2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC11924964/


## Batch 055 — Value-of-information prioritization for additional race data

### Research question
When more pre-race information could be collected—such as exhibition details, racer comments, motor maintenance history, odds snapshots, or video frames—which observation is worth acquiring first, and when should the system stop collecting and finalize its forecast?

### Evidence from information-acquisition research
- Active feature-value acquisition treats data collection as a sequential decision: acquire a feature only when its expected marginal benefit justifies its acquisition cost.
- The value of an observation depends on the decision it could change, not merely on whether it reduces statistical uncertainty. A feature may improve a general-purpose score yet have no effect on the six-ticket decision; conversely, a small probability update near a ticket-selection boundary may change the selected combination.
- Recent active-feature-acquisition surveys frame the problem as sequential planning under partial observability, with cost-aware, model-based, model-free, and hybrid approaches. These methods are general frameworks, not validated boat-race strategies.

### Boat-race application
1. Define each possible acquisition action precisely: retrieve a missing exhibition time, inspect a racer comment, obtain a maintenance record, capture a late odds snapshot, or inspect a particular video segment.
2. Estimate the expected marginal change in the target decision after each possible observation, integrating over plausible values of that observation.
3. Measure value against multiple objectives separately: improvement in finish-order probability score, change in calibrated confidence, change in six-ticket coverage, and expected net utility under the stated stake/payout assumptions.
4. Subtract acquisition cost: retrieval latency, API limits, manual review time, compute cost, and risk that the information arrives after the prediction cutoff.
5. Prioritize information with high expected decision value per unit cost; do not automatically prioritize the easiest-to-collect feature or the feature with the largest raw correlation.
6. Use historical replay to estimate the distribution of possible observation values and their downstream impact. Prevent look-ahead by using only information available at the relevant pre-race timestamp.
7. Track whether an observation actually changes the selected tickets, confidence, or bet/no-bet decision. If it rarely changes decisions and does not improve probability quality, lower its acquisition priority.
8. Include an explicit stop rule: stop acquiring when the best remaining expected value is below its cost, when the prediction cutoff is reached, or when remaining information cannot alter the decision within a meaningful tolerance.
9. Account for dependencies between observations. For example, a second video view may add little after the same turn trajectory has already been measured; estimate conditional marginal value rather than summing isolated feature values.
10. Report acquisition coverage and cost alongside model performance so that apparent improvements are not achieved by expensive, selectively available manual review.

### Proposed experiment
- Choose a manageable set of candidate observations and replay historical races where their values are available.
- For each race, hide one or more candidate features, estimate the forecast and six-ticket decision, then reveal candidate observations one at a time in historical timestamp order.
- Estimate the expected marginal gain and cost for each acquisition policy: fixed collection, random collection, single-feature greedy value, and dependency-aware sequential selection.
- Compare on identical chronological holdouts using proper probability scores, decision changes, ticket hit rate, ROI, acquisition count, latency, and coverage.
- Include a no-extra-information baseline and an oracle upper bound only as a diagnostic; never report the oracle as an achievable strategy.
- Require repeatable gains across dates and venues before automating an acquisition policy.

### Adoption decision
- **Methodology candidate:** prioritize additional data by expected marginal decision value per acquisition cost, with an explicit stopping rule.
- **Boat-race hypothesis:** late exhibition, comment, odds, or video observations may have different value depending on how close the current forecast is to a ticket/decision boundary; this must be measured.
- **Production:** no new manual data-collection burden and no acquisition-policy change until historical replay shows positive incremental value and operational feasibility.

### References
- Saar-Tsechansky, Melville & Provost (2009), "Active Feature-Value Acquisition," Management Science 55(4), 664–684: https://research.ibm.com/publications/active-feature-value-acquisition
- Rahbar et al. (2023), "Efficient Online Decision Tree Learning with Active Feature Acquisition": https://ijcai.org/proceedings/2023/463
- Aronsson, Rahbar & Chehreghani (2026), "A Survey on Active Feature Acquisition Strategies": https://ijcai.org/proceedings/2026/860
- Tavana, Santos-Arteaga & Di Caprio (2018), "The value of information as a verification and regret-preventing mechanism in algorithmic search environments": https://www.sciencedirect.com/science/article/pii/S0020025518302111


## Batch 056 — Shift-aware probability calibration with a safe fallback

### Research question
When the race population or feature distribution changes, how can probability calibration adapt without allowing a small or unusual recent sample to destabilize the forecast?

### Evidence from forecasting research
- Probabilistic forecasts should be sharp only subject to calibration; confidence concentration is not valuable when stated probabilities do not match observed frequencies. Proper scoring rules assess probabilistic quality, while reliability diagnostics expose systematic over- or under-confidence.
- Distribution shift can affect both the input distribution and the relationship between inputs and outcomes. Time dependence makes ordinary independent-sample guarantees unreliable without additional assumptions.
- Recent 2026 research proposes online, model-agnostic calibration under temporal dependence and distribution shift, using a guarded residual correction that can revert to a fixed forecasting backbone. This is a research direction, not evidence that the same method will improve boat-race forecasts.

### Boat-race application
1. Keep the existing probability model as a stable backbone. Treat any adaptive calibration layer as a separate, reversible component.
2. Monitor shift indicators separately: feature-distribution change, race-outcome/base-rate change, and calibration-error change. Do not infer concept drift from a single unusual race or a change in input mix alone.
3. Use rolling, chronological windows to assess calibration by relevant groups such as venue, course, weather band, confidence band, and prediction horizon, but apply minimum-sample and uncertainty thresholds before acting on subgroup estimates.
4. Compare global calibration, subgroup calibration with shrinkage toward global estimates, and time-adaptive calibration. Avoid fully independent tiny-sample calibrators for every venue/course cell.
5. Add a gated correction: activate it only when recent out-of-sample evidence indicates a stable calibration error and the corrected forecast improves a predeclared proper score. Otherwise revert to the backbone probabilities.
6. Keep the calibration update predict-then-update: a race outcome can affect only forecasts made after that outcome became available.
7. Distinguish probability calibration from ranking quality. A recalibrator may improve reliability without improving which racers are ranked first; report both.
8. Evaluate complete finish-order probabilities where available, and separately evaluate first-place, top-three, and ordered-trifecta probabilities. Do not calibrate only the six selected tickets and mistake that for a calibrated race model.
9. Use log score or Brier score for appropriate event probabilities, plus calibration plots/reliability tables, hit rate, ROI, drawdown, and coverage. Treat ROI as noisy and payout-sensitive rather than a substitute for probability scoring.
10. Trigger rollback if the adaptive layer worsens calibration, score, or stability on a later chronological window, or if the shift detector repeatedly activates without measurable benefit.

### Proposed experiment
- Freeze the current backbone predictions and construct a chronological calibration stream from exact prediction-time snapshots.
- Compare no recalibration, one global rolling recalibrator, hierarchical subgroup recalibration with shrinkage, and a gated adaptive correction.
- Use at least one untouched later period and report results by date block and venue/course subgroup, with uncertainty intervals.
- Stress-test sudden, gradual, and recurring distribution shifts by replaying historical regimes; do not randomly shuffle races.
- Require the adaptive method to beat the unchanged backbone on proper scores and maintain acceptable subgroup reliability before considering any ticket or stake changes.

### Adoption decision
- **Methodology candidate:** guarded, shift-aware calibration with shrinkage and an automatic fallback to the fixed backbone.
- **Boat-race hypothesis:** venue/course-specific calibration may drift at different rates, but sample sizes may be too small for unrestricted local adaptation.
- **Production:** no adaptive calibration or model update until exact-input chronological tests show repeatable improvement and rollback behavior is verified.

### References
- Gneiting & Raftery (2007), "Strictly Proper Scoring Rules, Prediction, and Estimation": https://www.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf
- Huang, Ma & Michailidis (2026), "Model-Agnostic Online Certificate-Driven Calibration for Time Series Forecasting Under Distribution Shift": https://proceedings.mlr.press/v337/huang26b.html
- Gneiting, Balabdaoui & Raftery (2007), "Probabilistic Forecasts, Calibration and Sharpness": https://academic.oup.com/jrsssb/article/69/2/243/7109375
- Graziani et al. (2021), "Probabilistic recalibration of forecasts": https://www.sciencedirect.com/science/article/pii/S016920701930158X


## Batch 057 — Same-day workload, race spacing, and within-series performance changes

### 1. A racer's earlier races may be a context variable, not an automatic fatigue penalty
- Research basis:
  - https://pubmed.ncbi.nlm.nih.gov/39898623/ (2025 study of repeated exercise sessions within 24 hours; examines accumulated fatigue and performance).
  - https://onlinelibrary.wiley.com/doi/10.1002/ejsc.70142 (successive-day middle-distance performance; highlights that repeated efforts can impair performance in some sports, while other settings show little effect).
  - https://journals.physiology.org/doi/full/10.1152/japplphysiol.00429.2001 (time-varying performance/fatigue response model).
- Transfer limitation: these are not boat-racing studies. A short boat race has different physical demands, and the evidence does not establish that a racer becomes slower later in a meeting.
- Research hypotheses:
  1. Record each racer's race count on the day, elapsed time since the previous start, and cumulative same-day race exposure where reliably available.
  2. Test whether prior race count or short turnaround predicts subsequent start timing, exhibition-to-race deviation, finish position, or execution-error indicators after controlling for course, opponent strength, weather, race number, and selection effects.
  3. Estimate racer-specific effects with shrinkage; do not assume a common fatigue response.
  4. Separate physical workload from schedule/context effects (e.g., race number, changing wind, changing water conditions, and stronger/weaker fields).
  5. Compare same-day repeated-race effects with next-day effects; do not combine them into one fatigue score.
- Validation design:
  - Use chronological holdouts and within-racer comparisons where possible.
  - Include only information available before the target race; no post-race indicators.
  - Report sample counts by racer, venue, race number, and turnaround interval.
  - Check whether any effect improves calibrated finish-order probabilities and the fixed six-ticket evaluation, not merely a raw correlation.
- Interpretation: if a same-day workload signal is weak or inconsistent, keep it as a monitoring feature only. Do not downgrade a racer simply for having raced earlier.
- Evidence grade: C for transfer to boat racing (general sports-science evidence only); predictive value in boat racing unknown.
- Status: research only; not adopted.

### Batch 057 validation warning
Repeated-race analyses are vulnerable to selection bias: racers appearing in later rounds or later races are not a random sample, and race number is entangled with time-of-day and changing conditions. A naïve comparison of early-race and late-race results can mistake field composition or environmental changes for fatigue. Require within-racer controls, condition adjustment, and out-of-time validation before considering any feature.


## Batch 058 — Stable-memory and recent-memory models with delayed, cautious adaptation

### 1. Keep a stable model and a recent-condition model as separate specialists
- Research basis:
  - https://arxiv.org/abs/1710.06940 describes alternating learners with a long-memory learner for stable concepts and a short-memory learner for transient concepts.
  - https://www.sciencedirect.com/science/article/pii/S0952197614002437 describes online weighted ensembles that retain older knowledge while adapting to changing data.
- Research hypotheses for boat racing:
  1. Maintain a long-window baseline for persistent racer, venue, and course tendencies.
  2. Maintain a short-window specialist for recent form, motor changes, and temporary venue/environment regimes.
  3. Combine their calibrated probabilities only when the short-window specialist demonstrates reliable incremental value on chronological validation.
  4. If recent evidence is sparse, noisy, or contradictory, shrink its contribution toward the stable model rather than allowing a sharp swing.
  5. Test recurring regimes separately from genuinely new regimes; do not assume every recent shift is permanent.
- Important distinction: short memory should capture recent information, not simply mean “trust the latest races more.” Its weight must be earned by out-of-time performance.

### 2. Adapt only after outcomes are actually settled and available
- Research basis:
  - https://link.springer.com/article/10.1007/s10994-018-5769-2 studies online prediction with delayed, grouped feedback.
  - https://arxiv.org/abs/2412.08435 discusses the temporal gap between a forecast and the later availability of its ground truth, and the risk of adapting to stale concepts.
- Research hypotheses:
  1. Give each prediction a fixed feature cutoff and immutable prediction timestamp.
  2. Do not update either model or its weights from unsettled, missing, or subsequently revised outcomes.
  3. When multiple race results become available together, process them as a batch without leaking later outcomes into earlier predictions.
  4. Keep separate timestamps for race completion, result publication, result validation, and model-update eligibility.
  5. Re-run evaluation after corrections, while preserving the original prediction and original evaluation history.

### 3. Use a champion–challenger gate, not automatic live replacement
- Keep the current validated model as champion.
- Let the recent-condition model operate in shadow mode and log probability forecasts on exactly the same race inputs.
- Compare log loss/Brier score, calibration, finish-order hit rate, six-ticket hit rate, ROI, drawdown, and subgroup performance on paired chronological samples.
- Require minimum settled sample size and performance stability across multiple time blocks before promoting a challenger.
- Define rollback conditions in advance; a temporary improvement in one venue or a handful of high-payout hits is insufficient.
- Preserve a no-change outcome when evidence is inconclusive.

### Batch 058 validation warning
The short-window model may appear superior because it is evaluated on the same recent races that motivated its creation, or because late-arriving labels are handled inconsistently. All feature selection, weighting, calibration, and promotion decisions must use only information available before each prediction; final comparison must use untouched chronological holdouts. The cited methods are general machine-learning research, not proof of effectiveness in Japanese boat racing.

- Evidence grade: B for the general adaptation/ensemble methodology; C for transfer to boat-race prediction.
- Status: research only; not adopted.


## Batch 059 — Model disagreement as an uncertainty signal and selective contribution

### 1. Disagreement can identify races where the model has weak shared understanding
- Research basis:
  - https://pubmed.ncbi.nlm.nih.gov/29994730/ studies ensembles combining a stable learner with dynamic learners under concept drift.
  - https://www.sciencedirect.com/science/article/pii/S1568494617307238 studies online ensembles whose members may abstain when their confidence is insufficient, especially under noise and drift.
  - https://pubmed.ncbi.nlm.nih.gov/32217484/ studies diversity and regional disagreement for adapting to changing data.
- Research hypotheses:
  1. For each race, compare the full finish-order probabilities produced by independently trained or differently specified models.
  2. Measure disagreement at multiple levels: winning boat, top-two set, ordered top-three, and the probability assigned to each candidate ticket.
  3. Distinguish harmless disagreement in low-probability tail orders from consequential disagreement that changes the leading scenarios or the six-ticket set.
  4. Test whether disagreement predicts worse calibration, lower hit rate, or greater ROI variance on later settled races.
  5. Compare disagreement with ordinary predictive entropy; the two capture different aspects of uncertainty and should not be treated as interchangeable.

### 2. Let weak specialists abstain rather than forcing every model into every race
- A model specialized for a venue, course, motor condition, or recent form may have little relevant evidence for a particular race.
- Research hypotheses:
  1. Define an eligibility/confidence rule for each specialist using only pre-race sample size, calibration, and relevant-slice coverage.
  2. If a specialist is weakly supported, allow it to abstain from contributing; do not interpret abstention as evidence for another racer.
  3. Compare fixed equal-weight averaging, calibrated weighted averaging, and selective specialist participation.
  4. Measure how often specialists abstain and whether the remaining ensemble becomes better calibrated, rather than merely more confident.
  5. Keep a stable baseline forecast available even when all specialists abstain.

### 3. Convert disagreement into a transparent uncertainty flag, not an automatic ticket switch
- If models disagree strongly on the first-place candidate or first-mark scenario, lower confidence and inspect scenario coverage.
- Do not automatically replace the main ticket with whichever model is most confident; its confidence may be miscalibrated.
- Evaluate whether disagreement-based flags improve the separation of high- and low-reliability races on chronological holdouts.
- Keep the user-facing 3 main + 3 backup ticket format unchanged; report uncertainty separately and mark speculative scenario claims explicitly.

### 4. Validation protocol
- Use paired race inputs and identical prediction cutoffs for every model.
- Calculate disagreement before outcomes are known; evaluate its relationship to later settled outcomes only afterward.
- Report log loss/Brier score, calibration, top-three order accuracy, six-ticket hit rate, ROI, and drawdown by disagreement band.
- Compare against simple baselines (single model, equal-weight ensemble, entropy-only flag).
- Require minimum sample size and stability across multiple time blocks; preserve a no-change result if evidence is inconclusive.

### Batch 059 validation warning
High disagreement can arise because models are genuinely uncertain, because one model is poorly trained, or because the models use incompatible probability scales. Calibrate forecasts before comparing them, and test whether disagreement adds information beyond entropy, data-missingness, and known race difficulty. General ensemble research does not establish predictive value for Japanese boat racing.

- Evidence grade: B for general ensemble/abstention methodology; C for boat-race transfer.
- Status: research only; not adopted.


## Batch 060 — Prediction sets for plausible finish orders and empirical coverage

### 1. Represent uncertainty as a set of plausible outcomes, not only one ranked order
- Research basis:
  - https://arxiv.org/abs/2208.12084 develops calibrated selective prediction and emphasizes that uncertainty estimates themselves can be unreliable.
  - https://www.nature.com/articles/s41746-020-00367-3 reviews uncertainty communication and selective prediction, including set-valued outputs such as conformal prediction.
  - https://arxiv.org/abs/2107.07511 provides a general introduction to conformal prediction and finite-sample marginal coverage guarantees under exchangeability.
- Research hypotheses for boat racing:
  1. From the joint finish-order probability distribution, construct a prediction set containing a chosen share of plausible complete finish orders.
  2. Track the set's empirical coverage: how often the actual ordered result appears in the set.
  3. Track set size and concentration: a very large set may achieve coverage but provide little useful discrimination.
  4. Compare coverage and set size by venue, course, weather, confidence band, and model-disagreement band.
  5. Use the set to describe uncertainty and scenario breadth; do not treat every member as an equally likely outcome.

### 2. Preserve the distinction between probability ranking and coverage guarantee
- A high-probability ticket is not automatically covered by a statistically calibrated prediction set.
- A nominal 90% target is a long-run coverage objective under the method's assumptions, not a promise that the next race has a 90% chance of being covered.
- If race conditions or data distributions shift, exchangeability assumptions may fail; coverage can deteriorate.
- Any adaptive or venue-specific calibration must be evaluated on future chronological blocks, not on the same races used to choose thresholds.

### 3. Evaluate usefulness for the existing six-ticket format
- Keep the current output of three main and three backup combinations.
- Separately record whether each of the six tickets is inside the plausible-order set and whether the actual result is covered by the set.
- Test whether set size or non-coverage flags identify races where six tickets have unusually low hit probability.
- Do not automatically expand ticket count or stake when the set is large; first test the fixed-stake policy and its ROI.
- Compare against simple baselines: top-k orders by probability, entropy bands, and model-disagreement bands.

### 4. Validation protocol
- Construct prediction sets using only a separate chronological calibration sample.
- Freeze the prediction set before the target race starts.
- Report empirical coverage, average set size, coverage-versus-size curves, and subgroup coverage with confidence intervals.
- Also report log loss/Brier score, exact top-three order hit rate, six-ticket hit rate, ROI, and drawdown; coverage alone is not a profitability metric.
- Keep an untouched later holdout and record every change to the set-construction rule.

### Batch 060 validation warning
Conformal coverage guarantees generally rely on exchangeability or related assumptions; sequential races share racers, venues, series conditions, and time-varying environments, so naïve random splitting can overstate validity. Use chronological evaluation, inspect dependence and drift, and describe any coverage target as empirical unless the required assumptions are justified. The cited methods are general statistical methodology, not evidence of improved boat-race betting performance.

- Evidence grade: B for general prediction-set methodology; C for boat-race transfer.
- Status: research only; not adopted.


## Batch 061 — Distinguishing real performance drift from changing race composition

### 1. Separate changes in the race population from changes in the prediction relationship
- Research basis:
  - https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2024.1330257/full distinguishes data-distribution changes and concept drift.
  - https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2024.1330258/full reviews drift localization and explanation in evolving environments.
  - https://www.sciencedirect.com/science/article/pii/S0950705122002854 reviews performance-aware drift detection and the stability–plasticity trade-off.
- Research hypotheses:
  1. Monitor input/population shift separately from changes in the relationship between pre-race features and outcomes.
  2. Track whether the mix of racers, classes, venues, courses, motor numbers, weather, and race types has changed.
  3. Separately track whether calibration and prediction errors worsen after conditioning on comparable race contexts.
  4. If only the population mix changes, recalibrate or stratify evaluation before retraining the underlying racer-skill model.
  5. If conditional performance deteriorates consistently, investigate a genuine relationship change and only then test adaptation.

### 2. Use context-matched monitoring rather than a single aggregate alarm
- Compare recent races with historical races matched or adjusted for venue, actual entry, racer class, field strength, weather, race number, and relevant motor context.
- Monitor both aggregate metrics and stable subgroups; aggregate accuracy can fall simply because the recent sample contains more difficult race contexts.
- Track calibration, log loss/Brier score, exact-order hit rate, six-ticket hit rate, ROI, and drawdown separately.
- Use minimum sample thresholds and uncertainty intervals; avoid reacting to a small run of misses or a few high-payout hits.

### 3. Diagnose before adapting
- Classify a suspected shift as one or more of:
  - covariate/population shift: the input mix changed;
  - label/base-rate shift: outcome frequencies changed;
  - conditional/concept shift: the feature-to-outcome relationship changed;
  - measurement/source shift: collection, definitions, or availability changed;
  - random fluctuation: evidence is insufficient to distinguish a real change.
- Require evidence that the shift is relevant to predictive error, not merely that feature distributions moved.
- Keep a stable baseline and run any proposed correction in shadow mode.

### 4. Validation protocol
- Use chronological monitoring with fixed prediction-time feature cutoffs.
- Compare raw recent performance with context-standardized performance.
- Test alarm precision, false-alarm rate, detection delay, and downstream benefit after adaptation.
- Preserve a no-adaptation decision when the shift is not localized or evidence is weak.
- Validate any correction on later untouched time blocks and against the unchanged champion model.

### Batch 061 validation warning
A change in feature distribution does not necessarily mean the model's predictive relationship has changed. Conversely, aggregate performance may conceal a subgroup-specific failure. Race composition, selection into later rounds, changing conditions, and source/data-definition changes can all mimic drift. The cited drift literature provides diagnostic frameworks, not evidence that a particular drift detector improves Japanese boat-race predictions.

- Evidence grade: B for general drift-diagnosis methodology; C for boat-race transfer.
- Status: research only; not adopted.


## Batch 062 — Partial pooling for sparse racer, venue, course, and interaction estimates

### 1. Avoid both raw small-sample rates and over-generalized global averages
- Research basis:
  - https://mc-stan.org/learn-stan/case-studies/pool-binary-trials.html demonstrates hierarchical partial pooling for repeated binary outcomes and evaluates predictions on future trials.
  - https://www.degruyterbrill.com/document/doi/10.1515/jqas-2017-0066/html studies hierarchical Bayesian models for individual soccer performance, including missing observations and holdout prediction.
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC10799012/ discusses hierarchical athlete-performance evaluation and validation that respects season/group structure.
- Research hypotheses for boat racing:
  1. Estimate racer ability from an overall population baseline plus racer-specific deviation, rather than using a raw win/place rate alone.
  2. Extend the hierarchy to racer × actual course, racer × venue, and racer × motor effects only when the data support those levels.
  3. Let estimates with little evidence shrink more strongly toward the appropriate parent group; let well-supported estimates retain more individual variation.
  4. Use venue/course parent baselines where they are justified, instead of shrinking every subgroup to one nationwide average.
  5. Keep distinct latent quantities for underlying ability, tactical style, execution consistency, and current form; do not collapse them into a single unexplained rating.

### 2. Partial pooling is not a license to invent precision
- Show uncertainty intervals and effective sample sizes for every subgroup estimate.
- A racer with very few observations should have a cautious estimate and wide uncertainty, not an extreme ranking based on one or two results.
- Missing or selectively observed races need explicit treatment; absence of a result is not automatically a poor performance.
- Use robust priors and sensitivity analysis so that the result is not driven by one arbitrary prior choice.

### 3. Use the hierarchy to improve the all-24-venue model without overfitting
- Candidate structure: population → venue → actual course → racer → racer-course interaction, with separate motor and environmental components where sample size permits.
- Test simpler hierarchies before adding deeper interactions; compare out-of-time predictive gain against complexity and calibration cost.
- For new or low-volume venue/racer combinations, use parent-level information while retaining uncertainty.
- Evaluate both known racers in future races and genuinely sparse/new subgroup cases separately.

### 4. Validation protocol
- Use chronological holdouts, and group-aware splits when testing generalization to unseen racers or venues.
- Compare no-pooling raw rates, complete pooling global rates, and partial-pooling estimates on identical future races.
- Report log loss/Brier score, calibration, finish-order probability quality, subgroup interval coverage, six-ticket hit rate, ROI, and drawdown.
- Include posterior predictive checks and sensitivity to prior/structure choices.
- Adopt only if the partial-pooling model improves future prediction reliably without hiding important subgroup failures.

### Batch 062 validation warning
Repeated observations from the same racer, venue, meeting, or motor are dependent. Randomly splitting individual races can leak group-specific information into both training and test sets and exaggerate performance. Match the split to the intended use: chronological prediction for known groups, and group-held-out evaluation for unseen racers/venues. The cited sources are general sports/statistical methods; they do not establish a performance gain for Japanese boat-race prediction.

- Evidence grade: B for general hierarchical/partial-pooling methodology; C for boat-race transfer.
- Status: research only; not adopted.


## Batch 063 — Separating model uncertainty from race-to-race randomness

### 1. Decompose uncertainty instead of treating every low-confidence race alike
- Research basis:
  - https://mc-stan.org/users/documentation/case-studies/pool-binary-trials-rstanarm.html explains that predictive uncertainty includes uncertainty about model parameters and the randomness of future observations.
  - https://www.sciencedirect.com/science/article/pii/S266682702400015X examines why calibrated probabilities, rather than classification accuracy alone, matter for sports-betting decisions.
  - https://link.springer.com/article/10.1007/s10994-024-06585-0 reviews prediction-time uncertainty and identifying regions where models are at elevated risk of error.
- Research hypotheses for boat racing:
  1. Separate epistemic uncertainty (limited data, uncertain parameter estimates, model disagreement) from aleatoric uncertainty (race outcomes that remain variable even when the model and inputs are well estimated).
  2. Estimate epistemic uncertainty by refitting or sampling model parameters across bootstrap/time-block samples and measuring variation in the resulting finish-order probabilities.
  3. Estimate residual race randomness from the conditional outcome distribution after accounting for model uncertainty; do not label all unpredictable outcomes as “bad data.”
  4. Track uncertainty at the complete-order level and at the first-place, top-two, and six-ticket-set levels.
  5. Identify whether uncertainty is reducible by more data or better features, versus largely irreducible given pre-race information.

### 2. Let the uncertainty type guide research priorities, not automatically change tickets
- High epistemic uncertainty may justify gathering more reliable observations, improving a sparse subgroup estimate, or simplifying an unstable model component.
- High aleatoric uncertainty may indicate that more historical data will not make that particular race reliably predictable; the appropriate response may be lower confidence or no-bet consideration.
- Low total uncertainty does not guarantee correctness; calibration must still be checked on future settled races.
- Keep the six-ticket output unchanged during evaluation. Do not increase stake or claim an edge solely because one uncertainty component is small.

### 3. Validation protocol
- Use only pre-race information and parameter samples available at the prediction cutoff.
- Compare uncertainty estimates with later forecast errors, log loss/Brier score, calibration, exact-order hit rate, six-ticket hit rate, ROI, and drawdown.
- Test whether epistemic uncertainty predicts improvement from additional data or model revision, while aleatoric uncertainty predicts a persistent error floor.
- Report reliability by uncertainty band with sample counts and intervals; compare against entropy-only and model-disagreement baselines.
- Validate on chronological holdouts and retain a no-change decision if the decomposition is unstable.

### Batch 063 validation warning
Epistemic and aleatoric uncertainty are not directly observable labels; their separation depends on model assumptions and sampling design. Bootstrap variation can reflect changing race composition or time drift rather than parameter uncertainty alone. Residual variation can contain omitted features and measurement error, not only irreducible randomness. The cited sources support general methodology, not a proven decomposition for Japanese boat racing.

- Evidence grade: B for general predictive-uncertainty methodology; C for boat-race transfer.
- Status: research only; not adopted.


## Batch 064 — Decomposing probabilistic forecast quality into reliability, resolution, and outcome uncertainty

### 1. A single hit-rate or score does not explain why a forecast succeeds or fails
- Research basis:
  - https://rmets.onlinelibrary.wiley.com/doi/10.1002/qj.4478 (2023) explains conditional decomposition of proper scores into outcome uncertainty, forecast resolution, and reliability/calibration.
  - https://www.cambridge.org/core/journals/judgment-and-decision-making/article/weighted-brier-score-decompositions-for-topically-heterogenous-forecasting-tournaments/8172E04F2DBC601DA5D953D4685CA346 (2023) discusses limitations of conventional Brier decompositions when forecasts concern heterogeneous events or have unequal weights.
  - https://journals.ametsoc.org/view/journals/mwre/137/5/2009mwr2715.1.xml explains reliability and resolution as distinct properties of ensemble forecasts.
- Research hypotheses for boat racing:
  1. Decompose probability forecast quality, where mathematically appropriate, into calibration/reliability, resolution/discrimination, and outcome uncertainty.
  2. Reliability asks whether events assigned probability p occur at approximately frequency p.
  3. Resolution asks whether the model meaningfully distinguishes easier and harder races or candidates, rather than issuing nearly identical probabilities everywhere.
  4. Outcome uncertainty describes how intrinsically variable the observed race outcomes are in the evaluation population; it is not itself a model defect.
  5. Apply the decomposition to clearly defined events (e.g., a racer wins, finishes top two, or a specific ordered ticket occurs) and separately evaluate the joint finish-order distribution with a suitable proper scoring rule.

### 2. Use the decomposition to choose the right kind of model improvement
- If reliability is weak, investigate overconfidence/underconfidence and calibration by venue, course, and confidence band.
- If resolution is weak but reliability is acceptable, investigate whether useful distinctions are missing (racer tendencies, tactical interactions, motor context, exhibition response, or race-flow features).
- If outcome uncertainty is high even for well-calibrated forecasts, avoid assuming that another feature or more complex model will necessarily solve the problem.
- Do not improve apparent resolution by making probabilities more extreme unless calibration remains sound on later data.

### 3. Evaluate conditional reliability, not only one overall calibration figure
- Report calibration separately by venue, actual entry course, racer class, field strength, weather regime, confidence band, and model-disagreement band when sample sizes permit.
- Use uncertainty intervals and minimum sample rules; sparse subgroups should be pooled cautiously rather than over-interpreted.
- Keep subgroup discovery separate from confirmatory evaluation to avoid selecting only the slices that look favorable.
- For ticket decisions, retain the separate six-ticket hit rate, payout/ROI, and drawdown metrics; proper probability scores do not by themselves establish profitability.

### 4. Validation protocol
- Use fixed pre-race probability forecasts and later settled outcomes; preserve prediction-time provenance.
- Compare the unchanged champion and each challenger on identical chronological samples.
- Report log loss and multiclass Brier score, calibration/reliability diagrams, resolution where a defensible decomposition exists, exact-order hit rate, six-ticket hit rate, ROI, and drawdown.
- State the exact event definition, weighting scheme, binning method, and sample count for every decomposition.
- Use chronological holdouts and confidence intervals; keep a no-change decision when the apparent gain is within sampling uncertainty.

### Batch 064 validation warning
Classical Brier decompositions are easiest to interpret for well-defined binary events and can depend on binning; a decomposition for heterogeneous races, multi-class finish orders, or unequal ticket stakes needs an explicitly justified scoring framework. Do not compare decompositions calculated with different event definitions or bins as if they were directly interchangeable. General forecasting research does not prove a gain in Japanese boat-race prediction.

- Evidence grade: B for general probabilistic forecast evaluation; C for transfer to boat-race decisions.
- Status: research only; not adopted.


## Batch 065 — Competitive-event stacking: combine race-specific forecasts without naïve averaging

### 1. Treat each model's forecast as information about a shared competitive outcome
- Research basis:
  - https://www.sciencedirect.com/science/article/pii/S0377221711009714 studies forecast generation and combination for competitive events, using conditional-logit stacking and forecast selection; its horse-racing application reports that base-model strength and diversity both matter, and that simple averaging can be inadequate.
  - https://www.sciencedirect.com/science/article/abs/pii/S0169207019301475 discusses how combination accuracy, diversity, and robustness of the combination rule jointly affect forecast quality.
  - https://www.sciencedirect.com/science/article/pii/S0169207022001480 reviews forecast-combination methods, including probabilistic pooling, time-varying weights, and cross-learning.
- Research hypotheses for boat racing:
  1. Build a small set of distinct base forecasts: racer-strength baseline, course/venue model, race-flow model, motor/exhibition model, and market-informed model where point-in-time odds are available.
  2. Feed their pre-race probabilities or log-probability features into a meta-model that predicts the joint finish order or a clearly defined outcome.
  3. Use a competition-aware structure: each boat's probability depends on the other five boats and the race context, not on an isolated independent score.
  4. Evaluate base-model strength and error diversity separately; a weak model should not receive weight merely because its errors are different.
  5. Compare conditional-logit/Plackett-Luce-style stacking, calibrated probability pooling, and simple robust averaging as competing methods rather than assuming one is best.

### 2. Prevent the meta-model from learning from in-sample base predictions
- Generate out-of-fold or walk-forward base predictions for every training race; the meta-model must never train on base predictions produced by a model that has already seen that race's outcome.
- Keep every feature and market snapshot aligned to the same prediction cutoff.
- Train the meta-model only on historical races whose results were settled and eligible at that update time.
- Fit calibration and combination weights inside the training window, then freeze them for the next chronological test block.

### 3. Keep combination complexity proportional to available settled data
- Start with a small number of interpretable specialists and regularized meta-weights.
- Shrink unstable or weakly supported weights toward a simple baseline.
- Test whether time-varying or venue-specific weights add repeatable out-of-time value; do not add them by default.
- Track whether each specialist contributes incremental predictive value after the other forecasts are included.
- Preserve the existing main-three + backup-three output; stacking changes the probability engine, not the required presentation or stake policy.

### 4. Validation protocol
- Compare every candidate on identical chronological holdouts and identical race inputs.
- Report proper probability scores, calibration, exact ordered top-three accuracy, six-ticket hit rate, ROI, drawdown, and performance by venue/course.
- Include ablations removing one specialist at a time, and measure both forecast quality and economic results.
- Use paired uncertainty intervals and minimum settled-sample requirements; require stability across multiple time blocks.
- Promote only if the stack beats the champion and simple baselines on future data without relying on one venue, one short period, or a few high-payout results.

### Batch 065 validation warning
Competitive-event stacking evidence from horse racing is methodologically relevant but does not prove transfer to six-boat Japanese races. A meta-model can overfit if base predictions are in-sample, if the number of races is small relative to its parameters, or if the input cutoffs differ. Simple averaging may be a strong baseline; stacking must demonstrate incremental out-of-time value. This is a research candidate, not a production recommendation.

- Evidence grade: B for competitive-event forecast-combination methodology; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 066 — Cluster-aware uncertainty intervals for hit rate, ROI, and model comparisons

### 1. The resampling unit must match the source of dependence
- Research basis:
  - https://www.degruyterbrill.com/document/doi/10.1515/jqas-2024-0130/html compares row-wise and game-cluster bootstrap intervals for correlated sports observations; even cluster-aware intervals can undercover in difficult settings.
  - https://www.degruyterbrill.com/de/document/doi/10.1515/jqas-2026-0103/html reports match-clustered bootstrap intervals for repeated in-match forecasts.
  - https://journals.ametsoc.org/doi/10.1175/2007WAF2007049.1 derives sampling uncertainty for Brier score and Brier skill score and highlights the effect of event frequency and sample size.
- Research hypotheses for boat racing:
  1. Do not treat every race as fully independent when several races share a meeting day, venue conditions, weather, motors, racers, or other common context.
  2. For a first robustness check, resample meeting-day or venue-day clusters with replacement and retain all eligible races within each selected cluster.
  3. Where dependence plausibly spans multiple days of one meeting, compare meeting-level resampling with meeting-day resampling; where a weather system spans nearby venues, test broader date-block sensitivity if data support it.
  4. For model A vs model B, use the same sampled clusters for both models in every replicate (paired cluster bootstrap), then calculate the difference in hit rate, score, profit, and ROI.
  5. Keep each race's complete six-ticket set, stake, and settled payout together during resampling; never resample individual tickets as if they were independent bets.

### 2. ROI needs special treatment because payouts are skewed and sparse
- Recompute total return divided by total stake in every bootstrap replicate; do not average race-level ROI percentages.
- Report the point estimate plus a cluster-bootstrap interval for ROI and net profit, alongside hit rate and probability-score intervals.
- Show the share of replicates with ROI above break-even, but label it as a bootstrap stability diagnostic, not as the probability that future ROI will be positive.
- Inspect how much of total profit is contributed by the largest one, three, and five payouts; repeat the summary with those races identified, without silently deleting them.
- If only a few clusters or a few high-payout wins dominate, mark the interval as unstable and extend the chronological observation period rather than presenting a precise-looking estimate.

### 3. Compare challengers on paired future evidence
- Freeze predictions and ticket rules before results are known; include only races with valid, fully settled outcomes and matching prediction provenance.
- For each bootstrap replicate, calculate paired differences between the challenger and unchanged champion on the exact same sampled clusters.
- Report the interval for the difference, not just two separate model intervals. A challenger is not established as better merely because its point estimate is higher or its interval looks favorable.
- Keep probability quality (log loss/Brier), hit rate, ROI, drawdown, and high-payout concentration as separate outcomes; a gain in one does not imply a gain in the others.
- Use multiple chronological holdout blocks in addition to bootstrap intervals; resampling cannot substitute for genuinely later unseen data.

### 4. Validation protocol
- Pre-register the cluster definition, eligible-race rule, stake/payout calculation, primary metric, and comparison before inspecting the challenger result.
- Use at least 10,000 paired cluster resamples as a practical starting point, while checking sensitivity to meeting-day versus meeting-level blocks; increase the number if interval quantiles are noisy.
- Report number of races, number of independent clusters, cluster-size distribution, point estimate, interval, and largest-payout contribution.
- Check interval stability across block definitions and chronological periods; if conclusions change materially, classify the evidence as inconclusive.
- Keep the existing champion unchanged unless the challenger demonstrates repeatable out-of-time gains and the uncertainty analysis supports the direction of improvement.

### Batch 066 validation warning
A cluster bootstrap respects some observed dependence but does not guarantee correctly calibrated intervals. A recent simulation study of correlated sports observations found that even cluster-based intervals could undercover, so intervals must be treated as approximate and checked for sensitivity. Boat-race races can share more than one dependence structure (meeting, venue-day, racer, motor, and weather); no single cluster definition is automatically correct. Sparse extreme payouts make ROI intervals particularly unstable. The cited research supports evaluation methodology, not a claim that any boat-race model has a profitable edge.

- Evidence grade: B for general sports/forecast uncertainty methodology; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 067 — Stability and falsifiability of race-prediction explanations

### 1. An explanation is useful only if it remains coherent under small, realistic input changes
- Research basis:
  - https://link.springer.com/article/10.1007/s10618-022-00831-6 reviews counterfactual explanation methods and benchmarks minimality, plausibility, stability, diversity, and discriminative power; no method guarantees all properties simultaneously.
  - https://arxiv.org/abs/2103.02354 studies how small input perturbations can produce large changes in counterfactual explanations.
  - https://www.sciencedirect.com/science/article/pii/S0957417426001120 (2026) reports that uncertainty in the model can destabilize counterfactual explanations; higher predictive accuracy alone does not guarantee explanation stability.
- Research hypotheses for boat racing:
  1. For each forecast, record the top contributing factors and the scenario assumptions behind the main-three and backup-three tickets.
  2. Perturb uncertain inputs within realistic measurement ranges (e.g. small ST/exhibition-time changes, plausible wind variation, or uncertainty in predicted entry) and recompute the forecast.
  3. Measure whether the leading ticket set, predicted race-flow scenario, and top explanatory factors remain similar when the forecast itself barely changes.
  4. Identify fragile races where a tiny input change flips the main ticket or changes the asserted decisive factor; mark these as explanation-sensitive rather than presenting a confident single narrative.
  5. Separate genuine sensitivity (the prediction changes because the race is near a decision boundary) from explanation instability (the prediction stays similar but the stated reasons change dramatically).

### 2. Use counterfactuals as diagnostic questions, not causal claims
- For a given race, ask: “What smallest plausible pre-race change would move this boat into/out of the main-three?” or “What would have to change for the backup scenario to become the primary scenario?”
- Restrict perturbations to physically and operationally plausible combinations; do not independently alter correlated features into impossible states.
- Do not change post-race outcomes, actual start timing, or other information unavailable at the prediction cutoff.
- A counterfactual says how the fitted model responds to a hypothetical input. It does not prove that changing that input in the real world would cause the result to change.
- Prefer a small set of plausible alternative scenarios over a single mathematically minimal but unrealistic counterfactual.

### 3. Validation protocol
- Freeze the model, feature definitions, and prediction cutoff before generating explanations.
- For each selected race, create repeated realistic perturbations and record: prediction-probability change, ticket-set overlap, top-factor rank correlation, scenario-label consistency, and the proportion of counterfactuals that remain inside the historical data distribution.
- Compare explanation stability for high-, medium-, and low-confidence races, and for races with high versus low model disagreement.
- Audit a sample manually against official race context to detect impossible or misleading counterfactuals.
- Test whether fragile explanations are associated with worse calibration or higher forecast error on later settled races; do not assume that instability itself predicts a miss.
- Keep prediction scoring and explanation scoring separate. A clearer explanation is not evidence of a more accurate forecast.

### Batch 067 validation warning
Counterfactual explanations and feature attributions can be unstable under small perturbations, model retraining, or uncertainty in the fitted model. A mathematically minimal change may be physically implausible, and model sensitivity is not causal evidence. Boat-race-specific perturbation ranges must be estimated from valid historical distributions and domain constraints. The cited work supports explanation-audit methodology, not improved boat-race hit rate or ROI.

- Evidence grade: B for general explanation robustness methodology; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 068 — Expected value of additional information: decide what is worth collecting

### 1. More data is useful only when it can improve a decision
- Research basis:
  - https://www.researchgate.net/publication/228079054_Value_of_information_in_decision_analysis (decision-analysis overview) and https://www.sciencedirect.com/topics/mathematics/expected-value-of-sample-information describe expected value of sample information (EVSI): compare the expected utility of the best decision after receiving a sample with the best decision using current information.
  - https://link.springer.com/article/10.1007/s42452-019-1433-0 describes prequential evaluation for evolving data streams: each new case is predicted before its outcome is used for updating.
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC13661197/ emphasizes that information must be available at the actual decision time; post-event data cannot justify an earlier forecast.
- Research hypotheses for boat racing:
  1. Rank candidate data sources by their expected ability to change the six-ticket decision or improve its expected payout, not by how much data they provide.
  2. For a candidate feature/source (e.g. racer-specific recent form, motor maintenance history, venue wind/tide, exhibition details), estimate how often it changes the predicted scenario or ticket set and whether those changes improve later settled outcomes.
  3. Separate information that improves probability forecasts from information that merely changes ticket selection; evaluate both.
  4. Include collection, parsing, delay, missingness, and maintenance costs. A theoretically informative source may not be worth operational effort if it rarely changes a decision.
  5. Use expected value of sample information as a research framework, not as a claim that every new signal has positive value.

### 2. Practical race-research prioritization
- Establish a baseline forecast using only information reliably available at the normal prediction cutoff.
- Add one candidate source at a time in a shadow comparison, keeping the race sample and ticket/stake rules identical.
- Measure the incremental change in proper probability scores, calibration, main/backup ticket composition, six-ticket hit rate, payout, ROI, and drawdown.
- Record how often the new source changes the decision, how often the changed decision is correct, and whether gains persist across venues and later time blocks.
- Give low priority to sources that are highly correlated with existing inputs, arrive too late, are missing selectively, or produce changes without repeatable out-of-time gains.
- If the source changes the prediction only in a tiny subgroup, require enough independent settled observations in that subgroup before judging it.

### 3. Validation protocol
- Define the candidate source, acquisition cutoff, cost, target decision, and primary metric before testing.
- Generate predictions with and without the source on identical chronological holdouts; all preprocessing and tuning must remain inside the training period.
- Use paired comparisons and uncertainty intervals, with cluster-aware sensitivity checks where races share meeting/day conditions.
- Evaluate the information's incremental value separately for probability quality and ticket economics; do not infer profitable value from a higher hit rate alone.
- Test whether the source's value is concentrated in a few venues, dates, or large payouts.
- Retain the source only as a research candidate if it adds no stable out-of-time value; do not expand collection merely because the data is interesting.

### Batch 068 validation warning
EVSI depends on the decision set, utility definition, prior uncertainty, and a credible model for how the new information relates to outcomes. If the utility is defined only as short-run profit, rare payouts can dominate and produce unstable estimates. Information may improve probability calibration without improving a fixed six-ticket strategy, or vice versa. The cited methods are general decision-analysis and sequential-evaluation principles; they do not establish that any particular boat-race data source has positive value.

- Evidence grade: B for general value-of-information and sequential-evaluation methodology; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 069 — Multiple-comparison bias and the winner's curse in strategy research

### 1. The best result among many tested variants is likely to be optimistically biased
- Research basis:
  - https://www.nber.org/papers/w20592 (Harvey, Liu & Zhu, "...and the Cross-Section of Expected Returns", 2016) explains how extensive strategy/model search raises the evidential bar for declaring a discovered effect real.
  - https://www.sciencedirect.com/science/article/pii/S0304405X183015itsiaq (Bailey et al., 2017, "The Probability of Backtest Overfitting") develops methods to assess the risk that the best backtest configuration is selected because it fits historical noise.
  - https://link.springer.com/article/10.1007/s10479-021-04169-w discusses data snooping and multiple testing in predictive model evaluation.
- Research hypotheses for boat racing:
  1. Count and preserve every tested model variant, parameter set, feature combination, ticket-selection rule, and evaluation window, including failed experiments.
  2. Treat the best-performing result among many variants as a candidate requiring stronger independent confirmation, not as the new champion by default.
  3. Keep a final chronological holdout that is not repeatedly inspected during feature design or parameter tuning.
  4. Where many candidates are screened, use nested chronological validation or a pre-registered limited comparison set; consider multiple-testing-aware diagnostics as supplements, not replacements for a genuine future holdout.
  5. Record the number of experiments and selection path so a later reviewer can distinguish a pre-specified hypothesis from a post-hoc discovery.

### 2. Apply stricter scrutiny to six-ticket ROI than to ordinary classification scores
- ROI is a ratio of total payout to total stake and can be dominated by a small number of rare high-payout hits.
- For every candidate, report hit rate, probability scores, total stake, total return, net profit, drawdown, number of settled races, and contribution of the largest one/three/five payouts.
- Compare candidates on identical races with paired differences; do not select a variant because it has the highest standalone ROI on a different sample.
- Repeat comparisons across several chronological blocks and venues; inspect whether the apparent gain survives removal of no data, while transparently reporting concentration sensitivity (do not silently delete large wins).
- Keep exploratory subgroup discoveries separate from confirmatory tests. A venue or racer subgroup discovered by scanning many slices needs a fresh later sample.

### 3. Validation protocol
- Before each experiment batch, specify the hypothesis, candidate variants, primary metric, holdout period, and adoption threshold.
- Maintain an experiment ledger containing all tried variants, dates, data cutoff, code/configuration hash, sample counts, and results.
- Tune only within earlier training windows; evaluate the selected candidate on the next untouched chronological block.
- If many candidates are tested, use nested walk-forward evaluation and, where suitable, a multiple-testing or backtest-overfitting diagnostic.
- Require the selected challenger to beat the unchanged champion on the same future races, with uncertainty intervals and consistent direction across more than one time block.
- If the apparent advantage disappears on the untouched block, classify it as exploratory/noise-consistent and do not promote it.

### Batch 069 validation warning
Multiple-testing corrections depend on the dependence among candidate strategies and on the full experiment-selection history; a simple Bonferroni correction or one backtest-overfitting statistic is not a universal fix. A final holdout can itself become contaminated if repeatedly inspected and used to redesign the model. Heavy-tailed payouts make ROI particularly vulnerable to winner's-curse selection. These sources motivate stricter research discipline but do not quantify the actual overfitting risk of the current boat-race system.

- Evidence grade: B for general strategy-selection and backtest-overfitting methodology; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 070 — Decision-focused evaluation: does a better forecast produce a better six-ticket decision?

### 1. Forecast quality and decision quality are related but not interchangeable
- Research basis:
  - https://www.degruyterbrill.com/document/doi/10.1515/jqas-2019-0089/html (Wheatcroft, 2021) explains that proper scoring rules compare probabilistic forecasts, but a forecast can score well and still be unsuitable for the particular decision it is meant to support.
  - https://www.sciencedirect.com/science/article/pii/S266682702400015X studies sports-betting model selection and reports that calibration-based selection outperformed accuracy-based selection in its NBA betting experiment; this is evidence from a different sport and market, not proof for boat racing.
  - https://www.eecs.harvard.edu/cs286r/courses/fall10/papers/Gneiting07.pdf reviews strictly proper scoring rules and their role in evaluating probability distributions.
- Research hypotheses for boat racing:
  1. Keep two evaluation layers: (a) probability forecast quality for win/top-two/complete-order events, and (b) quality of the actual fixed six-ticket decision.
  2. A challenger may improve log loss/Brier score but leave the selected six tickets unchanged; conversely, a small probability change near the ticket-selection boundary may change the six tickets while barely changing aggregate forecast scores.
  3. Evaluate the forecast at the exact decision cutoff and the ticket set generated from that forecast; do not evaluate an idealized decision using information that was unavailable at the time.
  4. Compare the model's selected six-ticket set with simple baselines and a clearly labelled hindsight oracle. The hindsight oracle is only an upper-bound diagnostic and must never be presented as a feasible strategy.
  5. Measure decision regret relative to a feasible pre-race benchmark: difference in realized utility between the model's chosen ticket set and a pre-specified alternative policy, using identical races and stakes.

### 2. Evaluate the six-ticket decision directly without losing probability diagnostics
- Freeze the ticket-generation rule, six-ticket count, stake allocation, and odds/payout snapshot time before each test block.
- For each settled race, preserve the full candidate probability distribution, chosen tickets, actual payout, total stake, and whether the ticket set changed relative to the champion.
- Report probability metrics (log loss, Brier score, calibration) separately from decision metrics (six-ticket hit rate, total return/stake, net profit, drawdown, and paired utility difference).
- Where pari-mutuel payout is used, preserve the actual settled payout and the point-in-time odds/payout assumptions separately; do not assume a displayed pre-race odds value equals the final payout.
- Measure ticket-set churn: how often a small model update changes one or more of the six combinations, and whether changed tickets produce repeatable incremental value.
- Use a fixed baseline policy (e.g. unchanged champion or a simple course/racer baseline) and paired race-level or cluster-aware comparisons; avoid comparing strategies on different race samples.

### 3. Validation protocol
- Pre-register the primary decision utility and the probability-quality metrics; do not choose whichever metric looks best after seeing results.
- Use chronological walk-forward evaluation with immutable prediction snapshots and valid settled-result joins.
- Compare forecast quality and decision quality on exactly the same eligible races; report sample counts and missing/settlement exclusions.
- Use paired cluster-aware intervals for differences in ROI, profit, hit rate, and proper scores; retain high-payout concentration analysis.
- Run sensitivity tests for stake/payout assumptions and the timing of odds snapshots.
- Adopt a challenger only if it improves the pre-specified decision objective without unacceptable deterioration in probability calibration, and if the gain persists across later blocks.

### Batch 070 validation warning
Decision utility depends on the actual ticket rules, stake constraints, payout mechanics, and the user's objective. A hindsight oracle is not deployable and can create a misleadingly large benchmark gap. Probability scores and realized ROI answer different questions; neither should replace the other. The cited sports-betting result is specific to its dataset and betting setup and does not establish a positive edge for Japanese boat racing.

- Evidence grade: B for general probabilistic forecast and decision-evaluation principles; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 071 — Video-derived race signals: annotation reliability and label uncertainty

### 1. Treat video observations as measurements, not unquestioned facts
- Research basis:
  - https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269330 (Bruce, Dwyer & Fox, 2022) compared live and video coding in netball. Video coding was more reliable than live coding; within-coder agreement exceeded between-coder agreement, and subjective/low-frequency events were less reliable than clearly defined frequent events.
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC12799097/ studies a review-based annotation workflow and reports that a second annotator revising an initial annotation can improve agreement with substantially less time than fully independent double annotation in its human-activity dataset.
  - https://link.springer.com/article/10.1007/s10994-024-06585-0 reviews sports-analytics evaluation challenges, including subjective event definitions, human annotation errors, and propagation of tracking/measurement errors into derived metrics.
- Research hypotheses for boat racing:
  1. Separate directly observable events (e.g. visible lane position or clear contact) from interpretations (e.g. "hesitated", "lost nerve", "poor judgment"). Store interpretation as a hypothesis, never as a confirmed observation.
  2. Define a compact event dictionary before collecting labels: event name, observable criteria, start/end boundary, allowed alternatives, and examples/non-examples.
  3. Attach source video, race identifier, approximate timestamp or interval, visibility/occlusion status, and annotator confidence to every video-derived label.
  4. For ambiguous incidents, permit "unclear/not observable" rather than forcing a categorical label. A camera angle that hides the event is missing evidence, not evidence that the event did not occur.
  5. Keep the original observation separate from causal explanations such as mistake, contact, tactical choice, or being advantaged by another boat's incident.

### 2. Measure reliability at the level that matters
- Re-annotate a small, representative sample independently or use a second-pass review; prioritize rare, subjective, and high-impact event types rather than double-coding every clip.
- Report agreement separately by event type and visibility condition. Overall agreement can conceal poor reliability on the exact rare events that drive race-flow interpretation.
- Use an agreement statistic appropriate to the label: Cohen's kappa for two annotators' categorical labels, a multi-rater extension when needed, and intraclass correlation or absolute timestamp error for continuous measurements. Include raw agreement and confidence intervals; prevalence imbalance can make kappa alone misleading.
- For timestamps, define an acceptable tolerance window before evaluation and report the distribution of absolute timing differences, not just a pass/fail total.
- Preserve disagreements and adjudication history. Consensus labels may be useful for a reference set, but must not erase uncertainty or be mistaken for independent agreement.
- If only one annotator is available, perform a delayed repeat annotation on a subset without viewing the first labels; this estimates within-annotator consistency, not between-annotator reliability.

### 3. Validation protocol for boat-race video features
- Start with a small event taxonomy tied to plausible race mechanisms: observable start/launch timing, lane/position changes, contact or obstruction when clearly visible, balance/trajectory disruption, and overtaking/position recovery. Avoid psychological labels unless independently operationalized.
- Create a blinded annotation subset that is not used to design the feature definitions; measure repeatability before testing predictive value.
- Exclude or separately flag clips with poor visibility, incomplete race coverage, uncertain synchronization, or missing decisive moments.
- Only after annotation reliability is acceptable, test whether the feature adds out-of-sample predictive value beyond existing race data. Compare identical races and retain a no-video baseline.
- Record annotation cost and coverage alongside any predictive gain. A feature that requires repeated manual video review may not be operationally worthwhile even if it has a small statistical association.

### Batch 071 validation warning
Agreement between annotators does not prove that a label is objectively true or causally meaningful; consistent observers can share the same bias. Reliability values from netball, general sports analytics, or human-activity datasets do not transfer numerically to Japanese boat-race footage. Rare events, camera occlusion, and subjective interpretations need separate treatment. This batch proposes a research protocol only; it does not assert that video-derived features currently improve prediction accuracy or ROI.

- Evidence grade: B for general video-annotation reliability methods; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 072 — Outcome-blind video review and prevention of hindsight leakage

### 1. Knowing the result can change what an observer believes they saw
- Research basis:
  - https://researchportal.bath.ac.uk/files/301454029/2023_Shill_VideoReview.pdf reviews sports-video methods and identifies bias from annotators knowing the outcome (for example, injury/non-injury status) as a limitation of video coding.
  - https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269330 reports that subjective and low-frequency event categories are less consistently coded than clearly defined, frequent events, making them especially vulnerable to interpretation drift.
  - https://www.tandfonline.com/doi/abs/10.1080/24748668.2007.11868415 reports high event-coding agreement in trained soccer analysts, supporting the value of standardized procedures and training; it does not itself establish that blinding removes hindsight bias.
- Research hypotheses for boat racing:
  1. If the task is to identify a pre-outcome signal, reviewers should not see the final order, payout, later commentary, or post-race replay before recording that signal.
  2. Separate pre-outcome observation from post-outcome explanation. A later full-race review may explain what happened, but must not overwrite the earlier prediction-time observation.
  3. Avoid selecting clips because they are known misses or spectacular wins. Sample races by a pre-specified rule, then review them without outcome labels.
  4. Randomize review order and use neutral race identifiers where practical; hide result-bearing filenames, thumbnails, and surrounding page elements.
  5. Mark any review where the outcome could not be hidden as "outcome-visible"; do not pool it silently with blinded annotations.

### 2. Use a two-pass protocol to separate prediction from explanation
- Pass A — prediction-time evidence: show only the footage and data that would have been available at the intended forecast cutoff. Record observable signals, uncertainty, and the time at which each signal becomes visible.
- Freeze Pass A labels and timestamp them before opening result information.
- Pass B — explanatory review: after labels are frozen, allow the complete race and result to be examined to classify possible mechanisms (e.g. contact, obstruction, trajectory change, or recovery). Keep these explanations in a separate field.
- If a signal is only recognizable after seeing the finish or later replay, classify it as post-outcome explanatory evidence, not a usable pre-race predictor.
- For signals involving the start or first turn, create a clip ending at the relevant decision cutoff. For later-race events, use a cutoff that matches the actual time at which the prediction would have been issued.

### 3. Validation protocol
- Predefine the forecast cutoff, allowed video window, annotation categories, and sampling method before reviewing outcomes.
- On a subset, compare blinded and outcome-visible annotations to quantify how often event labels or confidence change when the result is known.
- Audit whether features extracted from video are timestamped before the outcome and whether any later footage, replay, captions, or metadata leaked into the predictor.
- Evaluate predictive value only with the blinded prediction-time labels; use post-outcome labels for explanation and error analysis only.
- Report the share of clips that could not be blinded and perform a sensitivity analysis excluding them.

### Batch 072 validation warning
Blinding is not always technically possible: a race's visible progress may reveal likely winners before the finish, and some events can only be interpreted in full-race context. The protocol therefore distinguishes strict pre-outcome evidence from partially outcome-visible review rather than claiming perfect blindness. The cited evidence comes from other sports and general video-analysis practice; it does not establish the size of hindsight bias in boat-race review or prove that this protocol improves prediction ROI.

- Evidence grade: B for general sports-video coding bias concerns; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 073 — Split validation by the intended generalization target: future races, unseen racers, and unseen venues

### 1. There is no single universally correct train/test split
- Research basis:
  - https://link.springer.com/article/10.1007/s10994-024-06585-0 (Davis et al., 2024) explains that sports observations are dependent over time and within the same athlete; if the intended task is generalization to unseen athletes or venues, the split should hold out the relevant subject or venue rather than randomly splitting individual rows.
  - https://link.springer.com/article/10.1007/s10618-022-00894-5 (Hewamalage, Ackermann & Bergmeir, 2023) reviews forecasting evaluation pitfalls and recommends evaluation designs that respect temporal dependence and the actual forecast deployment setting.
- Research hypotheses for boat racing:
  1. The primary deployment question is usually: "Can the model predict future races using information available at that time, including racers and venues it has seen before?" This requires chronological walk-forward testing, not random row splitting.
  2. A different question is: "Can the model handle a racer with little or no historical data?" This requires a racer-held-out or low-history subgroup test.
  3. Another distinct question is: "Can venue-level patterns transfer to a venue with limited training examples?" This requires venue-held-out testing, and should not be conflated with normal future-race performance.
  4. Race rows from the same event, meeting, or repeated snapshot must not be split in a way that lets near-duplicate information appear on both sides when the evaluation claims independence across those groups.
  5. Holding out all known racers or a whole venue may be overly pessimistic for the normal deployment task if the production model legitimately has prior history for them; report it as a cold-start transfer test, not as the sole score.

### 2. Maintain separate evaluation tracks
- Track A — prospective known-population performance: chronological expanding/rolling training windows; each prediction uses only past data and point-in-time features. This is the primary estimate for routine future operation.
- Track B — racer cold-start/generalization: hold out selected racers from model fitting, or evaluate a pre-specified low-history cohort. Report performance by history-count bands; do not let the same racer's future outcomes leak into its own earlier features.
- Track C — venue transfer: hold out one or more venues from venue-specific fitting and assess whether global/course-level relationships transfer. Report venue-specific sample sizes and uncertainty; do not imply that every venue is exchangeable.
- Track D — meeting/event robustness: group related observations and snapshots from the same meeting/event when testing whether a model generalizes to a genuinely separate event block.
- Keep the primary deployment metric separate from cold-start diagnostics. A model can be strong for established racers and weak for newcomers, or vice versa; a single pooled average can hide that difference.

### 3. Validation protocol
- Before each experiment, state the target deployment question and select the matching split design.
- For Track A, enforce prediction-time chronology and point-in-time feature availability; refit preprocessing and learned encoders using training data only.
- For Tracks B and C, define held-out racers/venues before model tuning and prevent their labels from entering feature selection, calibration, or hyperparameter decisions.
- For Track D, keep linked snapshots, repeated race records, and same-meeting clusters together where the intended claim requires event-level independence.
- Report the number of races, unique racers, unique meetings, and venues in each split, plus coverage and uncertainty intervals.
- Do not select a model by averaging all tracks into one score. Decide which track corresponds to deployment, and use the others as robustness diagnostics.

### Batch 073 validation warning
A racer-held-out or venue-held-out test answers a different question from a chronological future-race test. Neither should replace the other. Grouping can reduce leakage but also reduce effective sample size and change the target population. Sports research supports subject- and venue-aware partitioning in appropriate generalization tasks; it does not establish the optimal split for Japanese boat racing. The correct design depends on how the live model will encounter known racers, new racers, meetings, and venues.

- Evidence grade: B for sports-data partitioning principles; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 074 — Data-vintage integrity: distinguish event time, publication time, and retrieval time

### 1. Chronological splits alone do not guarantee a real-time backtest
- Research basis:
  - https://www.journals.uchicago.edu/doi/10.1086/322915 (Croushore & Stark, 2001) describes real-time data vintages and demonstrates why revised historical datasets can produce misleading forecast evaluations if they are substituted for the information available at the original forecast date.
  - https://assets.henley.ac.uk/v3/fileUploads/research/ICM-2018-02-Clements-and-Galvao-mtime20180724171057_2020-10-14-084011.pdf (Clements & Galvão, 2018) surveys methods for forecasting with data subject to revision and distinguishes forecasting first releases from forecasting later revised values.
  - https://www.sciencedirect.com/science/article/pii/S0304407601000720 (Croushore & Stark, 2001) explains the use of archived data snapshots ("vintages") for forecast evaluation.
- Research hypotheses for boat racing:
  1. A record's event time (when the race condition or measurement occurred) is not necessarily the time the information became publicly available.
  2. Retrieval time (when the pipeline fetched the record) is not proof of first-publication time. A value fetched today may describe an earlier event and may have been corrected since its initial publication.
  3. A historical backtest built from today's latest database can unknowingly use corrected racer, motor, exhibition, or result values that were unavailable at the original prediction cutoff.
  4. Store separate timestamps where available: event/effective time, source publication/update time, retrieval time, and forecast cutoff. Retain source version or content hash.
  5. When original publication time or historical versions cannot be established, mark the field as "latest-vintage only" and do not claim it is a fully point-in-time-valid feature.

### 2. Preserve the information set that actually existed at each forecast
- For every prediction snapshot, preserve the exact raw source payload or immutable normalized snapshot, source URL/identifier, retrieval timestamp, source-reported update time, and content hash.
- Feature eligibility rule: a feature may enter a prediction only if its availability time is no later than the declared forecast cutoff. If availability time is unknown, treat the feature as unverified for strict real-time testing.
- If a source later corrects a value, retain both the original captured value and the corrected value as separate vintages; never silently overwrite the historical prediction input.
- Distinguish target truth from predictor vintage: the final official race result may be used to score a prediction after settlement, but it must never be fed into features for that same pre-race prediction.
- Keep a "latest-vintage research" track for broad retrospective pattern discovery, but label it separately from strict point-in-time backtests.

### 3. Validation protocol
- Audit each feature family (racer stats, period/class, motor, exhibition, odds, venue/weather, video labels) for event time, publication/update time, retrieval time, and historical-version availability.
- Create a vintage coverage report: percentage of feature values with verifiable availability timestamps, percentage with immutable archived snapshots, and percentage available only in current/latest form.
- Re-run a representative historical sample using archived prediction-time snapshots and compare it with a backtest built from current latest-vintage data; report differences in feature values, candidate rankings, six-ticket sets, and evaluation metrics.
- Do not use unverifiable latest-vintage-only fields in the strict primary backtest. Evaluate them in a separate sensitivity analysis.
- Preserve the forecast cutoff and the source snapshot hash with each prediction so exact-input replay can detect any vintage mismatch.

### Batch 074 validation warning
Not every boat-race data source necessarily revises records, and revision risk may differ by field and provider. The cited real-time-vintage literature is largely based on economic statistics; it motivates the information-set principle but does not quantify revision risk in Japanese boat-race sources. If historical source versions were never archived, the original vintage may be impossible to reconstruct; this limitation must be reported rather than guessed. This batch adds an audit and data-governance hypothesis, not evidence of improved hit rate or ROI.

- Evidence grade: B for real-time data-vintage and forecast-evaluation principles; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 075 — Conditional complementarity: measure when a model adds information, not just whether it is different

### 1. Diversity is useful only when it contributes reliable information
- Research basis:
  - https://www.sciencedirect.com/science/article/pii/S0377221711009714 (Lessmann et al., 2012) studies competitive-event forecasting and finds that base-model strength and diversity both matter; its horse-racing results caution against assuming that a simple average is always the best combination.
  - https://www.sciencedirect.com/science/article/abs/pii/S0169207022001480 (forecast-combination review) discusses error correlation, subset selection, and the risk of adding redundant or weak forecasts.
  - https://www.sciencedirect.com/science/article/abs/pii/S0377221721008730 (Kang et al., 2022) studies using forecast diversity information when estimating combination weights.
- Research hypotheses for boat racing:
  1. Two models that disagree often are not automatically complementary: one may simply be noisy or systematically miscalibrated.
  2. A model's value is conditional: it may add useful information in certain venue, course, field-composition, weather, motor, or uncertainty regimes, but be redundant or harmful elsewhere.
  3. Global prediction correlation can conceal conditional complementarity. Measure paired residual/error relationships by pre-specified race regimes as well as overall.
  4. Ask whether model B improves the forecast after model A is already known (incremental information), rather than merely whether A and B make different picks.
  5. Preserve model-specific strengths as diagnostics even if a model is not included in the final ensemble.

### 2. Evaluate incremental contribution without subgroup overfitting
- Generate strictly out-of-fold / walk-forward predictions from every base model on identical races and identical forecast cutoffs.
- For each candidate model, compare: standalone probability quality, standalone six-ticket decision quality, error correlation with the current ensemble, and incremental ensemble quality when added.
- Calculate paired differences in proper scores and fixed six-ticket utility; do not use pick disagreement rate alone as a diversity score.
- Predefine a small number of operationally meaningful regimes (for example, venue group, course-1 strength band, field experience, or data-quality tier). Avoid scanning dozens of tiny slices and selecting the best-looking one.
- Use partial pooling or shrinkage for regime-specific incremental effects where sample sizes are small; report effective sample counts and uncertainty intervals.
- Test whether the incremental gain persists in later chronological blocks and whether it survives removal of any single high-payout race.
- Prefer a smaller ensemble if additional models add little out-of-sample value or make weights unstable.

### 3. Validation protocol
- Freeze the current champion ensemble and candidate model set before evaluation.
- Build a paired dataset containing all base-model forecasts, champion forecast, challenger forecast, selected six-ticket set, settled outcome, and point-in-time payout.
- Report overall and pre-specified regime-specific incremental score differences, six-ticket hit-rate differences, ROI/profit differences, error correlations, and uncertainty intervals.
- Use a nested chronological procedure: estimate combination weights and select candidate members only on earlier data, then evaluate the frozen combination on the next untouched block.
- Treat a subgroup gain as exploratory unless it was pre-specified or independently replicated on later data.
- Retain the unchanged champion as fallback whenever the estimated incremental contribution is uncertain or negative.

### Batch 075 validation warning
Forecast diversity is not a guarantee of better performance. Correlation estimates and subgroup effects can be unstable, especially with rare exact-order outcomes and heavy-tailed payouts. The cited competitive-event evidence comes from horse racing and broader forecasting literature; it does not establish that any current boat-race model component is complementary or profitable. This batch proposes a way to test incremental contribution and does not authorize model adoption.

- Evidence grade: B for forecast-combination and competitive-event principles; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 076 — Tail calibration: validate the rare outcomes that drive longshot returns

### 1. Good average calibration can hide poor probabilities for rare, high-impact outcomes
- Research basis:
  - https://www.tandfonline.com/doi/full/10.1080/01621459.2025.2506194 (2025, "Tail Calibration of Probabilistic Forecasts") develops calibration concepts focused on extreme/tail regions, distinguishing overall calibration from reliability in the regions where rare outcomes occur.
  - https://arxiv.org/abs/2610.10076 (Wessel & Allen, 2026 preprint) studies outcome-conditional recalibration and argues that marginal calibration can conceal miscalibration in outcome regions of particular interest; its empirical applications are not sports betting.
  - https://arxiv.org/abs/1906.02530 (Ovadia et al., 2019) evaluates predictive uncertainty under dataset shift and finds that calibration/uncertainty quality can deteriorate when the test distribution changes.
- Research hypotheses for boat racing:
  1. A model can appear acceptable on average while systematically overestimating low-probability exact-order combinations or underestimating rare upset scenarios.
  2. Since six-ticket ROI may be strongly affected by rare high-payout outcomes, evaluate probability reliability in pre-defined probability bands and outcome classes, not only across all races.
  3. Separate "rare outcome probability calibration" from "whether the ticket selector chooses that outcome"; the former is forecast quality, the latter is a decision-policy question (see Batch 070).
  4. Avoid defining tail groups by the realized payout after the race. Define them using information available before the race, such as forecast probability bands, pre-race odds bands, or pre-specified structural scenario labels.
  5. Do not assume that a longshot's high payout means its probability was accurately estimated; payout magnitude and event probability are different quantities.

### 2. A practical tail-calibration audit for six-ticket predictions
- For exact ordered combinations, preserve the full predicted probability for each candidate outcome, including outcomes not selected in the six tickets where the full distribution is available.
- Predefine probability bands with adequate sample size; report observed frequency, mean predicted probability, calibration gap, and uncertainty interval for each band.
- Separately audit:
  - low-probability exact-order outcomes;
  - upset / non-favorite winner scenarios;
  - outcomes involving a pre-defined weakly supported course or racer;
  - selected longshot tickets versus comparable unselected longshot candidates.
- Use reliability diagrams or smooth calibration curves with uncertainty bands; avoid over-interpreting tiny bins or single large payouts.
- Report both event counts and race counts, because multiple candidate combinations from one race are dependent and must not be treated as independent observations.
- Where data are sparse, use coarser pre-specified bins or partial pooling; do not create many narrow tail groups just to find a profitable-looking slice.
- Track log loss/Brier score or an appropriate joint-outcome score alongside calibration; a model that predicts tiny probabilities for everything may look safe in a narrow subset but have poor resolution or decision value.

### 3. Validation protocol
- Freeze the probability-band definitions, outcome groups, and primary calibration diagnostics before examining the evaluation block.
- Use chronological out-of-sample predictions and point-in-time inputs; never calibrate on the same races used to report final performance.
- Compare the champion and challenger on identical races, reporting overall calibration and tail calibration separately.
- Quantify uncertainty using race- or meeting-cluster-aware intervals; retain the dependence among multiple combinations from the same race.
- Test whether tail-calibration differences persist across later blocks and venues, and whether they improve the fixed six-ticket decision without damaging overall probability quality.
- Treat high-payout contribution analysis as a separate robustness diagnostic; do not remove large wins or redefine the tail after seeing the return.

### Batch 076 validation warning
Tail calibration is statistically difficult because rare outcomes provide few observations and probability bins can be unstable. Tail-focused calibration can reveal weaknesses hidden by aggregate metrics, but it does not guarantee better ticket selection or positive ROI. The cited tail-calibration work is general statistical methodology and recent preprint research; none validates a boat-race betting edge. This batch is a research audit proposal only, not a production change.

- Evidence grade: B for general calibration and tail-calibration methodology; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 077 — Market benchmark and information timing: measure whether the model adds signal beyond the odds

### 1. A forecast should be compared with the information already aggregated by the market
- Research basis:
  - https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6860338 (Wilkens, 2026 working paper; UK horse racing): out-of-sample results report that starting prices are difficult to beat at race time, while models can add more value earlier in the day relative to morning exchange odds. This is a recent working paper, not established evidence and not Japanese boat-race evidence.
  - https://www.sciencedirect.com/science/article/pii/S0167268109000833 (Smith, Paton & Vaughan Williams, 2009): UK horse-racing exchange odds carried predictive information, with market liquidity relevant to the comparison.
  - https://www.sciencedirect.com/science/article/pii/S0169207009002155 (Smith & Vaughan Williams, 2010): favourite–longshot bias changed over time, cautioning against treating market-probability transformations as permanently fixed.
  - https://www.sciencedirect.com/science/article/pii/S0165176518304026 (Suhonen et al., 2018): in a pari-mutuel horse-racing dataset, bet timing and stake size were associated with returns; this supports recording the time of the odds snapshot, not assuming all snapshots are equivalent.
- Research hypotheses for boat racing:
  1. A model with a high hit rate may simply reproduce the market's favorite selections; it has not demonstrated incremental forecasting skill until compared against a market-only baseline at the same information cutoff.
  2. The model's incremental value may differ by forecast horizon: well before the race, racer/venue/exhibition signals may add information that is later incorporated into odds.
  3. Late odds movement is not automatically evidence of informed money or a reliable signal. It may reflect pool size, late public demand, information arrival, or changes in the available pool.
  4. Market probabilities and the model must be timestamp-aligned. Comparing an early model forecast with final odds gives the market information it did not yet have at the model's forecast time.
  5. For pari-mutuel trifecta markets, do not naively normalize reciprocal odds as if each combination were an independent fixed-odds contract. Pool structure, takeout, sparse combinations, and late pool changes require an explicitly justified transformation; if unavailable, use market rank/odds bands as descriptive benchmarks rather than pretending they are calibrated probabilities.

### 2. A practical market-baseline audit
- Save odds or pool snapshots at fixed, operationally feasible cutoffs (for example, first reliable capture, a pre-race intermediate cutoff, and the final available pre-start snapshot). Record the actual timestamp, source, missingness, and whether the snapshot was genuinely available before the prediction was frozen.
- For each cutoff, build a market-only baseline using only information available at that same cutoff. Compare it with the model on identical races and identical forecast horizons.
- Evaluate probability quality where a defensible market probability distribution can be constructed; otherwise compare ranking quality and six-ticket decision performance without labeling market ranks as probabilities.
- Report incremental paired differences in proper scores (only for valid probability forecasts), top-ranked outcome accuracy, six-ticket hit rate, ROI, and uncertainty intervals.
- Segment only a small set of pre-specified conditions: forecast horizon, venue/course, odds concentration, and data-quality/pool-size tier. Use shrinkage or broad groups where samples are sparse.
- Track model-versus-market disagreement as a diagnostic, not as a reason by itself to bet an outsider. Inspect whether disagreements are systematically informative out of sample.
- Evaluate odds movement separately from the static market baseline. Test whether movement adds predictive value after controlling for the initial odds and known race information, and preserve the direction and timestamp of every movement feature.

### 3. Validation protocol
- Freeze forecast cutoffs, market snapshot rules, probability conversion method (if any), and primary metrics before evaluating the test period.
- Use strictly chronological evaluation. The market baseline and model must see the same information available at each cutoff; no final odds or post-start pool data may leak into an earlier forecast.
- Compare champion, challenger, and market-only baseline on exactly matched races. Report missing-snapshot coverage so the comparison cannot silently favor races with better data.
- Test whether any incremental gain persists in later chronological blocks and across venues; quantify uncertainty with race/meeting-aware intervals.
- Keep predictive accuracy, six-ticket decision value, and realized pari-mutuel return as separate outcomes. Beating the market baseline on one metric does not imply positive ROI.
- Treat any market-derived feature as research-only until its point-in-time provenance and out-of-sample contribution are verified.

### Batch 077 validation warning
Market odds can be a strong benchmark, but their informativeness varies with liquidity, timing, market structure, and the available information set. Horse-racing findings are methodological analogies only; they do not establish the efficiency of Japanese boat-race odds or a profitable edge. Closing-odds comparisons can be misleading if timestamps or settlement definitions differ. This batch adds a benchmark and audit protocol only; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: B for market-benchmark and pari-mutuel timing principles; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 078 — Synthetic race-world tests: separate rating error, race-flow error, and irreducible randomness

### 1. Why real results alone cannot identify every source of prediction error
- Research basis:
  - https://link.springer.com/article/10.1007/s10257-022-00560-9 (Garnica-Caparrós, Memmert & Wunderlich, 2022) proposes a simulation framework for sports forecasting because observed event outcomes are single realizations from unknown distributions; it separates competitor rating, forecasting method, and validation.
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC9199346/ (open-access version) explains how controlled artificial data can expose failure modes that are difficult to identify in real competitions.
- Research hypotheses for boat racing:
  1. A miss can arise because racer/boat strength was estimated incorrectly, because the race-flow model translated strengths into the wrong order, because an important condition was missing, or because a low-probability event simply occurred.
  2. A single realized race cannot reveal which explanation is correct. A controlled synthetic environment can, because the data-generating mechanism is known by construction.
  3. Synthetic tests do not prove real-world predictive power. Their role is to test whether the model behaves sensibly when a known mechanism is present or absent.
  4. The simulator must include uncertainty and interactions; a deterministic toy world may reward brittle rules that fail in real races.

### 2. Build a small set of controlled race scenarios
- Create synthetic race populations with known latent racer ability, start reliability, course advantage, motor effect, weather/venue condition, interaction effects, and stochastic race incidents.
- Generate scenarios separately:
  - ability-dominant races, where stronger racers usually prevail;
  - start/slit-dominant races, where start execution strongly affects the first-turn order;
  - course/venue-dominant races, where positional advantage matters;
  - motor-condition interactions, where the same motor has different effects across racers or conditions;
  - high-variance races, where outcomes remain uncertain even with correct inputs;
  - distribution-shift races, where a previously learned relationship changes.
- Include controlled ablations: remove one signal at a time, corrupt its measurement, delay its availability, or inject missing-not-at-random data. Keep the true generating values hidden from the model under test.
- Generate multiple independent seeds and enough races per scenario to distinguish stable behavior from seed luck.

### 3. Diagnose model behavior against known truth
- Compare the estimated racer strengths with the simulator's known latent strengths; separately compare predicted race-order probabilities with the known generating probabilities.
- Measure whether the model overreacts to noisy start samples, overweights motor signals, ignores course interactions, or becomes overconfident under shift.
- Test counterfactual consistency: when one known factor is changed while all other simulated conditions are held fixed, the model's prediction should change in the expected direction only if the modeled relationship supports it.
- Check probability calibration and full-order coherence as well as six-ticket decision quality; do not let a good ticket result conceal a broken internal probability model.
- Use synthetic data for unit tests and stress tests, then return to chronological real-data evaluation for any claim about actual performance.

### 4. Validation protocol
- Pre-register the simulator mechanisms, parameter ranges, expected qualitative behaviors, and failure criteria before running candidate models.
- Keep simulator code and seeds versioned; separate scenario-generation code from model code to prevent accidental access to hidden truth.
- Evaluate multiple seeds and parameter settings, including settings intentionally unlike the training generator.
- Report failures by scenario and mechanism, not only a single aggregate score.
- Do not tune the model repeatedly to one fixed simulator; rotate held-out seeds and vary plausible generating mechanisms.
- A candidate that fails basic known-truth tests should not proceed to expensive real-world evaluation. Passing synthetic tests is necessary quality control at most, never proof of profitability.

### Batch 078 validation warning
Synthetic race data are only as realistic as their assumptions. A model can pass a simulator by learning simulator artifacts, and no simulated return establishes a real betting edge. The cited work is general sports-forecasting methodology, not evidence specific to Japanese boat racing. This batch adds a controlled diagnostic framework only; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: B for the general simulation-based diagnosis principle; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 079 — Continuous-video event detection: measure false alarms across the whole race, not only around known incidents

### 1. Clip-level accuracy can overstate usefulness in real race review
- Research basis:
  - https://www.mdpi.com/2411-5142/11/4/498 (2026, automated football event detection): evaluates detections across continuous match footage and discusses how short clips centered on known events can overstate practical performance because ordinary play greatly outnumbers target events; it also highlights broadcast-camera coverage gaps and annotation disagreement.
  - https://openreview.net/pdf/93157c2bb2f394950a7f7fe3b2c4f6dd7e313976.pdf (ASAP sports video benchmark): reports human verification of event-to-video alignment and illustrates that timestamp quality is a distinct measurement from event classification.
  - https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269330 (Bruce et al., 2022): reports differences in reliability across event frequency and subjectivity, and higher agreement for video-based than live coding in netball.
- Research hypotheses for boat racing:
  1. A detector tested only on clips already known to contain a start, contact, or turn event may appear accurate while generating many false alarms when run over an entire race replay.
  2. Event detection, event classification, and timestamp alignment are separate tasks and should receive separate metrics.
  3. A camera cut, replay, occlusion, or missing view can make an event unobservable; absence from the broadcast should not automatically be labeled as absence from the race.
  4. Rare but consequential events (contact, lane obstruction, loss of balance) need event-level recall and precision reporting, but their low base rate makes false-positive burden especially important.
  5. A useful review assistant should rank candidate moments for human inspection rather than claim definitive causal interpretation from a visual alert.

### 2. A practical full-replay evaluation
- Define the target event taxonomy and observable evidence before labeling. Keep directly visible events (e.g., clear contact or visible course deviation) separate from inferred causes (e.g., hesitation or tactical intent).
- Run the detector over complete continuous replays, including routine sections with no target event; do not evaluate only pre-cut positive clips.
- Match predicted and reference events using pre-defined temporal tolerance windows; report event precision, recall, F1, false alerts per race/minute, and timestamp error separately.
- Report performance by event class, camera/view quality, replay/cut status, and event frequency; retain an explicit "not observable / uncertain" label.
- Measure candidate-review efficiency: how many minutes of footage must a human inspect to find a true event, and what proportion of important events are missed?
- Compare machine suggestions with independent human labels on a stratified sample, including ordinary no-event footage and ambiguous cases. Resolve disagreements under a documented adjudication rule.

### 3. Validation protocol
- Freeze event definitions, temporal matching tolerance, and primary metrics before opening the held-out race set.
- Split by whole race or meeting, not adjacent frames or clips from the same replay, to prevent near-duplicate leakage.
- Include complete races from different venues and broadcast conditions; keep some venues or camera styles untouched until final evaluation.
- Report confidence intervals clustered by race/meeting; do not treat thousands of adjacent frames as independent examples.
- Test whether the tool reduces human review time at a fixed acceptable miss rate; a high frame-level accuracy score alone is not sufficient.
- Use automated detections only as review prompts until full-replay precision, recall, timestamp accuracy, and observability limitations are independently validated.

### Batch 079 validation warning
The cited continuous-footage findings come from football and other sports, not Japanese boat-race broadcasts. Camera editing, event frequency, vessel visibility, and race structure differ substantially. A detector's success on curated clips cannot establish full-replay usefulness, and event detection does not establish why a racer acted. This batch proposes a video-review evaluation protocol only; it does not demonstrate improved prediction hit rate/ROI and does not authorize production adoption.

- Evidence grade: B for full-sequence event-detection and annotation-evaluation principles; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 080 — Reforecast after race-card changes: model the changed field, not just the changed row

### 1. A late change can alter the entire race structure
- Research basis:
  - https://www.boatrace.jp/owpc/pc/race/information?hd=20261031&jcd=13 (BOAT RACE official race information) records race incidents, motor/boat changes, absences, and returns during a meeting.
  - https://www.boatrace.jp/owpc/pc/race/racelist?hd=20261224&jcd=13&rno=4 (BOAT RACE official race-card page) shows the race-card context and links to race information, odds, and immediate pre-race information.
  - https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2021.678489/full (2021 sports decision-support research) discusses the data-quality and last-minute-change problem in participant availability; the sport differs, but the need to update the modeled field after a roster change is transferable as a process principle.
- Research hypotheses for boat racing:
  1. A withdrawal, disqualification/賞典除外, racer substitution where applicable, or motor/boat change can invalidate more than one row of the original feature table.
  2. Removing or changing one racer can alter the likely entry order, start matchup, first-turn attack paths, and the relative opportunity of the remaining boats; simply deleting the affected racer while retaining all other predicted probabilities is not coherent.
  3. A motor/boat change should reset or qualify the affected equipment history from the effective date/race; prior performance on the old equipment must not be attributed uncritically to the new equipment.
  4. The effect of a change is conditional on the replacement, lane/course, remaining field, venue, and race-flow assumptions; do not apply a fixed universal penalty.
  5. Official race-information records show that motor/boat changes and absences are real operational events, but they do not by themselves quantify the effect on winning probability or prove a betting edge.

### 2. A practical change-impact ledger
- Store each race-card version as a snapshot with race ID, retrieval timestamp, source, and effective-from race/time.
- Classify the event: racer absent/withdrawn, racer status or eligibility changed, motor changed, boat changed, race-card/entry-order correction, or other official notice. Keep the official wording and normalized category separately.
- Mark the previous forecast as a forecast for the previous field version; do not overwrite it. Generate a new version only after confirming the change and its effective time.
- Rebuild the entire race feature matrix after a field change. Recalculate field-relative variables, course/start matchups, interaction features, and the joint finish-order distribution.
- For equipment changes, split the racer's history into old-equipment and new-equipment periods. Use only observations after the change to estimate new-equipment performance; initially shrink sparse new-equipment estimates toward a conservative prior.
- For uncertain or unconfirmed reports, maintain explicit scenarios (change confirmed / not confirmed) and avoid silently treating a rumor as fact.
- Record which of the six tickets changed, which probabilities moved, and why. Separate a genuine model update from a ticket reshuffle caused only by a data correction.

### 3. Validation protocol
- Construct a historical audit set of races with official changes and a matched control set without changes. Use only records available before each forecast cutoff.
- Compare three policies on identical races: stale forecast (diagnostic only), simple row-level patch, and full-field reforecast. Do not deploy the stale policy; it is a baseline to quantify the cost of ignoring updates.
- Evaluate forecast quality, six-ticket hit rate, ROI, ticket churn, update latency, and the fraction of changes correctly detected. Keep probability quality and betting returns separate.
- Stratify by change type and effective timing; do not pool motor/boat changes with racer withdrawals as if their mechanisms were identical.
- Check that historical equipment records are correctly segmented and that no post-change results leak into the pre-change estimate.
- Report coverage: how many official changes were detected, how many source records were delayed or unavailable, and how often the system failed to rebuild before the race cutoff.
- Require chronological out-of-sample replication and race/meeting-aware uncertainty intervals before considering any update policy for production.

### Batch 080 validation warning
The official BOAT RACE pages establish that changes and absences are recorded, not the predictive magnitude of their effects. The broader sports-availability research is not boat-race-specific. A reforecast may improve consistency while leaving hit rate or ROI unchanged; it can also hurt if noisy reports trigger unnecessary updates. This batch adds a change-management and validation protocol only; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: A for existence of official race-information records; B for general late-change handling principles; C for predictive transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 081 — Context-adjusted racer contribution: distinguish predictive importance from a substitution effect

### 1. A strong predictor is not automatically a racer-specific causal contribution
- Research basis:
  - https://proceedings.mlr.press/v236/de-bacco24a.html (De Bacco, Wang & Blei, 2024): proposes a causality-inspired adjusted plus-minus model for player evaluation, defining player value through a hypothetical substitution while addressing confounding in team-sport lineups.
  - https://link.springer.com/article/10.1007/s10994-024-06585-0 (2024 sports analytics methodology review): distinguishes counterfactual explanations from causal counterfactuals and recommends checking model behavior in domain-plausible scenarios.
  - https://www.sciencedirect.com/science/article/pii/S0950705117301223 (Constantinou & Fenton, 2017): discusses combining domain knowledge and data engineering rather than assuming a large feature set alone identifies useful relationships.
- Research hypotheses for boat racing:
  1. A racer may have strong observed results partly because of favorable course assignments, strong motors, venue conditions, or weaker opposition; raw finishing rates do not isolate the racer's contribution.
  2. Feature importance or SHAP attribution indicates how a fitted model uses information, not how much the race outcome would change if that racer were replaced.
  3. A useful adjusted racer profile should account for the field and context: course/lane, venue, motor/boat, start conditions, opponent strength, race class/period, and time-varying form.
  4. Because boat races are six-way dependent contests, one racer's contribution is relative to the five opponents and the race configuration; independent per-racer win models can yield incoherent comparisons.
  5. A hypothetical replacement effect is only identifiable where comparable contexts provide overlap. If a racer almost never appears in a given context, report uncertainty rather than extrapolate confidently.

### 2. A practical context-adjusted contribution analysis
- Define the target intervention precisely, such as replacing racer A with a reference-level racer while holding the course, venue, equipment assumptions, and other five entrants fixed. This is a model-based estimand, not automatically a real-world causal effect.
- Build a race-level or finish-order model that includes all six entrants jointly and adjusts for pre-race context. Use regularization/partial pooling for racer, venue, course, equipment, and interaction effects.
- Separate stable racer skill from context-sensitive performance: estimate racer effects across comparable settings, then report context interactions only where sample support is adequate.
- For each racer, report both (a) predictive contribution to the forecast under observed conditions and (b) the estimated change under the explicitly defined replacement scenario. Never label these as the same quantity.
- Include uncertainty intervals, effective sample size, and overlap/positivity diagnostics for every replacement comparison.
- Run sensitivity checks for omitted context, alternative reference racers, and plausible opponent-strength specifications. If the estimated substitution effect changes materially, mark it as fragile.
- Preserve race-level probability coherence after changing one entrant; recompute the joint finish-order distribution rather than subtracting a fixed percentage from one racer's probability.

### 3. Validation protocol
- Freeze the replacement estimand, reference-racer definition, context variables, and eligible comparison population before analysis.
- Use chronological out-of-sample data and only point-in-time features. Keep the final evaluation period untouched while estimating adjustments.
- Test synthetic cases where the true racer contribution is known, including deliberately confounded cases in which raw win rate favors the wrong racer.
- On real data, compare adjusted estimates with simple baselines and report predictive scores separately from causal/substitution interpretation.
- Use matched or weighted comparisons only where covariate overlap is adequate; show excluded cases and balance diagnostics.
- Check stability across venues, course positions, and time periods. Treat heterogeneous effects as exploratory unless independently replicated.
- Do not use estimated replacement effects as a ticket rule until a separately frozen policy demonstrates incremental six-ticket value in chronological validation.

### Batch 081 validation warning
Observational race data do not randomize racers across lanes, motors, opponents, or conditions. Even careful adjustment may leave unmeasured confounding, and a model-based substitution scenario is not proof of what would happen in a real counterfactual race. The cited adjusted plus-minus research concerns team sports, not six-boat Japanese racing. This batch adds a context-adjusted evaluation framework only; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: B for adjusted player-value and sports-analytics principles; C for causal transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 082 — Individual racer form-regime shifts: detect persistent changes without confusing them with noise

### 1. Distinguish an individual regime change from ordinary variation
- Research basis:
  - https://ideas.repec.org/a/spr/compst/v36y2021i3d10.1007_s00180-020-00992-2.html (Kim et al., 2021): develops Bayesian binary segmentation for detecting changing success rates and streakiness in individual sports data.
  - https://pubmed.ncbi.nlm.nih.gov/39019443/ (Yung et al., 2024): demonstrates univariate and multivariate change-point analysis on longitudinal data from one professional football player; different measures can signal changes at different times.
  - https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0265848 (Teune et al., 2022): illustrates that univariate and multivariate change-point analyses can identify different kinds of within-player behavioral shifts.
- This batch is specifically about a single racer's latent performance regime changing over time. It is not the same as population-wide model drift, a venue trend, or simply giving recent races a larger fixed weight.
- A short winning/losing streak is not sufficient evidence of a real form change. Race outcomes are noisy and strongly affected by course, motor, opponents, weather, and race development.

### 2. Candidate model design for boat-race research
- Maintain a stable long-run racer ability estimate as the prior/reference level, then estimate a time-varying individual deviation around it. Do not replace the long-run estimate after a small number of recent results.
- Use point-in-time, pre-race information only. Candidate signals include context-adjusted start execution, exhibition indicators where available, finish-position residuals after accounting for race context, and repeatable behavior indicators. Keep raw outcomes and adjusted residuals separate.
- Consider a Bayesian change-point or hidden-regime model with a small number of interpretable states (for example, baseline, improved, deteriorated). Permit gradual change as well as abrupt shifts; avoid forcing a change point when the evidence is weak.
- Model observation noise and opportunity differences. A racer with only a few recent starts, unusual course assignments, or changing equipment should receive wider uncertainty, not an artificially strong form label.
- Separate changes in mean performance from changes in volatility/reliability. A racer may not have become weaker on average but may have become less predictable.
- Track the probability that a meaningful shift has occurred, its estimated onset interval, direction, magnitude, persistence, and evidence count. Use labels such as “possible shift” until posterior support and persistence criteria are met.
- Do not let a detected shift automatically alter ticket selection. Feed it into the forecast as a bounded, uncertainty-weighted adjustment and recompute the full six-racer race distribution.

### 3. Validation protocol
- Compare a stable long-run baseline, a simple recency-weighted baseline, and the individual change-point model on identical chronological test races.
- Evaluate detection quality separately from race prediction: false alarms per racer-start window, detection delay after a known synthetic shift, missed shifts, and probability calibration for shift events.
- Create synthetic racer histories with known abrupt and gradual changes, temporary streaks, changes in variance only, small sample sizes, and confounding course/equipment changes. Verify that the detector does not label random streaks or context changes as intrinsic form shifts.
- On real historical data, use strictly forward-only updates; never use later results to determine when a past shift began.
- Report forecast log loss/Brier score and six-ticket hit rate/ROI separately, with racer- and meeting-clustered uncertainty intervals. Check results by venue, course, class, and sample-support band.
- Require incremental out-of-sample value over both stable and recency baselines before any shift signal is allowed into the live model.

### Batch 082 validation warning
The cited methods support the general feasibility of longitudinal change-point and streak analysis in sports, but they do not establish that such a signal predicts Japanese boat-race outcomes. In boat racing, equipment, course assignment, opponents, and race conditions can mimic an individual form shift. Detection accuracy and betting value must therefore be demonstrated separately. This batch adds a research hypothesis and test protocol only; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: B for general individual-level sports change detection; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 083 — Individual career trajectories: model development and decline without a one-size-fits-all age curve

### 1. Separate career progression from short-term form shifts
- Research basis:
  - https://doi.org/10.1515/jqas-2021-0112 (Griffin, Hinoveanu & Hopker, 2022): Bayesian longitudinal models estimate individual sporting-performance trajectories while adjusting for confounders; the authors report substantial variation in individual trajectories and peak ages.
  - https://www.degruyterbrill.com/document/doi/10.1515/jqas-2018-0106/html (Santos-Fernandez, Wu & Mengersen, 2019): sports Bayesian modelling review discusses state-space and hidden Markov approaches for time-varying latent performance, alongside hierarchical longitudinal models.
- This is distinct from Batch 082: Batch 082 targets abrupt or persistent *regime shifts* in recent form; this batch models slower career-scale progression, plateau, and decline.
- A single linear age coefficient or a single population-average peak age can misrepresent individuals. Raw career records are also subject to selection and opportunity effects: entrants do not receive identical courses, equipment, opponents, race frequency, or class exposure.

### 2. Candidate model design for boat-race research
- Estimate a population-level smooth career trajectory and partially pooled individual deviations. Use age and/or years since debut as candidate time axes; compare them rather than assuming either is universally best.
- Allow nonlinear development, plateau, and decline with a restrained spline or smooth function. Avoid high flexibility where an individual has few starts; shrink sparse individual curves toward the population curve.
- Adjust for pre-race context such as course, venue, motor/boat, opponent strength, race grade, season, and known condition indicators. Do not interpret a raw finishing-position trend as a pure ability trajectory.
- Separate age, career experience, class/period, and exposure. These variables are correlated but not interchangeable; class changes may reflect selection and promotion as well as underlying performance.
- Model opportunity and participation: long gaps, low start counts, injury/absence proxies where reliably available, and changing race frequency can distort apparent progression. Missing starts must not be treated as poor performances.
- Report an individual's estimated trajectory with uncertainty bands, effective sample size, and the amount of shrinkage toward the cohort. Do not publish a precise “peak age” when the posterior is broad.
- Keep career-scale ability separate from the short-term form component in Batch 082. The forecast may combine them only through a pre-specified, bounded decomposition to avoid counting the same recent results twice.

### 3. Validation protocol
- Compare fixed-age, years-since-debut, population-smooth, and hierarchical individual-trajectory baselines using chronological out-of-sample evaluation.
- Test whether career-trajectory features add predictive information beyond current class/period, long-run racer rating, and recent form; report incremental log loss/Brier score and six-ticket decision metrics separately.
- Check calibration and error by age/experience band, class, venue, course, and sample-support band. Examine whether apparent improvements come only from well-sampled veteran racers.
- Use synthetic trajectories with known early improvement, late improvement, plateau, gradual decline, and abrupt short-term shifts to test recovery and overfitting.
- Audit selection effects: who enters, remains active, receives high-class opportunities, or disappears from the data. Report the population actually represented by each estimate.
- Freeze smoothing complexity and feature definitions before the final chronological holdout. Require replication across later time periods before any career-trajectory signal affects live ticket choices.

### Batch 083 validation warning
The cited longitudinal sports research supports modelling individual performance paths and adjusting for confounders, but its examples are not Japanese boat racing. Age and career experience may have different relationships with performance in this sport, and observed records are affected by class assignment, opportunity, equipment, and participation selection. This batch proposes a research framework only; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: B for general longitudinal athlete modelling; C for transfer to Japanese boat racing.
- Status: research only; not adopted.


## Batch 084 — Opponent composition and competitive intensity: model context-dependent effort without stereotyping

### 1. Japanese boat-racing evidence that the field can affect effort
- Research basis:
  - https://www.rieti.go.jp/en/publications/summary/26010003.html (Wang, Kitagawa & Takahashi, RIETI Discussion Paper 26-E-003, January 2026): uses random assignment to single-sex or mixed-sex races and a policy change as sources of variation; analyzes over 175,000 female racer-race observations from 2017–2022. The study reports heterogeneous changes in start-time effort and advanced-start risk-taking by ability group when the competitive environment changes.
  - https://www.rieti.go.jp/jp/publications/dp/26e003.pdf (same paper, full discussion paper): provides the research design and detailed results.
- This is unusually relevant because it studies Japanese professional speedboat racing directly, rather than transferring a team-sport analogy. It suggests that opponent composition and perceived competitive intensity may influence pre-start effort for some racer groups.
- The finding is not a universal rule that a racer will try harder or less hard against a particular opponent. Effects are heterogeneous, specific to the study setting and population, and should not be converted into deterministic labels.

### 2. Candidate model design
- Represent field composition using pre-race observable variables: opponent ability distribution, class/period mix, experience distribution, and any officially recorded race-category composition. Avoid using sensitive or speculative psychological labels.
- Test whether opponent-strength gaps and field composition interact with each racer's own historical start behavior, ability band, and risk profile.
- Model start timing and start-risk outcomes separately. A more aggressive start distribution can raise the chance of a favorable start while also increasing false-start/late-start risk; do not score a lower mean ST as unconditionally better.
- Use racer-specific partial pooling. A group-average response must not be imposed on every individual; estimate heterogeneity only when each subgroup has adequate observations.
- Distinguish opponent composition from lane/course allocation, motor quality, race grade, venue, and race-day conditions. Preserve the actual pre-race information cutoff and do not infer motivation from finishing position after the event.
- Treat any psychological interpretation as speculative unless supported by a directly observable pre-race signal. The measurable target is a change in start/execution distribution, not an assumed internal state.

### 3. Validation protocol
- First reproduce the published study's descriptive direction where the necessary data and definitions are available; document any mismatch in sample, period, or variable construction.
- Test the incremental value of field-composition interactions against a baseline with racer, course, venue, motor, grade, and time effects.
- Use within-racer comparisons and appropriate meeting/date clustering; where the assignment mechanism permits, exploit it carefully and document the identifying assumptions.
- Evaluate start-time distribution, advanced-start/late-start risk, finish-order probabilities, and six-ticket hit rate/ROI as separate outcomes.
- Check calibration and effect stability across ability bands, race categories, venues, and periods. Correct for multiple subgroup tests and shrink noisy interactions.
- Require a chronological holdout and replication in a later period before allowing any field-composition interaction to influence ticket selection.

### Batch 084 validation warning
The RIETI study provides direct Japanese boat-racing evidence for heterogeneous effort/risk responses in a particular competitive-composition setting. It does not establish that the same effects generalize to all racers, venues, race classes, or prediction targets, nor that exploiting them improves betting returns. The feature is a research candidate only; no hit-rate/ROI improvement is demonstrated and no production adoption is authorized.

- Evidence grade: B for the study's specific Japanese boat-racing result; C for generalization to broad race prediction and betting value.
- Status: research only; not adopted.


## Batch 085 — Exhibition-time rank is a conditional signal: evaluate top-finisher and environment interactions

### 1. Direct evidence from all 24 Japanese venues
- Research basis:
  - https://doi.org/10.2964/jsik_2026_009 (Kondo & Kawase, 2026, Journal of Japan Society of Information and Knowledge): analyzes all races at 24 venues from March 2024 to March 2025 using Spearman/Kendall rank correlations, Top-k analysis, and stratified/interaction analyses.
  - https://ndlsearch.ndl.go.jp/books/R000000004-I034565992 (National Diet Library bibliographic record and abstract): confirms the article metadata and summarizes the results.
- The study reports weak positive overall rank correlation between exhibition-time rank and race finish rank. Top-k analysis found stronger predictive usefulness when focusing on leading finishers rather than assuming exhibition rank predicts the full finishing order equally well.
- The abstract reports condition-specific maxima for Tokuyama, rainy weather, saltwater, and 1800m course length. These are maxima in the study's indicators, not proof that each condition independently causes better prediction or that the same pattern will persist.
- This is a direct Japanese boat-racing study across all 24 venues, making it more relevant than generic sports analogies. It is still a short conference-paper analysis; the abstract alone does not provide enough detail to adopt a betting rule.

### 2. Candidate modelling implications
- Do not apply one universal linear weight to exhibition-time rank across all six racers and all race contexts.
- Evaluate exhibition rank separately for top-1, top-2, and top-3 probability tasks, and for full-order / exact-ticket outcomes. A signal may help identify likely top finishers without resolving their exact order.
- Test pre-specified interactions between exhibition rank and venue, weather, water type, course length, and course assignment. Use hierarchical shrinkage so small venue-condition cells do not produce extreme weights.
- Preserve the distinction between exhibition time, exhibition rank, and the underlying component measurements (lap, straight, turn, start/exhibition ST) where available. A rank discards the size of the time gap; retain both rank and margin-to-field-best.
- Compare raw rank with within-race standardized gaps and venue-condition residuals. Check whether a one-place rank improvement has different meaning when the time gap is tiny versus substantial.
- Keep the signal timestamped. Only use the official exhibition measurement and conditions available before the prediction cutoff; do not backfill later corrected or post-race values.
- Treat condition-specific findings as hypotheses to reproduce, not hard-coded venue/weather bonuses. The exact indicator definitions and sample sizes must be checked in the full paper or raw data before interpretation.

### 3. Validation protocol
- Reproduce the paper's broad results on an independently assembled 24-venue dataset and document differences in time period, exclusions, ranking definitions, and missingness.
- Use chronological holdouts; estimate all rank transformations and interaction weights on training data only.
- Evaluate top-1/top-2/top-3 probability quality, full-order ranking quality, and six-ticket hit rate/ROI separately. Do not infer ticket value from a rank correlation alone.
- Compare: (a) no exhibition feature, (b) one global exhibition-rank feature, (c) venue/course-conditioned feature, and (d) pre-specified weather/water/course-length interactions.
- Report sample counts and uncertainty for every interaction cell; apply shrinkage and multiplicity control. Require stable replication across periods before trusting a condition-specific maximum.
- Check whether the exhibition feature adds value beyond motor, racer, course, start, and other exhibition components; avoid double-counting correlated measurements.
- Preserve a final untouched chronological holdout and prohibit production adoption until incremental probability and six-ticket decision value are both demonstrated.

### Batch 085 validation warning
The study provides direct all-venue Japanese boat-racing evidence that exhibition-time rank has weak overall association with finish rank and potentially stronger usefulness for top finishers and selected conditions. It does not show that a fixed exhibition-rank rule improves six-ticket hit rate or ROI. The available abstract does not fully specify all subgroup sample sizes and uncertainty. This batch adds a conditional-feature hypothesis and replication protocol only; no production change or performance improvement is claimed.

- Evidence grade: B for the reported 24-venue descriptive findings; C for causal interpretation and betting-value transfer.
- Status: research only; not adopted.


## Batch 086 — Weather as a time-varying race-state: align wind vectors and measurements to each start

### 1. Why a daily weather label is too coarse
- Research and operational evidence:
  - https://www.wxbc.jp/bizcasestudies/web/00028/ (Weather Business Consortium / Sports Weather case study): documents live water-surface observation at boat-racing venues, collection of temperature, humidity, wind direction, wind speed and pressure, and matching observation records to race start times for analysis of weather conditions associated with false starts.
  - https://www.boatrace-karatsu.jp/uploads/info/karatsu_capture_book_03.pdf (Boat Race Karatsu official venue guide): describes a characteristic within-day wind-direction shift at Karatsu and reports different course-result patterns under strong following and head winds. The guide is venue-specific historical material, not a nationwide causal estimate.
  - https://www.boatrace.jp/extent/common/en/about/ (BOAT RACE official rules/guide): confirms the flying-start system and the consequence of F/L starts, supporting the need to model start risk separately from ordinary speed advantage.
- Wind and water conditions can change during a meeting. A single “today's wind” label or a morning observation can misrepresent the actual conditions at a later race.
- Direction relative to the course matters as well as raw wind speed. A headwind, tailwind, and crosswind should not be treated as interchangeable values with the same magnitude.
- The official Karatsu guide illustrates that within-day patterns can be venue-specific; do not generalize its race-number pattern to other venues.

### 2. Candidate feature and data design
- Store weather observations as timestamped snapshots, not one daily row: venue, observation time, target race/start time, wind direction, wind speed, gust if available, air temperature, humidity, pressure, wave height, and source/quality metadata.
- Convert compass direction to a course-relative vector using a verified venue/course orientation. Retain both raw compass direction and relative head/tail/crosswind components; do not assume the course bearing or sign convention without validation.
- Calculate the age of the latest observation at prediction time and the elapsed time from observation to scheduled start. A stale observation should increase uncertainty rather than be treated as current truth.
- Where reliable repeated observations exist, derive short-horizon trends and variability (e.g. recent change in speed/direction, gustiness, direction reversals). Avoid using a future observation or post-start measurement for an earlier forecast.
- Model wind effects as interactions with venue geometry, actual entry course, start behavior and turn/attack path. Keep the effects on start timing/F-L risk distinct from effects on first-turn flow and finishing order.
- Use official, timestamped water-surface measurements where possible. If only a broad weather-station forecast is available, label it as a proxy and quantify its spatial/temporal mismatch.
- Keep missingness explicit: unavailable wind, wave or timestamp fields are not zero and should not silently inherit a previous race's reading without a freshness flag.

### 3. Validation protocol
- Reconstruct the exact weather snapshot available at each historical prediction cutoff and match it to the actual race start time. Audit timestamp, timezone, delayed publication and sensor outages.
- Compare a daily-label baseline, latest-snapshot model, and time-varying vector/trend model on identical chronological races.
- Evaluate weather forecast error and observation staleness separately from race prediction. Then measure start-time distribution, F/L risk, course-specific top-1/top-2/top-3 probabilities, exact six-ticket hit rate and ROI.
- Stratify by venue, actual entry, wind direction sector, speed band, observation age, race number/time-of-day and season. Use venue-specific effects with partial pooling rather than universal hard-coded wind bonuses.
- Test whether weather features add information beyond venue, course, motor, exhibition and racer start profiles. Check correlated inputs and avoid double-counting wind-derived venue labels.
- Use race/day or meeting-clustered uncertainty intervals. Preserve an untouched chronological holdout and report sensor coverage and stale/missing-snapshot rates.
- A feature may be retained for start-risk calibration even if it does not improve exact-ticket hit rate; keep those conclusions separate.

### Batch 086 validation warning
The WXBC case study establishes that timestamp-matched meteorological observations have been used in Japanese boat-racing operations and analyzed against F/L events. The Karatsu guide documents venue-specific wind patterns, but its historical figures do not establish a current nationwide effect. This batch proposes better temporal and directional representation of weather; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: A for documented observation/record-linkage capability; B for venue-specific descriptive guidance; C for incremental predictive and betting value.
- Status: research only; not adopted.


## Batch 087 — Separate motor baseline, maintenance episode, and racer–motor compatibility

### 1. Why a motor's accumulated win rate is not a clean measure of its current capability
- A peer-reviewed study of Japanese speedboat racing notes that motor performance differences emerge through maintenance and deterioration, that motors are randomly assigned to racers, and that lane position is also a major determinant of outcomes. This makes the setting useful for separating equipment contribution from racer and lane effects, while still requiring careful adjustment for selection and race context.
- A motor's historical results combine its underlying mechanical capability with the skill and style of previous riders, course assignments, opponents, weather, and the condition of the unit at each point in its service life.
- Maintenance and parts replacement can change the motor's behavior. Official Miyajima race materials describe different purposes for parts changes, including restoring worn components and altering acceleration/straight-line characteristics. A parts-change record is therefore an event in the motor's history, not a universal positive or negative score.
- Compatibility may matter: a setup that worked well for one racer does not automatically transfer unchanged to another racer. Treat compatibility as a hypothesis to estimate from repeated evidence, not as a narrative explanation after one good result.

### 2. Candidate data model
- Maintain a motor identity timeline: venue, motor number, installation/rotation dates, service age, meeting/race exposure, and any verified maintenance or parts-change event with its publication timestamp.
- Represent motor state as time-varying. Distinguish a slowly changing baseline (wear/service-age trend) from discrete maintenance events and short-term observed performance after the event.
- Record the exact part category and quantity when available. Do not collapse all replacements into a single “motor improved” flag; different parts can target different mechanical symptoms or performance characteristics.
- Estimate racer, motor, course/lane, venue, and opponent contributions jointly with hierarchical partial pooling. Add a racer-by-motor interaction only when repeated pairings or sufficiently informative transfer observations support it.
- Use motor performance observed under multiple racers as a useful transfer check. If a motor's apparent strength disappears after a rider change, lower confidence in a stable motor-only explanation; if it persists across riders and contexts, that supports (but does not prove) a transferable motor component.
- Keep pre-race evidence separate from post-race evidence. A post-race maintenance report or later exhibition must never leak into a prediction made before it was known.

### 3. Validation protocol
- Reconstruct the motor's state as known at each historical prediction cutoff, including service age and only parts changes published by that time.
- Compare a simple motor win-rate baseline against: context-adjusted motor effects; time-varying motor state; maintenance-event features; and a cautiously regularized racer–motor interaction.
- Use chronological holdouts and test across motor rotations / racer changes. Avoid random row splits that allow the same motor-meeting or racer-motor pairing to leak across train and test.
- Evaluate calibration and ranking for top-1/top-2/top-3 outcomes, then the fixed six-ticket hit rate and ROI. Report sample counts, uncertainty, motor turnover, and missing maintenance records.
- Run ablations to determine whether parts-change history adds value beyond current exhibition measurements, motor results, racer form, course, and weather. Do not double-count the same mechanical signal through both maintenance labels and post-change performance.
- Require replication across multiple motor cycles and venues before considering any motor-specific rule. A single high-performing motor or a single successful repair is not sufficient.

### Batch 087 validation warning
The peer-reviewed Japanese speedboat-racing study supports the importance of motor differences and the need to account for lane and racer context. Official venue materials document that parts changes have different mechanical purposes. These sources motivate a time-varying, context-adjusted motor model; they do not establish that a particular replacement improves performance or that racer–motor compatibility can be reliably inferred from sparse data. No hit-rate/ROI gain is claimed and no production change is authorized.

- Evidence grade: B for motor/racer/lane confounding and maintenance relevance; B for official descriptions of parts-change purposes; C for predictive value of the proposed decomposition and compatibility term.
- Status: research only; not adopted.


## Batch 088 — Forecast actual entry as a probabilistic intermediate state, not a fixed lane assumption

### 1. Evidence and motivation
- A large observational analysis published in October 2026 examined 134,391 non-fixed-entry races and reported that exhibition entry and actual entry are not identical: among races with frame-order exhibition entry, 7.4% later changed; where exhibition entry was already disrupted, 83.5% remained disrupted. For boats that moved during exhibition, 71.3% took the same course in the actual race. These are descriptive rates from the source's dataset, not universal constants.
- A separate aggregation of 175,664 races reported that boat 1's first-place rate differed substantially depending on whether it actually entered course 1. This comparison is conditional on the realized entry and must not be used as if the actual course were known in the morning.
- A 2026 analysis of 138,170 races also reported that exhibition entry changes were associated with a lower boat-1 escape rate, while explicitly warning that exhibition patterns do not perfectly persist into the race and that its findings do not establish betting profit.
- These findings reinforce the domain distinction: boat number (枠番), exhibition entry, and actual start course are three different variables. Course-specific ability and race-flow logic should be applied to the course distribution, not mechanically to the boat number.

### 2. Candidate modelling design
- Build a two-stage or joint model:
  1. Before exhibition: estimate each boat's probability of taking each course using prior entry history, racer-specific pre-positioning tendency, venue, race type, lineup and fixed-entry status.
  2. After exhibition: update that distribution using the observed exhibition order, while retaining a nonzero probability of a late change.
- Represent entry as a valid six-boat permutation (or the official reduced lineup when fewer than six boats start); never predict each boat's course independently in a way that assigns two boats to the same course.
- Store three separate snapshots: scheduled frame number, observed exhibition course, and realized actual course. Preserve the timestamp at which each became available.
- Estimate transition probabilities from exhibition order to actual order by venue, racer, boat number, degree/type of movement, time gap to start, fixed-entry status and relevant race conditions. Use partial pooling for sparse combinations.
- Model a racer's pre-positioning tendency from historical starts in outer frames, but shrink estimates toward the appropriate population/venue baseline and expose sample size. Do not treat one historical 前付け as a stable personal trait.
- Once the entry distribution is updated, propagate it through the full race model: course-specific racer performance, start timing, attack lanes, first-turn geometry, and all six finishing-order probabilities. Do not merely change the label on the same precomputed prediction.
- Keep a “morning” forecast and a “post-exhibition” forecast as separate point-in-time outputs. Record the probability movement and the reason for each update; do not overwrite the earlier forecast.
- If the exhibition is frame order, retain a small but empirically estimated late-change risk. If exhibition entry is disrupted, do not assume it will certainly persist; estimate the transition probability from historical cases.
- Avoid double-counting: if course assignment already changes the course-specific racer prior, do not add the same entry movement again as an independent “front-position bonus.”

### 3. Validation protocol
- Reconstruct the exact information available at morning and exhibition cutoffs, including publication/retrieval timestamps.
- Evaluate entry prediction itself first: exact six-boat permutation accuracy, per-boat course log loss/Brier score, and calibration of late-change probabilities. Report results separately for frame-order and disrupted exhibition cases.
- Compare baselines: always frame order; racer-history-only; exhibition-order-only; and the combined venue/racer/lineup transition model.
- Then evaluate downstream race probabilities and the fixed six-ticket decision: top-1/top-2/top-3 calibration, exact-order quality, hit rate, ROI and ticket churn. Compare on identical settled races and identical information cutoffs.
- Stratify by venue, fixed-entry status, outer-boat pre-positioning, exhibition movement type, and time between exhibition and start. Cluster uncertainty by race day or meeting.
- Use chronological holdouts and report the number of actual-entry changes, missing entry records and excluded accident/withdrawal cases. Do not infer causality from raw win-rate differences conditional on actual course.
- Keep entry-model accuracy and betting performance separate: better course prediction does not automatically imply better trifecta tickets or positive return.

### Batch 088 validation warning
The cited large observational analyses show that exhibition entry is informative but imperfect and that actual course assignment can materially change the interpretation of racer/course statistics. The reported rates are source- and period-specific, observational, and not yet independently reproduced in this project. The proposed probabilistic transition model is a research hypothesis; no six-ticket hit-rate or ROI improvement is demonstrated. No production change is authorized.

- Evidence grade: B for descriptive exhibition-to-actual-entry transition patterns; B for the relevance of actual course assignment; C for incremental forecast and betting value.
- Status: research only; not adopted.


## Batch 089 — Model first-turn interaction as a coupled six-boat state, not six independent strengths

### 1. Evidence and motivation
- Japanese boat-racing descriptions emphasize that the first-turn leader can gain a persistent inside-path advantage, while following boats may be impeded by the leader's wake; common winning paths include escape, sashi, makuri, and makuri-zashi. This supports treating the first mark as a transition where one boat's action changes the opportunities available to others, rather than as six independent finish probabilities.
- A Japanese machine-learning study on boat-race finishing-order prediction reports that racer ability is influential but other explanatory variables also matter, supporting a multi-factor rather than single-rating approach.
- Research on sailing starts describes boats' pre-start decisions as coupled and co-adaptive, with trajectories responding to one another and to task/environment constraints. This is adjacent-sport evidence for interaction modelling, not direct proof of a specific boat-race coefficient.
- A public technical explanation of a Japanese boat-race prediction model describes representing within-race dependence with a six-dimensional joint distribution. This is a modelling example, not independent validation of betting performance.

### 2. Candidate modelling design
- Represent each boat's latent pre-race capability separately from the race-level interaction state. The first is a prior; the second describes how likely actions and positions alter the opportunities of the other five boats.
- Build explicit first-mark scenarios: inner boat holds/escapes; adjacent boat makes a sashi attempt; outer boat attacks by makuri; an outer attack creates a makuri-zashi opening; the attack stalls and changes the second-place contest; and a leader error or overrun allows a later pass.
- For each scenario, model a coherent joint distribution over all six boats' first-turn positions and subsequent finishing orders. Ensure each position is occupied once; do not multiply six independent marginal probabilities and assume they form a valid exact-order probability.
- Encode interference and opportunity transfer: an outside attack may reduce the inside boat's winning chance while increasing the chance of a nearby inside follower; a failed attack may also leave the attacker exposed. These effects should be learned from data, not imposed as fixed tactical truths.
- Condition scenario probabilities on actual-entry distribution, relative start timing/slit shape, course-specific racer tendencies, exhibition and motor evidence, venue geometry, wind/wave state, and opponent composition.
- Distinguish observed first-turn position from inferred maneuver intent. If video labels are used, store the visible event separately from the analyst's interpretation and retain an uncertainty/annotation-quality field.
- Keep first-turn state and final result separate. A boat that reaches the first turn ahead can still lose later; model later-turn passes, incidents, and wake/traffic effects as additional transitions rather than equating first-turn lead with victory.
- Maintain a fallback baseline without interaction terms so the incremental contribution of scenario coupling can be measured.

### 3. Validation protocol
- Create a timestamp-safe dataset with actual entry, start/slit observations, first-turn order/positions, winning maneuver where reliably coded, and final six-boat order.
- First validate first-turn state prediction: per-boat position probabilities, exact first-turn order, and calibration by venue and entry configuration.
- Then validate final-order probabilities and fixed six-ticket performance on the same chronological holdout races. Compare independent-strength, pairwise-interaction, and full scenario/joint-state models.
- Evaluate log loss/Brier score for marginal position outcomes and proper joint scoring/ranking metrics for exact orders; assess whether probability mass over all valid permutations sums to one.
- Use scenario-specific confusion matrices to identify whether errors arise from mispredicting the attack, the response by neighboring boats, or later-race transitions.
- Perform ablations for actual entry, start/slit, motor/exhibition, weather, and opponent composition. Check that a single observed maneuver is not used as both a feature and a target label.
- Report hit rate, ROI, uncertainty intervals, and sample sizes separately from first-turn prediction accuracy. Use meeting/day-clustered uncertainty and an untouched chronological holdout.

### Batch 089 validation warning
The sources support the racing-mechanics rationale for interaction and provide modelling precedents, but they do not establish that the proposed scenario model improves trifecta predictions. Some sources are descriptive or adjacent-sport, and the public technical explanation is not independent peer-reviewed validation. The model is a research candidate only; no hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: B for the qualitative first-turn and wake/position interaction mechanics; B/C for multi-factor boat-race prediction precedent; C for the proposed joint scenario model's incremental betting value.
- Status: research only; not adopted.


## Batch 090 — Model start execution as a distribution with consistency and F/L risk, not only average ST

### 1. Evidence and motivation
- The official BOAT RACE glossary defines ST as the deviation from the zero-second start reference, recorded to hundredths of a second. Official guidance also treats average ST and F/L records as distinct useful data points; a single mean therefore does not describe the whole start profile.
- The official Toda guide explains the flying-start procedure and notes that exhibition start timing is not itself a penalty event, while an actual F/L start removes the boat from the race and refunds bets on that boat. This makes the tail risk operationally different from ordinary slower starts.
- Boat Race Biyori's official channel describes a feature comparing exhibition ST with actual ST, explicitly identifying that racers can differ in how closely their actual start matches the exhibition. This is a practical reason to measure exhibition-to-race deviation rather than treating exhibition ST as the actual start.
- Recent practitioner analyses suggest that recent F events may be followed by more cautious starts, but these are observational/commentary sources and may be confounded by sanction status, series timing, venue and conditions. Treat any post-F adjustment as an unverified hypothesis, not a fixed psychological penalty.

### 2. Candidate modelling design
- For each racer, estimate a conditional start-time distribution rather than only the average: mean/median, dispersion, quantiles, skew/tails and probability of very early or late execution.
- Separate stable baseline start ability from context-specific execution: actual entry course, venue, series day, water/weather, opponent composition, exhibition timing and time since last race.
- Estimate start reproducibility using historical exhibition-ST-to-actual-ST residuals. Track bias, absolute error, dispersion and calibration by racer and context; shrink racer estimates when the sample is small.
- Model F and L as competing tail/incident outcomes, not merely as extreme numeric ST observations. For prediction, retain probability of valid start and conditional finish-order probabilities given a valid start; reflect the refund/void rule correctly in ticket evaluation.
- Track recent F/L events with exact date, series, sanction/absence status and elapsed races/days. Test whether post-F start distribution changes after controlling for these variables; do not infer fear, confidence or intent from the record alone.
- Use exhibition ST as a noisy pre-race signal. Calibrate the mapping from exhibition to actual ST by racer, venue, course and conditions; never substitute the exhibition value directly for actual ST.
- Model relative slit shape jointly across all six boats: the same individual ST can have different tactical meaning depending on the other five boats' timing and actual entry. Preserve valid joint start configurations and their uncertainty.
- Keep separate outputs for expected start advantage, start-time uncertainty and F/L risk. A racer may have a fast mean but poor reproducibility or a heavier early-start tail.

### 3. Validation protocol
- Build point-in-time snapshots containing prior ST distribution, F/L history, exhibition ST, actual ST, actual entry, conditions and publication timestamps. Ensure no future starts leak into a prediction.
- Compare a mean-ST baseline with distributional models, exhibition-to-actual calibration, context interactions and joint-slit modelling.
- Evaluate ST distribution forecasts using proper scoring rules and calibration plots; separately evaluate F/L probability, exhibition-to-actual error and relative-slit ordering.
- Stratify by racer sample size, course, venue, series day, time since last start and F/L recency. Use partial pooling and report uncertainty for low-volume racers.
- Evaluate downstream top-1/top-2/top-3 probabilities and the fixed six-ticket hit rate/ROI on identical settled races. Score void/refund cases according to official settlement rules and report them separately.
- Run ablations to measure whether start dispersion, reproducibility and F/L tail risk add value beyond mean ST, racer ability, motor, exhibition and entry features. Require chronological holdouts and meeting/day-clustered uncertainty.
- For any post-F effect, use matched or adjusted comparisons and pre-register the window definition; test sensitivity to sanction/series timing. Do not convert a descriptive association into a psychological causal claim.

### Batch 090 validation warning
Official sources establish the ST definition, flying-start rules and the distinction between exhibition and actual start. The practitioner material motivates reproducibility and post-F hypotheses but does not prove a causal post-F slowdown. This batch proposes a distributional start model; it does not demonstrate improved six-ticket hit rate or ROI and does not authorize production adoption.

- Evidence grade: A for official ST/F/L definitions and race rules; B for exhibition-to-actual ST as a measurable discrepancy; C for post-F behavioral effects and incremental betting value.
- Status: research only; not adopted.


## Batch 091 — Separate tactical-pattern effects from race-card composition and multiple-testing noise

### 1. Evidence and motivation
- A recent Japanese boat-racing data analysis compared tide conditions and winning tactics across many venue/course combinations. It showed that a raw difference in escape rates at one venue could reverse after controlling for race number, illustrating how race-card composition and scheduling can confound apparent environmental effects.
- The same analysis examined 225 combinations and found that several nominally significant results did not survive adjustment for multiple comparisons; only one remained after correction. This is a concrete warning against searching many venue × course × tactic × condition cells and selecting the most striking result.
- A public boat-race database documents that official daily results include finish order, winning maneuver, start timing, exhibition time, payouts, popularity and weather; program data include racer grade, venue/national rates, motor/boat rates and current-meeting results. It also documents the historical span and update timing. This makes a reproducible, timestamped adjustment dataset feasible, while reminding us to check the source's definitions and coverage.
- Tactical labels such as escape, sashi, makuri and makuri-zashi describe the observed winning path; their frequency is not automatically an intrinsic racer tendency or a causal effect of wind, tide, venue or course.

### 2. Candidate modelling design
- For every tactical-rate comparison, define the estimand first: descriptive frequency, adjusted association, out-of-sample prediction, or causal effect. Do not use these interchangeably.
- Record the full race-card context: actual entry, race number, class/grade, racer strength and recent form, motor/boat context, venue, weather/water, series day and field composition.
- Compare crude rates with stratified and adjusted estimates. Use race number and opponent/field strength as important controls when estimating venue-condition or tactic associations; include actual entry rather than assuming frame number.
- Use hierarchical models with partial pooling for venue × course × tactic cells. Display denominator and uncertainty next to every rate; suppress or shrink tiny-sample cells rather than ranking them as reliable racer traits.
- Pre-register a limited set of primary hypotheses. Treat exploratory scans across many venue/course/weather/tactic combinations as hypothesis generation only.
- Correct for multiple comparisons (e.g. false-discovery-rate or family-wise procedures appropriate to the analysis) and report both raw and adjusted results. Keep a record of the full number of tests attempted, including discarded variants.
- Avoid post-hoc story building: if a pattern is discovered after inspecting results, test it on a later chronological period or a separate venue set before using it in a prediction feature.
- Preserve the difference between tactical outcome and tactical opportunity. A racer may use a maneuver more often because their entry/course and opponent configuration offer more opportunities, not because the racer has a stable preference or superior execution.

### 3. Validation protocol
- Reconstruct a point-in-time analysis table from official result and program files; retain source, retrieval time, publication time, definitions, exclusions and update vintage.
- For each candidate factor, compare unadjusted, race-number-adjusted, field-strength-adjusted and fully context-adjusted estimates. Check whether direction and magnitude remain stable.
- Use chronological holdouts for predictive claims and separate venue holdouts for portability. Avoid random splits that leak repeated racers, motors or meeting context.
- Evaluate both calibration/discrimination and the project's fixed six-ticket hit rate/ROI. A statistically detectable change in tactic frequency is not enough to establish useful exact-order prediction.
- Report effective sample size, confidence/credible intervals, missingness, number of comparisons and multiplicity-adjusted evidence. Cluster uncertainty by race day/meeting where appropriate.
- Require independent replication of venue-specific effects and test whether the effect survives adjustment for race number, actual entry and competitor strength before considering any feature adoption.

### Batch 091 validation warning
The tide/tactic analysis provides a direct example of a raw venue-condition association changing after race-number control and of multiple-comparison correction eliminating most apparent findings. The public database description documents useful official data fields and provenance, but is a third-party aggregation and its calculations should be independently reproduced from official files. This batch adds an anti-confounding and anti-selection-bias protocol; it does not demonstrate a new predictive edge or improved hit rate/ROI. No production change is authorized.

- Evidence grade: B for the concrete confounding/multiple-testing example; B for documented data-field availability; C for incremental predictive value of any adjusted tactic feature.
- Status: research only; not adopted.


## Batch 092 — Calibrate the complete finishing-order distribution, not just rank scores

### 1. Evidence and motivation
- Official BOAT RACE guidance distinguishes racer winning level, top-two/top-three probabilities, average start timing, F/L records and motor/boat information. This supports treating the output as multiple probability tasks rather than one opaque strength score.
- The official rules describe a six-boat race and the refund treatment for a boat scratched after F/L. Valid finish-order probabilities therefore need to respect the race's mutually exclusive and without-replacement structure, while settlement must separately handle non-standard/void outcomes.
- A public Japanese boat-race modelling explanation illustrates the Plackett–Luce construction: choose first from all boats, second from the remaining boats, and third from the remaining four. It correctly highlights that separately trained first/second/third classifiers can assign one boat to multiple positions or produce inconsistent probabilities unless constrained. This is a modelling precedent, not independent proof that Plackett–Luce is the best model for boat racing.
- A current public all-venue prediction/data site exposes racer win rates, average ST, course records, motor performance and wind/wave context, and explicitly cautions that its predictions do not guarantee outcomes. It is a useful comparison source, not ground truth for calibration.

### 2. Candidate modelling design
- Store a coherent probability distribution over valid six-boat finishing permutations (or valid reduced/void states when race rules require it). The top-three trifecta space has 6×5×4 = 120 valid ordered outcomes in a normal six-boat finish.
- Derive marginal probabilities from the same joint distribution: per-boat win, top-two, top-three, and ordered pair/triple probabilities. Ensure sums and exclusivity constraints hold automatically.
- Compare Plackett–Luce / sequential choice, pairwise ranking, gradient-boosted rankers with calibrated reranking, and scenario-conditioned joint models. Do not assume a single family is universally correct; allow context-dependent interactions if validated.
- Calibrate probability outputs on chronological out-of-fold predictions only. Candidate methods include temperature or isotonic calibration for suitable marginal tasks and a joint-distribution calibration/reranking procedure for the 120 trifecta outcomes. Preserve valid permutation constraints after calibration.
- Keep three different notions separate: raw model score, calibrated event probability, and betting decision value. A high score or rank is not itself a win probability; expected return also depends on the available price and settlement rules.
- Evaluate calibration at multiple levels: per-boat win/top-two/top-three, exact first-second pair, exact trifecta, and probability mass assigned to the selected six tickets. A model can be calibrated for top-three membership but poorly calibrated for exact order.
- Keep a market/odds benchmark as a separate comparator and preserve the odds timestamp. Do not use closing odds to claim a pre-exhibition forecast had that information.
- For F/L, withdrawals, dead heats or other non-standard outcomes, model the valid outcome/settlement state explicitly. Do not force every result into an ordinary six-boat permutation or mark refunded tickets as losses.

### 3. Validation protocol
- Generate out-of-fold, point-in-time predictions and verify that all 120 normal trifecta probabilities are nonnegative and sum to one; verify marginal consistency and no duplicate boat within an order.
- Report multiclass log loss, ranked probability score where appropriate, Brier score for marginal events, calibration slope/intercept, reliability diagrams and top-k calibration. Avoid accuracy-only evaluation.
- Compare raw vs calibrated versions on identical chronological folds. Fit calibration only on training/validation folds, never on the final untouched test period.
- Evaluate six-ticket hit rate and ROI using the actual fixed 3-main + 3-backup decision rule, including stake, odds snapshot, refund/void and payout settlement. Report this separately from probability calibration.
- Compare against simple baselines (course/racer historical rates, rank-only model, market odds) and current production predictions. Use paired race-level comparisons and meeting/day-clustered uncertainty.
- Audit calibration drift by venue, course, racer sample size, race class, weather, entry pattern and probability band. Use partial pooling or coarser bins where sample counts are small.
- Keep a final untouched chronological holdout; require enough settled dates and complete result joins before any adoption decision. Record exact input and prediction hashes so calibration comparisons are reproducible.

### Batch 092 validation warning
The official sources establish the six-boat structure, relevant race-card information and F/L settlement rules. The Plackett–Luce explanation is a public modelling example, not peer-reviewed evidence that it is optimal for this domain. The all-venue prediction site is an external benchmark only. This batch adds a coherent-probability and calibration research protocol; it does not demonstrate improved hit rate/ROI and does not authorize production adoption.

- Evidence grade: A for official race structure and settlement guidance; B for the need for coherent ranking probabilities; C for the best model family and incremental betting value.
- Status: research only; not adopted.


## Batch 093 — Monitor live model degradation and distinguish drift types before retraining

### 1. Evidence and motivation
- A 2022 review of performance-aware concept-drift detectors describes how changes in real-world data-generating processes can degrade deployed predictive models. It distinguishes drift in input distributions from changes in the relationship between inputs and outcomes, and surveys detectors based on observed prediction errors.
- A 2025 resampling/performance-estimation chapter describes concept drift as potentially abrupt, gradual, or recurring. It discusses chronological out-of-sample validation and prequential evaluation, and cautions that ordinary random cross-validation can bias performance estimates under temporal change.
- A long-run Boat Race forecasting study (Oxford–Cambridge rowing, not Japanese motorboat racing) repeatedly generated pre-event forecasts using only information available at each historical cutoff and compared models with multiple out-of-sample loss functions. This is a useful forecasting-evaluation precedent, but its event and binary outcome differ substantially from six-boat Japanese racing.
- The key operational distinction is between a model becoming wrong because the race population/conditions changed, the feature distribution changed, data quality changed, or the mapping from features to outcomes changed. These require different responses; automatic retraining after any alert can amplify noise.

### 2. Candidate monitoring design
- Maintain a rolling, strictly chronological stream of frozen predictions, feature snapshots, model version, prediction cutoff, eventual result, and settlement status. Never overwrite the forecast that was actually issued.
- Monitor four layers separately:
  1. Data integrity: missingness, delayed fields, schema changes, impossible values, source outages and timestamp shifts.
  2. Covariate drift: changes in venue/course/racer mix, weather, motor population, entry patterns and feature distributions.
  3. Probability quality: rolling log loss/Brier score, calibration slope/intercept, reliability by probability band, and top-k calibration once results settle.
  4. Decision quality: fixed six-ticket hit rate, ROI, payout distribution, ticket churn and performance against unchanged baselines.
- Use both short and long windows. Short windows react quickly but are noisy; long windows are stable but slow. Display sample counts and uncertainty alongside every alert.
- Use risk-adjusted sequential monitoring: compare observed loss to a predeclared baseline with race-day/meeting clustering; use control charts, sequential tests or drift detectors only after calibrating their false-alarm rate on historical replay.
- Separate covariate shift from conditional/performance drift. A venue or racer mix change may alter aggregate hit rate even if within-stratum skill is stable; stratified and reweighted diagnostics help distinguish composition changes from genuine degradation.
- Define graded actions in advance: data-quality alert → freeze interpretation; covariate shift alert → inspect coverage and subgroup mix; calibration alert → evaluate recalibration on a validation window; sustained out-of-sample degradation → run challenger/retraining experiments. Alerts alone never authorize production replacement.
- Keep a champion model and shadow challengers. Run challengers on the same point-in-time inputs and compare paired forecasts and the same six-ticket decision rule. Preserve rollback capability and model/version lineage.
- Avoid repeatedly tuning thresholds against the same recent window. Use predeclared thresholds, an untouched evaluation period, and a documented cooldown / minimum evidence rule to prevent oscillation between versions.

### 3. Validation protocol
- Replay the monitoring system over historical chronological data with synthetic abrupt, gradual and recurring shifts, plus realistic source outages and missingness. Measure detection delay, false-alarm rate and missed-drift rate.
- Compare rolling windows, exponentially weighted summaries and sequential detectors under identical replay conditions.
- Evaluate drift alerts against both proper probability losses and six-ticket decision outcomes; do not trigger on ROI alone because payouts are highly variable.
- Stratify by venue, course, class, racer sample size, entry type and weather to detect composition effects. Reweight to a fixed reference mix as a diagnostic, not as a substitute for real-world performance.
- Require minimum settled sample counts and multiple independent race days before a performance alert can trigger a challenger experiment. Report confidence intervals and effective sample sizes.
- Test the full response policy: alert, diagnosis, recalibration/challenger, blind comparison, adoption decision and rollback. Measure whether the policy improves future out-of-sample quality versus no intervention.
- Keep all thresholds and intervention rules fixed before the final chronological test; record the model, data and monitoring-code hashes for reproducibility.

### Batch 093 validation warning
The sources support the general need to monitor distribution change and prediction degradation and to use time-ordered evaluation. The Oxford–Cambridge Boat Race study is an adjacent event, not evidence about Japanese motorboat prediction. The proposed monitoring policy is an engineering/research framework; no project-specific degradation detector has yet been replay-tested, and no hit-rate/ROI improvement is claimed. No production change or automatic retraining is authorized.

- Evidence grade: A/B for general concept-drift and temporal-evaluation principles; C for transfer to this six-ticket Japanese boat-race pipeline until tested on its own data.
- Status: research only; not adopted.


## Batch 094 — Detect forecast failure through sequential residuals, not feature drift alone

### 1. Evidence and motivation
- A 2025 Journal of Time Series Analysis paper, “Online Detection of Forecast Model Inadequacies Using Forecast Errors,” proposes sequential change-point monitoring on forecast errors. Its motivation is important for complex models: directly diagnosing every internal feature/process change can be difficult, while the forecast errors reveal whether the deployed model has become systematically inadequate.
- The paper distinguishes changes in forecast-error mean (which can indicate bias) from changes in forecast-error variance (which can damage uncertainty calibration even when average predictions remain unbiased). This distinction is useful for a race model: systematic probability over/underprediction and suddenly wider outcome uncertainty are different failure modes.
- Sequential time-series literature also studies change detection in parameters and volatility, including CUSUM-type procedures. These methods make an alert/detection-delay/false-alarm trade-off; no detector should be assumed to be reliable without replay calibration.
- This complements Batch 093: input-distribution drift can occur without predictive damage, and predictive damage can occur without a dramatic visible shift in raw features. Monitoring realized forecast errors gives a direct outcome-facing check once races settle.

### 2. Candidate monitoring design
- Freeze each pre-race forecast and its information cutoff. After the official result is available, compute residuals against the forecast that was actually issued; never recompute old forecasts using later data.
- For probability forecasts, monitor more than a simple winner residual:
  - multiclass log loss for the realized finishing order;
  - Brier residuals for win/top-two/top-three events;
  - calibration residuals by predeclared probability bands;
  - probability assigned to the realized exact trifecta;
  - separate decision outcomes for the fixed six-ticket portfolio.
- Monitor at least two distinct residual properties:
  - **bias/mean shift:** persistent overconfidence or underconfidence, such as predicted probabilities systematically exceeding observed frequencies;
  - **dispersion/variance shift:** forecast errors becoming more variable, indicating weaker reliability or under-dispersed uncertainty.
- Use a sequential detector (e.g. CUSUM or a score-based detector) on a predeclared scalar diagnostic, and retain a separate multivariate or stratified dashboard for diagnosis. Do not run many uncorrected detectors and select whichever happens to alarm.
- Account for the fact that races on the same meeting/day share conditions and are not necessarily independent. Use meeting/day-level aggregation or calibrated cluster-aware thresholds rather than treating every race as an independent observation.
- Keep feature drift, forecast-error drift, and payout/ROI movement as separate alert channels. ROI can swing sharply because of rare payouts; it should not be the sole alarm statistic.
- Use a two-stage response: an alert opens a diagnosis window; only sustained, replicated deterioration triggers a challenger experiment. A detector alert never automatically retrains or replaces the champion model.
- Preserve a predeclared baseline period and a frozen evaluation window. Repeatedly redefining the baseline after every alert can conceal persistent deterioration.

### 3. Validation protocol
- Replay historical frozen forecasts in chronological order and compute each residual only after the corresponding result was available.
- Inject controlled failure modes: probability bias, increased forecast variance, venue-specific degradation, sudden racer-population change, missing/late inputs, and payout-only shocks. Verify which alerts respond to each failure mode.
- Measure false-alarm rate, detection delay, missed-change rate and alert duration, not merely whether the detector eventually fires.
- Compare residual mean/variance monitoring, CUSUM/score detectors, rolling proper-score thresholds and feature-drift alerts under identical replay conditions.
- Calibrate thresholds using race-day/meeting block resampling or other dependence-aware procedures; report uncertainty and the effective number of independent clusters.
- Validate that alerts predict future degradation on a later untouched chronological period. Do not tune detector thresholds on the same window used to claim success.
- Keep probability quality and six-ticket decision quality separate: a residual alarm may identify calibration failure even if hit rate is unchanged, while ROI movement may occur without probability-model deterioration.
- Require sufficient settled dates and complete result joins before triggering challenger work. Document missing outcomes, void/refund handling, model version, prediction hash and detector version.

### Batch 094 validation warning
The 2025 forecasting-monitoring paper directly supports sequential monitoring of forecast errors and the distinction between bias and variance changes. General change-point research supports sequential detectors but also implies a false-alarm/detection-delay trade-off. These are methodological sources, not evidence that a particular detector improves Japanese boat-race predictions. The project has not yet replay-tested this design; no hit-rate/ROI improvement is claimed and no automatic production change is authorized.

- Evidence grade: A/B for forecast-error-based sequential monitoring as a general method; C for transfer and operating thresholds in this six-ticket boat-race pipeline.
- Status: research only; not adopted.


## Batch 095 — Separate ordinary race outcomes from incident-driven outcomes with competing-risk states

### 1. Evidence and motivation
- BOAT RACE's official glossary defines racer accident rate as accident points accumulated during the class-review period divided by starts; it is a historical administrative indicator, not a direct probability that a particular incident will occur in the next race. It should not be treated as a standalone forecast of a race accident.
- Competing-risk methods are designed for settings where distinct event types can prevent or alter the event of primary interest. A 2024 Annual Review explains cause-specific hazards, cumulative incidence and subdistribution hazards, and emphasizes that the correct quantity depends on the research question.
- Sports time-to-event methodology explicitly discusses time-varying outcomes, competing injury types, and recurrent events. It also warns that sparse event counts can bias estimates; the cited paper gives a practical minimum-events-per-transition caution, so rare race incidents must not be modeled with many unconstrained parameters.
- Multistate models extend competing-risk models by representing intermediate states and transitions. This offers a useful conceptual structure for race records: ordinary running, a recorded incident/abnormal event, and the eventual official disposition are not interchangeable observations.

### 2. Candidate race-model design
- Define event labels only from verifiable official result/incident records. Keep separate categories where data quality permits: ordinary completed race, false start/late start penalties, disqualification, withdrawal/non-start, and in-race abnormal events such as capsize/contact/mechanical trouble. Do not infer an incident from a low finishing position alone.
- Use a two-layer outcome representation:
  1. probability of an ordinary completed race versus a documented abnormal/penalty pathway;
  2. conditional finishing-order distribution given the pathway that actually occurred.
- Where timestamps or intermediate race states are unavailable, do not invent an event sequence. Use a simpler competing-outcome classification at race level rather than pretending to know the exact transition time.
- Treat official accident rate as a historical exposure-normalized descriptor. Test whether it adds incremental out-of-sample value after accounting for starts, recent form, F/L history and other legitimate pre-race information. Check leakage: only information available before the target race may be used.
- Distinguish racer-level exposure from race-level exposure. A racer may have a higher historical incident count simply because they have more starts; use exposure-aware rates and uncertainty intervals rather than raw counts.
- Do not collapse all abnormal outcomes into one generic “bad result” label. Different event types have different mechanisms and different implications for the other five boats' finishing positions.
- Do not overstate causal interpretation: an association between a racer attribute and an incident label does not establish that the attribute caused the incident.
- Keep the main ordinary-race probability model and the incident/abnormal-outcome model independently calibrated. Combine them only through a clearly defined joint probability calculation; do not simply add an arbitrary incident-risk bonus to a ticket score.
- For the six-ticket output, compare expected portfolio performance both with and without the incident component. If the incident branch is too uncertain or too rare to estimate reliably, retain it as a monitoring/uncertainty flag rather than forcing a ticket change.

### 3. Validation protocol
- Audit official outcome coding first: estimate label completeness, agreement between result records and incident notices, and rates of unknown/ambiguous classification. Keep unknown separate from “no incident”.
- Use chronological and meeting-blocked validation. Prevent the same incident, meeting context, or post-race notice from leaking into pre-race features.
- Report per-event counts and uncertainty intervals. If an event type has too few examples, pool categories only when their definitions are substantively compatible; otherwise use a simple prior or leave that branch unmodeled.
- Evaluate event-probability calibration and discrimination separately from conditional finishing-order quality. Also evaluate the joint probability of the final official outcome.
- Compare a baseline model without incident states against the competing-risk/multistate challenger using proper scoring rules, class-wise recall/precision, calibration, and the fixed six-ticket hit-rate/ROI simulation.
- Use meeting/day cluster-aware uncertainty estimates because races within the same event context may be dependent.
- Stress-test missing incident reports, changing classification rules, refunds/voids, and rare-event imbalance. Never count an unobserved or unjoined result as a clean ordinary race.
- Require a later untouched time window and sufficient event counts before considering any effect usable. Report whether apparent gains come from better event classification, better ordinary finishing-order prediction, or merely a few high-payout outliers.

### Batch 095 validation warning
The official BOAT RACE glossary establishes what the published accident-rate statistic means; it does not establish that it predicts the next race's incident or finishing order. Competing-risk and multistate methods are supported by general statistical and sports-methodology literature, but their value for Japanese motorboat race forecasting remains untested. Rare-event scarcity, incomplete incident labels and dependence between races are major risks. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for the statistical framework and official accident-rate definition; C for race-specific predictive utility until independently validated.
- Status: research only; not adopted.


## Batch 096 — Gate cross-venue knowledge transfer by demonstrated similarity and negative-transfer tests

### 1. Evidence and motivation
- Domain adaptation research studies the case where a model trained in one distribution is applied to a related but different target distribution. A central risk is negative transfer: adding source-domain data can make target-domain performance worse when the domains are not sufficiently related.
- A 2022 *Pattern Recognition* paper on hierarchical domain adaptation reports that transferring broad, holistic representations can be less reliable than preserving local patterns; its experiments concern image classification/action recognition, not racing. The transferable lesson is methodological: retain domain-specific structure rather than forcing all venues into one identical representation.
- A survey of unsupervised domain adaptation for time-series sensor data describes single-source/multi-source and multi-target settings, and explicitly notes that multi-source transfer can suffer negative adaptation when some source domains do not help the target.
- Hierarchical Bayesian domain adaptation offers a complementary principle: domain-specific parameters can be linked through a shared prior, encouraging similarity while allowing evidence-supported venue differences. This is a statistical design option, not proof that a particular hierarchy will improve race forecasts.

### 2. Candidate design for 24 venues
- Treat each venue as a target domain, but do not assume all other 23 venues are equally useful training sources.
- Start with a common baseline trained on pooled data, then compare:
  1. venue-only model;
  2. pooled all-venue model;
  3. hierarchical/shared model with venue-specific deviations;
  4. similarity-weighted multi-source model that excludes or downweights demonstrably dissimilar venues.
- Estimate source-target similarity using only pre-race and stable structural information available at prediction time: venue geometry/course characteristics, documented water/track conditions where consistently recorded, and feature/outcome distribution summaries computed strictly on past data. Do not use target-period results to select source venues.
- Separate stable venue identity effects from transient meeting conditions. A venue should not be declared similar merely because a short recent sample happens to produce similar outcomes.
- Keep shared effects for genuinely common mechanisms, while allowing venue-specific intercepts, slopes or calibration layers where enough observations support them. Shrink sparse venue estimates toward the shared distribution instead of fitting unstable independent models.
- Add a negative-transfer gate: for each target venue, compare candidate source sets against the target's own historical baseline using chronological, venue-held-out evaluation. If transfer degrades proper scores or six-ticket decisions, exclude it even if aggregate 24-venue performance improves.
- Do not let a high-volume venue dominate all others. Report both race-weighted aggregate results and macro-average venue results, plus worst-venue performance and uncertainty.
- For new or sparse venues, use conservative partial pooling and wider uncertainty rather than confident extrapolation. Only allow a more specialized local model after it has enough settled, representative history.
- Preserve the distinction between learning shared patterns and copying a venue's raw win rates. Raw rates can reflect different entry/course compositions and sample definitions; compare like-for-like race conditions and actual entry courses.

### 3. Validation protocol
- Use rolling chronological evaluation with an outer holdout by venue and time. In each fold, build the source-selection rule using training-period data only, then test on a later target-venue period.
- Compare the four model families above on identical races, prediction cutoffs, result joins and ticket-construction rules.
- Measure log loss/Brier score and calibration for probability quality, then hit rate, ROI, drawdown and six-ticket coverage for the fixed decision portfolio. Report per-venue and macro-average metrics, not just pooled ROI.
- Quantify negative transfer as the paired difference between the transferred candidate and the target's own baseline on the same held-out races. Include confidence intervals and meeting/day cluster-aware resampling.
- Test robustness to source-set changes, short target histories, changing course-entry composition and missing venue metadata. Record which source venues were selected and why for every fold.
- Prevent selection leakage: source similarity, hyperparameters, venue grouping and calibration must be chosen inside the training fold, never after looking at held-out outcomes.
- Require improvements to recur across multiple chronological windows and not be driven by one venue or a few high-payout races. If only one venue benefits, label the result venue-specific rather than a system-wide gain.

### Batch 096 validation warning
The cited domain-adaptation and hierarchical-Bayesian sources support general transfer-learning principles, including negative transfer and preserving domain-specific variation. They do not establish which Japanese boat-racing venues are similar, nor that cross-venue transfer will improve this project's predictions. Existing venue-aware validation and partial-pooling notes are complementary; this batch adds an explicit source-selection/negative-transfer gate. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for general domain-adaptation risks and methods; C for venue similarity and predictive value until tested on Japanese boat-race data.
- Status: research only; not adopted.


## Batch 097 — Treat pari-mutuel odds as a time-stamped market benchmark, not ground truth

### 1. Evidence and motivation
- Pari-mutuel prices aggregate the wagers of many participants, so they can contain information not present in an individual feature set. Economic research on pari-mutuel markets explains how final pool shares and realized outcomes relate, while also showing that market probabilities need not be perfectly calibrated.
- The American Economic Review paper “Surprised by the Parimutuel Odds?” discusses the favorite–longshot pattern and the information revealed by realized pool shares. Its theoretical and empirical setting is horse-race pari-mutuel betting, not Japanese motorboat racing.
- A review of sports-betting research finds that favorite/longshot patterns vary by market structure and number of possible outcomes. Findings from fixed-odds bookmaker markets must not be transferred mechanically to pari-mutuel markets or to BOAT RACE trifecta odds.
- Therefore, odds should be tested as a separate consensus signal and benchmark. They are not labels, objective probabilities, or proof that a low-odds combination is good value.

### 2. Candidate design for this project
- Capture odds only with an explicit timestamp and prediction cutoff. Never use final odds, post-start updates, or any snapshot unavailable at the intended decision time.
- Keep separate fields for market type and odds type: win/place, exacta, trifecta, and any other pool must not be mixed. A trifecta payout quote is not interchangeable with a single-boat win probability.
- Build a market-only baseline and compare it with the existing racer/engine/course/flow model on exactly the same settled races.
- Where a complete and internally consistent set of combination odds is available, test a carefully normalized implied distribution as a market benchmark. Record the normalization method and pool/take assumptions; do not call raw inverse odds “true probability”.
- For combination markets, compare market ranking and probability mass at the ticket-set level. Do not derive a three-boat joint probability by multiplying independent boat probabilities; finishing positions are mutually exclusive and dependent.
- Test whether the model adds information beyond the market: compare model-only, market-only, and a restrained blend. Estimate blend weights using training data only and retain a market feature only when it improves out-of-sample probability quality or the fixed six-ticket decision.
- Track odds movement between an earlier snapshot and the final pre-start snapshot as a distinct feature. The movement may reflect new information, changing pool composition, or noise; it must not be assumed to be smart money.
- Measure market disagreement: flag races where the model strongly disagrees with the market, then evaluate those cases by venue, field size, odds range, and confidence. Disagreement is a diagnostic cohort, not an automatic longshot signal.
- Preserve the project's upside behavior by testing whether market information improves selection of the six combinations without simply removing all high-payout candidates. Evaluate main and backup tickets separately.

### 3. Validation protocol
- Freeze prediction time, odds snapshot time, odds source, market type, and ticket construction. Reject records whose odds timestamp is missing or later than the cutoff.
- Use chronological walk-forward evaluation with identical race joins. Compare model-only, market-only, and blended challengers on the same races.
- Evaluate probability quality with log loss/Brier score and calibration where valid market probabilities can be constructed; evaluate ranking separately from calibration. For the fixed 3-main + 3-backup portfolio, report hit rate, ROI, payout distribution, and drawdown.
- Report results by venue, odds band, market type, and model-market disagreement. Use paired uncertainty estimates clustered by meeting/day; do not select a blend from pooled ROI alone.
- Re-estimate any market calibration or blend weights over time. Do not assume a historical favorite/longshot pattern is stable or applies to this market.
- Stress-test missing snapshots, stale odds, low-liquidity pools, late odds movement, refunds/voids, and changes in the odds feed. Missing market data must not silently become a zero or a neutral odds value.
- Require repeated improvement in untouched chronological windows and sufficient settled samples before considering adoption. A market signal that improves probability scores but worsens the six-ticket return profile must be reported as a trade-off, not a win.

### Batch 097 validation warning
The cited literature supports using pari-mutuel odds as an information-rich but potentially biased benchmark. The cited studies are primarily about horse racing and general sports-betting markets; they do not demonstrate predictive or ROI gains for Japanese motorboat racing, BOAT RACE trifecta odds, or this project's six-ticket strategy. Odds-feed availability, timestamp integrity, pool mechanics and calibration must be verified from the project's own records. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for general pari-mutuel market-information and bias concepts; C for transfer to Japanese boat-race prediction; untested for project-specific benefit.
- Status: research only; not adopted.


## Batch 098 — Select hybrid predictors by complementary errors, not by averaging every model

### 1. Evidence and motivation
- Forecast-combination research identifies both component accuracy and error diversity as important. A weaker model can sometimes add value when its errors differ from a stronger model, while a weak model with highly correlated errors is often redundant or harmful.
- Lichtendahl and Winkler's 2020 discussion in the *International Journal of Forecasting* illustrates that screening out weak or highly correlated forecasts and using a robust combination can perform nearly as well as a more complex combination. It cautions that not every combination helps.
- A 2022 *European Journal of Operational Research* paper studies diversity-aware forecast combination and reports that forecast diversity can improve combination performance in its tested forecasting tasks.
- Research on competitive-event forecasting also warns that naive averaging can be ineffective when outcomes are mutually exclusive and dependent; stacking can be a better framework when properly trained and validated. These are general forecasting findings, not evidence of a Japanese boat-race edge.

### 2. Candidate design for the boat-race hybrid
- Treat each genuinely distinct prediction logic as a separate candidate: probability/finishing-order model, traditional venue-and-racer rules, longshot-oriented logic, and market-odds benchmark where reliable time-stamped odds exist.
- On a common chronological out-of-sample set, record each candidate's race-level probability errors and six-ticket success/failure pattern. Do not judge diversity from different model names or different-looking tickets alone.
- Measure error dependence between candidates, including whether they miss the same races and whether one candidate contributes useful coverage on races the others miss.
- Retain a candidate only if it has acceptable standalone quality or demonstrable complementary value. A high-ROI result from a tiny number of longshots is not sufficient evidence by itself.
- Prefer a restrained, interpretable combination: start with a strong champion and add one complementary challenger at a time. Avoid unrestricted averaging of all scores or probabilities.
- For the full finishing-order distribution, combine coherent joint outcome probabilities or use a stacking layer trained on out-of-fold predictions. Never combine independent per-boat scores as if the six boats' outcomes were independent.
- Keep separate portfolio roles where justified: the stable component may inform the main three combinations, while a complementary longshot component may inform backup combinations. This is a hypothesis to test, not a fixed rule.
- Constrain weights and use regularization or simple robust rules when the training sample is small. If the learned blend is unstable across time windows, prefer the simpler champion.
- Preserve candidate-level predictions, model versions, training cutoffs and combination weights so every historical decision can be replayed exactly.

### 3. Validation protocol
- Generate out-of-fold predictions for every component using only information available before each race. Fit any stacking weights only on earlier out-of-fold predictions; never train the combiner on in-sample component predictions.
- Compare champion alone, each challenger alone, naive average, and diversity-aware/stacked blend on identical chronological holdouts and identical six-ticket construction.
- Evaluate probability quality with log loss/Brier score and calibration; evaluate decision quality with main/backup hit rate, ROI, drawdown and payout concentration. Report the distribution of race-level outcomes, not just aggregate ROI.
- Measure incremental contribution with paired comparisons: performance on races uniquely helped by the challenger, races harmed by it, and the overlap in misses. Include uncertainty intervals clustered by meeting/day.
- Run ablations removing one component at a time. If removing a component does not degrade out-of-sample performance, it has not demonstrated useful contribution.
- Test stability across venues, odds bands, field conditions and successive chronological windows. Guard against selecting a blend because of one or two high-payout outliers.
- Require repeated gains on untouched future windows and no unacceptable deterioration in hit rate, calibration or drawdown before any production adoption. If evidence is mixed, retain the blend in shadow mode.

### Batch 098 validation warning
The cited forecast-combination literature supports testing accuracy and error diversity together, and warns that indiscriminate averaging can hurt. Most evidence comes from general forecasting, business forecasting or other competitive sports, not Japanese boat racing. Whether traditional longshot logic contributes genuinely complementary errors to the current probability model remains an empirical question. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for general forecast-combination principles; C for transfer to boat-race prediction; untested for project-specific benefit.
- Status: research only; not adopted.


## Batch 099 — Quantify race-level uncertainty and six-ticket coverage, not just point confidence

### 1. Evidence and motivation
- Conformal prediction constructs prediction sets using past prediction errors, offering a way to communicate uncertainty beyond a single most-likely outcome. Classical finite-sample coverage relies on exchangeability; sequential race data, changing conditions and meeting-level dependence make that assumption questionable.
- Online conformal methods adapt prediction sets as observations arrive. Bhatnagar et al. (ICML 2023) study approximately valid coverage under changing distributions and seek guarantees across sub-intervals, not only across the entire history.
- Adaptive conformal inference research for time series addresses non-exchangeability and temporal dependence, but guarantees depend on the precise method and assumptions. Recent work also emphasizes that realized coverage itself has sampling uncertainty under temporal dependence.
- These methods support a research direction for uncertainty reporting; they do not directly prove that conformal methods improve boat-race hit rate or ROI.

### 2. Candidate design for six-ticket prediction
- Keep the coherent full finishing-order distribution as the underlying forecast. Derive uncertainty summaries from that joint distribution rather than treating each boat's position as independent.
- In addition to the top six combinations, record how much total predicted probability mass those six combinations cover. This distinguishes a concentrated six-ticket forecast from one where probability is spread across many plausible outcomes.
- Construct a prediction set of finishing orders using a calibration score based on historical out-of-sample probability assigned to the realized order. Calibrate the score only on predictions generated before the result was known.
- Track both set coverage (whether the actual order appears in the set) and set size. A set that always includes nearly every permutation is not useful merely because its coverage is high.
- Translate the prediction set into an explicit diagnostic for the fixed six-ticket portfolio: whether the actual result is among the six, whether it is inside the broader plausible set but outside the six, or outside even the broader set. Do not describe broader-set coverage as a ticket hit.
- Use race-context strata only when sample sizes permit: venue, actual course composition, weather/wind class, exhibition-data availability and confidence band. Report uncertainty intervals; do not claim exact conditional guarantees for tiny subgroups.
- Consider adaptive calibration windows so recent errors can influence uncertainty estimates, but keep a fixed-window baseline and a no-adaptation baseline. Adaptation must not change the underlying production probabilities automatically.
- Show uncertainty in practical terms: probability mass covered by the six tickets, broader-set size, historical coverage in comparable races, and a clear “high uncertainty” flag when evidence is sparse or the distribution is diffuse.
- Preserve high-payout candidates as a separate decision dimension. A broad uncertainty set is not itself a reason to discard longshots; compare whether longshot tickets add useful coverage or only dilute the six-ticket portfolio.

### 3. Validation protocol
- Generate chronological out-of-sample joint-order probabilities and calibrate prediction sets using only earlier settled races. Respect meeting/day clustering and avoid random shuffling.
- Compare fixed calibration, rolling calibration and online adaptive calibration on identical future windows. Record target coverage, empirical coverage, set size, and coverage uncertainty.
- Evaluate six-ticket probability mass, six-ticket hit rate, broader-set coverage and ROI separately. Never conflate coverage of a large set with success of the six-ticket strategy.
- Examine coverage by venue and other predeclared groups, but suppress or pool unstable estimates when counts are insufficient. Use block-aware uncertainty intervals for realized coverage.
- Stress-test sudden/gradual/recurrent distribution changes, missing inputs, rare outcomes and delayed result joins. Verify that adaptation does not leak future results into earlier predictions.
- Compare against simple baselines: top-k joint probability mass, fixed historical quantile thresholds and the existing confidence labels. Retain conformal machinery only if it improves uncertainty usefulness or decision quality without unacceptable set inflation.
- Require multiple untouched chronological windows and adequate sample counts before using calibrated uncertainty to alter stake allocation or ticket selection. Until then, use it as a research-only reporting layer.

### Batch 099 validation warning
The cited conformal-prediction literature supports methods for uncertainty sets and adaptive coverage under specified assumptions. Time dependence, drift and correlated races complicate direct guarantees; empirical coverage must be measured with dependence-aware uncertainty. None of the cited papers establishes improved Japanese boat-race forecasting, six-ticket hit rate or ROI. No production change is authorized and no performance gain is claimed.

- Evidence grade: A/B for general conformal uncertainty methods; C for sequential/dependent application; untested for boat-race-specific predictive benefit.
- Status: research only; not adopted.


## Batch 100 — Model intraday water-state transitions, tide phase and local wind shifts

### 1. Evidence and motivation
- Official BOAT RACE material describing Miyajima notes that the venue can experience a substantial tidal range, that tidal current can disturb start timing, and that wind direction may reverse between earlier and later races in the same day. It also describes venue-layout features that can make starting position and acceleration timing more difficult.
- Official racer interviews on venue strategy emphasize checking wind direction and strength on the day and reassessing each race rather than assuming a whole-day average remains valid.
- This is direct Japanese boat-race context, but the source is a venue-specific qualitative account, not a controlled statistical estimate of the causal effect of tide or wind transitions across all 24 venues.
- Existing weather-snapshot work addresses time-varying wind and weather. This batch adds the distinct idea of modeling the *state transition* of the water and local conditions over the meeting, including tide phase/current where relevant, rather than treating each race's weather snapshot as an isolated row.

### 2. Candidate design
- Create a venue capability table identifying which venues have meaningful tide/current exposure and which have reliable, time-stamped tide or current observations. Do not apply tide features uniformly to all 24 venues.
- For tide-sensitive venues, encode predicted/observed tide phase, rising/falling direction, time relative to high/low water, and current direction/strength only when the source and timestamp are reliable. Keep astronomical tide predictions distinct from observed local current.
- For every race, preserve the exact observation time for wind direction, wind speed, wave height and water condition. Derive change-from-prior-race features only when both observations are valid and close enough in time.
- Represent wind as a vector (not only a compass label) and calculate whether it is shifting, strengthening or weakening relative to the course orientation. Preserve venue-specific course orientation; a north wind does not mean the same thing at every venue.
- Add meeting-day transition features: wind-direction reversal, speed change, wave-height change, tide turning point, and elapsed time since the last reliable observation. Treat missing or stale observations as unknown, not calm conditions.
- Test interactions with actual entry course, exhibition start position/ST, racer start reproducibility, and venue-specific geometry. A changing current or wind may affect the start and first turn differently; do not assume a single universal coefficient.
- Separate slow-moving baseline venue characteristics from transient race-state changes. Do not let a one-day unusual condition rewrite the long-term venue profile.
- Use transition features first as a race-context adjustment and uncertainty flag. Only allow them to change finishing-order probabilities or the six-ticket portfolio if they add stable out-of-sample value.
- Keep video observations optional and corroborative; the feature pipeline should work from accessible structured records wherever possible.

### 3. Validation protocol
- Identify tide-sensitive venues before testing and pre-register the relevant tide/current features. Compare tide-aware and no-tide models only on the same eligible races.
- Use chronological meeting-blocked validation. Ensure the observation timestamp precedes the prediction cutoff; never use post-race weather or tide readings.
- Compare isolated snapshot features against transition features and against a venue-specific time-of-day baseline. This tests whether the *change* itself adds information beyond the current condition.
- Evaluate start-related intermediate outcomes (ST deviation, actual entry course, false/late start where available) separately from final finishing order. Do not infer a causal mechanism from correlation alone.
- Report per-venue and tide-phase sample counts, calibration, log loss/Brier score, six-ticket hit rate, ROI and uncertainty intervals. Use meeting/day cluster-aware estimates.
- Test robustness to observation gaps, forecast-versus-observation differences, daylight/time-of-day effects, season, and changes in race schedule. Avoid confounding tide phase with race number or time of day.
- Run ablations: no environment features; wind snapshot only; wind transition; tide phase only; combined wind+tide transition. Require incremental gains across multiple future windows, not a single venue/day.
- If only one tide-sensitive venue benefits, retain a venue-specific research rule rather than claiming a universal 24-venue improvement. No production adoption without sufficient sample size and a separate approval gate.

### Batch 100 validation warning
The official sources establish that tidal current and changing wind can matter at specific venues such as Miyajima, and that conditions should be reassessed during the day. They do not quantify a general predictive edge or establish that these features improve Japanese boat-race hit rate or ROI. Tide/current data availability, timestamp alignment, venue applicability and confounding with time of day must be tested. No performance gain is claimed and no production change is authorized.

- Evidence grade: A for official venue-specific operational context; C for predictive utility until tested across race records.
- Status: research only; not adopted.


## Batch 101 — Measure conditional feature value without breaking correlated race conditions

### 1. Evidence and motivation
- Ordinary permutation feature importance shuffles one column across all races. When predictors are correlated, this can create combinations that rarely or never occur in real races, and can make importance misleading.
- Molnar, König, Bischl and Casalicchio's conditional-subgroup approach (published in *Data Mining and Knowledge Discovery*) proposes assessing feature importance within interpretable conditional subgroups, addressing dependence between predictors.
- The broader interpretability literature also warns that partial-dependence calculations can evaluate unrealistic combinations when features are dependent. Conditional effects and individual-level inspection can reveal that an average effect hides materially different subgroups.
- This is a methodological improvement to the interpretation of existing signals, not evidence that any particular racer, motor or exhibition feature improves boat-race forecasts.

### 2. Candidate design for the boat-race model
- Audit correlated feature families before interpreting importance: racer national/local performance, recent form and class; motor rate and motor history; exhibition time, exhibition ST and actual start behavior; wind direction, course orientation and wave state; predicted entry course and actual entry course.
- For a single feature, compare ordinary permutation importance with conditional permutation within comparable race-context groups. If the two results differ sharply, flag the ordinary importance as potentially distorted by dependence.
- Where features represent one underlying information source, test group ablation as well as individual ablation. For example, remove the entire exhibition block, not only exhibition time while leaving closely related exhibition indicators intact.
- Preserve valid joint structure when shuffling: keep all six racers and race-level context together, and permute at an appropriate race/meeting block rather than independently mixing individual boats across unrelated races.
- Use conditional subgroups defined only from pre-race information and sufficiently large training samples. Do not create groups using the held-out result or post-race observations.
- Examine interactions that have a plausible race mechanism: actual entry course × racer course tendency; start reproducibility × opponent start strength; motor condition × water state; wind vector × course orientation. Treat these as hypotheses and require out-of-sample confirmation.
- For each feature block, report global value and conditional value by predeclared context, such as venue, actual course composition, and availability of exhibition data. Suppress unstable subgroup estimates.
- Distinguish predictive importance from causal effect. A feature can be useful because it proxies for another variable; changing the feature itself need not change the outcome.
- Keep explanations tied to a specific frozen prediction. Do not write a post-hoc narrative that implies the model used a factor when that factor was absent or unavailable at the prediction cutoff.

### 3. Validation protocol
- Compute importance only on chronological held-out predictions or folds. Any subgroup definition, imputation, feature selection or conditional sampler must be fitted within the training portion.
- Compare ordinary permutation, conditional permutation, grouped ablation and retraining-without-block results. Use repeated permutations and report variability, not only a single rank ordering.
- Preserve race-level dependencies and meeting/day clustering. Avoid independently shuffling boat-level rows in a way that constructs impossible six-boat fields.
- Evaluate effects on proper probability scores and calibration as well as the fixed six-ticket main/backup hit rate, ROI and drawdown. A feature can affect ranking, calibration and ticket decisions differently.
- Run interaction tests with multiplicity control or a small pre-registered set of hypotheses; do not search hundreds of combinations and report only the largest apparent gain.
- Test whether feature importance is stable across chronological windows and venues. If a feature is important only in a specific venue or condition, label it context-specific rather than globally important.
- Confirm any proposed feature removal or added interaction in a later untouched time window. If conditional importance is uncertain, retain the feature in research but do not alter production weights.

### Batch 101 validation warning
The cited work supports the methodological concern that correlated predictors can distort ordinary permutation importance and partial-dependence interpretations. The proposed race-level grouping and conditional evaluation are adaptations that must be implemented carefully for six-boat, mutually dependent race records. No source establishes a boat-race-specific predictive edge from these interpretation methods. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for general conditional feature-importance methodology; C for adaptation to race-level boat-race data; untested for project-specific benefit.
- Status: research only; not adopted.


## Batch 102 — Evaluate staged forecast updates by information arrival and incremental value

### 1. Evidence and motivation
- A forecast is defined partly by the information available at its issue time. A pre-entry forecast, a post-entry forecast, and a final pre-start forecast are different operational products, not interchangeable versions of one historical prediction.
- A 2026 systematic review of machine-learning prediction models in elite/high-level team sports emphasizes intended decision time, predictor availability, leakage control, validation strategy and probability reliability. It notes that complete-event statistics cannot support an earlier pre-event decision, and that model evaluation must match the actual use-time boundary.
- Research on revisions in a football score-prediction game found that participants' revisions before matches often worsened forecast accuracy and tended to be excessive. This does not imply that new objective race information is harmful; it warns that revisions should not be assumed to help merely because they are later.
- Proper scoring-rule literature provides a principled way to compare probability forecasts across stages, while decision-specific evaluation is still needed to establish whether a forecast is useful for the six-ticket portfolio.

### 2. Candidate design for boat-race forecasting
- Define and preserve distinct forecast stages, for example: (A) early card/entry stage; (B) after exhibition and available weather updates; (C) final pre-start stage. Use only stages for which the necessary source data and timestamps can be reliably captured.
- Each stage must have its own immutable prediction record, model version, issue timestamp, input snapshot and 3-main + 3-backup tickets. A later forecast must not overwrite the earlier forecast.
- Build a strict feature-availability ledger: for every input, record source, observation/publication time, retrieval time, and the earliest stage at which it is legitimately usable. If the time is unknown, exclude the feature from the earlier-stage replay.
- Measure the incremental information value of each stage: compare stage A alone, A+B, and A+B+C on the same races and the same settled outcomes. Report how much probability quality improves after each new information block.
- Separate objective new information (confirmed actual entry, exhibition performance, updated wind/wave observations, reliable odds snapshots) from discretionary manual score edits. Evaluate them in separate ablations.
- Keep the underlying probability distribution coherent at each stage. Update the joint finishing-order distribution using only newly available information; do not simply add arbitrary bonuses to individual boat scores.
- Track forecast revisions explicitly: probability changes for each finishing order, changes in the six selected combinations, and whether a previously selected longshot was removed. Large changes should have a traceable input or a validated update rule.
- Use a “no-change” baseline and a shrinkage/thresholded update challenger. If new information is weak, noisy or stale, the model may rationally retain most of the earlier forecast rather than force a revision.
- Distinguish forecast quality from ticket utility. A later-stage probability distribution may improve log loss/Brier score while the six-ticket ROI changes little or worsens; report both without collapsing them into one score.
- The final pre-start stage must have a hard cutoff before the actual start. Any input published after that cutoff belongs to a different task and must never leak into the final pre-start replay.

### 3. Validation protocol
- Reconstruct historical data as-of each stage, using source timestamps and archived snapshots. Do not backfill an earlier stage with values later corrected or published.
- Use chronological, meeting-blocked evaluation. All stages for one race stay together, and all model tuning/feature selection is confined to earlier training periods.
- Compare stage-specific forecasts on identical eligible races. Report sample attrition at each stage so that the final-stage model is not credited merely because difficult or data-poor races disappeared.
- Evaluate each stage with joint-order log loss/Brier score and calibration where valid, plus six-ticket main/backup hit rate, ROI, payout concentration and drawdown.
- Measure incremental paired score differences between stages, with uncertainty intervals clustered by meeting/day. Stratify by whether the new information was genuinely material, missing, stale or contradictory.
- Run revision diagnostics: frequency and magnitude of probability changes, ticket turnover, direction of changes, and whether changes improve or worsen subsequent scores. Check whether excessive revision is concentrated in particular inputs or conditions.
- Compare objective-information updates against discretionary revisions and against a frozen earlier forecast. Do not assume that more updates or later updates are inherently better.
- Require gains to recur in multiple untouched chronological windows. If an update improves probability quality but not the six-ticket decision, retain it as a probability-reporting improvement only; do not claim ROI improvement.
- Preserve early-stage and final-stage products separately if they serve different user decisions. Do not report final-stage performance as evidence that an early forecast was equally strong.

### Batch 102 validation warning
The cited systematic review supports matching prediction timing, predictor availability and validation to intended use. The forecast-revision study concerns human football score forecasts, not automated boat-race updates, so its result is a caution against untested revision rather than evidence against objective new data. The value of exhibition, entry, weather or odds updates must be measured using timestamped Japanese boat-race snapshots. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for prediction-time and leakage-control principles; C for transfer of human revision findings; untested for project-specific incremental value of staged boat-race updates.
- Status: research only; not adopted.


## Batch 103 — Estimate condition-adjusted performance from absolute exhibition times, not raw rank alone

### 1. Evidence and motivation
- The 2026 study “Bayesian additive regression trees (BART) for prediction and correction of winning times in kayak and canoe racing” models race times while accounting for environmental conditions. It reports that wind strength, air temperature and water temperature were influential in its elite kayak/canoe datasets, and uses temporal holdouts. This is adjacent paddle-sport evidence, not Japanese motorboat evidence.
- A 2026 Japanese boat-race study of exhibition-time rankings across all 24 venues (March 2024–March 2025) reports weak average rank correlation overall, with stronger Top-k relationships in selected leading-racer and condition subsets. It suggests that raw exhibition-time rank alone has limited universal predictive value.
- Together, these findings motivate a testable distinction: a raw exhibition time is an observed outcome under that race's venue and water/weather conditions; it is not automatically a comparable measure of underlying racer/boat performance across different conditions.

### 2. Candidate design
- Preserve raw exhibition time and raw exhibition rank unchanged as source facts. Create a separate experimental condition-adjusted exhibition performance feature; never overwrite the original values.
- Estimate expected exhibition time conditional on venue, course length/layout where relevant, race date/season, water condition, wind vector, wave height and other reliably timestamped pre-start conditions. Use only variables available by the prediction cutoff.
- Calculate a residual or standardized deviation from the expected time within an appropriate venue/condition reference group. Define sign consistently so that “faster than expected” has an unambiguous positive direction.
- Where sufficient repeated data exist, include racer, motor and boat-level effects separately. Avoid attributing a fast time to the racer alone when motor condition or water state may explain it.
- Compare several levels of adjustment: venue-only baseline; venue plus season/time; venue plus observed environmental conditions; and a regularized hierarchical model that partially pools sparse venue-condition groups.
- Use a robust estimator or heavy-tailed error model to reduce the influence of recording errors, unusual exhibition runs and extreme conditions. Flag missing or questionable observations instead of silently imputing a normal time.
- Retain both absolute residual and within-race relative position. A racer may be relatively fast within one field but still have a time that is ordinary for that venue and water state; these signals answer different questions.
- Test interactions with actual entry course, exhibition ST, racer-specific repeatability and motor state. Do not assume that condition-adjusted exhibition speed directly predicts the final finishing order; it may be only one intermediate signal.
- Restrict the feature to venue/condition regions with adequate reference data. For sparse or novel conditions, shrink toward a broader venue baseline and widen uncertainty rather than extrapolating aggressively.
- Keep this feature as a challenger input only. Do not change six-ticket selection or production weights until it demonstrates incremental value beyond raw exhibition time, exhibition rank and existing model features.

### 3. Validation protocol
- Build a timestamped historical table containing raw exhibition times and only pre-cutoff environmental observations. Audit venue, distance, units, timing precision and missingness before modeling.
- Use chronological meeting-blocked validation. Fit expected-time normalization and all venue/condition parameters on earlier meetings only; score later meetings without refitting on their outcomes.
- Compare raw time, raw rank, venue-standardized time, and fully condition-adjusted residual on identical races. Add the adjustment blocks one at a time to identify whether environment correction adds value beyond venue identity.
- Evaluate both the intermediate task (predicting relative exhibition performance or repeatability) and the final task (joint finishing-order probability). Do not use improvement on exhibition-time prediction as proof of improved race-result prediction.
- Report residual calibration and error by venue and condition, plus final-order log loss/Brier score, six-ticket hit rate, ROI, payout concentration and drawdown. Use meeting/day cluster-aware uncertainty intervals.
- Run ablations for wind, wave/water, season, venue and motor/racer effects. Check that apparent gains are not caused by time-of-day, race-number or meeting-composition confounding.
- Stress-test sensor/source changes, inconsistent measurement precision, missing observations, extreme weather and new venue-condition combinations. Keep a missingness indicator and unknown state distinct from calm/normal conditions.
- Require repeated gains across untouched chronological windows and multiple venues. If gains occur only at a single venue or condition, retain a venue-specific rule and do not generalize to all 24 venues.
- Compare the fixed 3-main + 3-backup portfolio on exactly the same settled races. A better adjusted-time metric without better probability calibration or ticket decisions is not a reason to adopt the feature.

### Batch 103 validation warning
The 2026 kayak/canoe BART study supports the general idea that environmental conditions can matter when predicting and correcting race times, but its propulsion, course and measurement context differ from motorboat racing. The 2026 Japanese boat-race exhibition-rank study is directly relevant but reports weak average association and conditional variation; it does not establish that condition-adjusted residual times improve final-order forecasts. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: A/B for adjacent paddle-sport time-correction methodology; B for direct descriptive exhibition-rank evidence; C/untested for adjusted-time predictive value in this project.
- Status: research only; not adopted.


## Batch 104 — Treat same-day prior-race results as a confounded state signal, not a fatigue bonus

### 1. Evidence and motivation
- A Japanese descriptive analysis published in November 2026 compared 103,995 consecutive same-racer, same-day, same-venue race pairs. It reported a lower raw win rate in the second race (20.4% to 14.7%) and a worse mean finish (3.24 to 3.63), but explicitly did not adjust for course, race number, opponent strength or class. This is a descriptive association, not proof of fatigue.
- A separate analysis using 2024–2026 official program/results data covered 371,643 second starts. Its raw groups differed by prior finish, but the author notes that the apparent differences can be explained by second-race course composition; its matched same-meeting comparison showed little difference for some prior-finish groups. This is a useful warning against interpreting raw same-day sequencing as a causal effect.
- Research on recovery between repeated sports competitions supports the general possibility that short recovery can affect later performance, but those studies involve different sports and much longer events/recovery demands. They cannot establish a fatigue effect in boat racing.

### 2. Candidate design
- Add a same-day prior-start context block only when the earlier race result was officially available before the next race's prediction cutoff. Store the earlier race ID, result publication time, next-race cutoff, and elapsed race count/time; never leak later results into an earlier forecast.
- Do not encode “second race” as an automatic negative score. First estimate the expected next-race performance from the ordinary pre-race factors: actual/predicted course, racer ability/form, opponent field strength, motor state, venue, race number and conditions.
- Create a prior-race residual: earlier actual performance minus the performance expected for that earlier race. A strong finish from a highly favorable course/field should not be treated as the same evidence as outperforming expectations from a difficult setup; likewise, a poor finish under adverse conditions should not automatically imply a bad current-day state.
- Keep distinct variables for prior finish, prior performance residual, incident/abnormal-result flag, interval since prior start, number of intervening races, and whether the racer had an unusually demanding or disrupted previous race. Missing prior-start information must remain unknown, not be treated as a neutral or negative result.
- Test whether prior-race residual adds information beyond the model's existing racer-form and meeting-level features. Test interval and sequence interactions separately; do not infer physical fatigue from a finish position alone.
- If a prior race involved a false start, disqualification, withdrawal, collision or other abnormal event, route it through the incident/uncertainty treatment rather than treating the placing as an ordinary performance observation.
- Consider a short-lived within-day latent state only if repeated chronological data support it. Shrink its estimate strongly toward zero when the racer has few prior starts or when the prior race is poorly comparable. Do not carry a same-day effect into later days without separate evidence.

### 3. Validation protocol
- Reconstruct only information available at each next-race cutoff, including official result publication time. Exclude same-day pairs where ordering or availability cannot be verified.
- Compare a baseline model with: (A) prior finish only; (B) prior-race residual; (C) interval/sequence variables; and (D) residual plus interval with abnormal-event handling. Keep all other inputs and eligible races identical.
- Control or stratify for course, race number, racer class/ability, opponent strength, motor, venue, meeting/day and changing water/weather conditions. Use meeting-blocked chronological validation and uncertainty intervals clustered by racer and meeting/day.
- Run a negative-control check: future same-day results must not predict the current race in a correctly timestamped replay. If they do, the data pipeline has leakage.
- Report whether the feature improves calibrated joint finishing-order probabilities, and separately whether it changes the fixed 3-main + 3-backup hit rate, ROI, payout concentration and drawdown. Show subgroup sample sizes and avoid causal wording.
- Require repeatable gains in multiple untouched time windows and venues. If only the raw “second start” indicator appears useful but the residual/interval effect vanishes after adjustment, reject the fatigue interpretation and do not add a blanket penalty.

### Batch 104 validation warning
The Japanese same-day analyses are large descriptive datasets, but their reported raw differences are confounded and do not establish fatigue or a causal second-start penalty. The adjacent-sport recovery literature supplies only a plausible mechanism, not direct boat-race evidence. The feature is a research hypothesis; no hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: B for direct descriptive same-day boat-race data; C for adjusted predictive value; C/indirect for physiological recovery transfer.
- Status: research only; not adopted.


## Batch 105 — Model the shape and timing of odds movement, not merely the opening-to-final difference

### 1. Evidence and motivation
- A 2025 paper published in the *Journal of Behavioral Economics and Finance* uses interim odds from Japanese central horse racing and finds that realized returns are negatively related to last-minute odds changes; the authors argue that final prices alone can miss information contained in the path of odds. This is direct evidence about Japanese pari-mutuel horse racing, but not Japanese boat racing or trifecta pools.
- A 2025 *Physica A* study models Japanese horse-racing win-odds trajectories and reports a time-varying interaction between herding and informed betting, using 3,450 JRA races from 2008. Its single-win market and historical sample differ from today's BOAT RACE trifecta market.
- These findings deepen Batch 097: the market benchmark should not be represented by one final quote or one undifferentiated movement value. The trajectory may carry information, but the transfer to boat racing is unproven.

### 2. Candidate design
- Preserve every available odds snapshot with race ID, combination, pool type, source, timestamp, retrieval timestamp and cutoff eligibility. Never overwrite earlier snapshots with later values.
- For each combination, derive time-indexed changes in log implied odds or normalized market share across fixed pre-start windows. Keep absolute change, percentage change, direction, acceleration and persistence as separate candidate descriptors; avoid unstable percentage changes when odds are missing or near feed limits.
- Summarize the whole market's movement as well as individual combinations: concentration/entropy, favorite stability, rank turnover, probability mass entering or leaving the six-ticket candidate set, and disagreement between the model and market at each snapshot.
- Distinguish a smooth gradual move from a sharp late reversal. A large move may reflect genuinely new information, pool-size effects, late public herding, or a data-feed update; do not label it “smart money” without independent evidence.
- Compare fixed-time snapshots (for example, early card, mid-preparation, exhibition-complete, and final pre-start) only where those snapshots are reliably captured. The final snapshot must be strictly before the declared cutoff; post-cutoff or post-start values are prohibited.
- Model the market trajectory as a challenger feature block, not as an automatic ticket filter. Keep model-only, market-level, trajectory-only and restrained blended variants separate. Do not multiply marginal boat probabilities to create trifecta probabilities.
- Test whether late movement is more useful for identifying combinations whose market probability is changing than for predicting the winning combination itself. It may be a risk/uncertainty indicator even if it adds little direct outcome accuracy.
- Retain a record of pool size or a defensible liquidity proxy when available. A similar odds change in a thin pool and a deep pool should not automatically be treated as equally informative.

### 3. Validation protocol
- Audit snapshot coverage and timestamp integrity first. Report missingness and the proportion of races with complete trajectories by venue, market type and time window; do not evaluate only the subset with unusually complete data without showing selection effects.
- Reconstruct every forecast using only snapshots available at its prediction cutoff. Run a negative-control leakage test in which post-cutoff odds must not improve the historical forecast.
- Compare final-odds-only (Batch 097 baseline), fixed-window changes, trajectory summaries and trajectory-plus-model challengers on identical chronologically held-out, meeting-blocked races.
- Assess probability quality and calibration separately from six-ticket main/backup hit rate, ROI, payout concentration and drawdown. Use paired meeting/day-clustered uncertainty estimates and report main and backup results independently.
- Stratify by venue, pool type, liquidity, odds band, degree of model-market disagreement and whether a move was gradual or abrupt. Check whether gains are concentrated in a small number of extreme payouts.
- Refit any calibration or blend weights using past data only. Require repeatable improvements across multiple untouched chronological windows before adoption; if only the market's descriptive trajectory is explained, retain it as monitoring information rather than a predictive feature.

### Batch 105 validation warning
The Japanese interim-odds study is about JRA horse racing, and the stochastic odds-trajectory study is about JRA single-win odds. Neither establishes that late movement predicts BOAT RACE outcomes, especially three-boat exact-order combinations. Market movement can reflect information, pool composition, herding or feed artifacts. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: B for time-varying information in Japanese horse-racing pari-mutuel markets; C/indirect for transfer to boat racing; untested for project-specific benefit.
- Status: research only; not adopted.


## Batch 106 — Test opponent-specific matchup effects instead of assuming racer ability is fully transitive

### 1. Evidence and motivation
- A 2026 *Journal of Quantitative Analysis in Sports* paper proposes Pairwise-Elo, extending ordinary Elo to capture intransitive paired advantages: competitor A may tend to outperform B, B may outperform C, while C may outperform A, even when a single total ability ranking cannot represent those relationships. It estimates pairwise winning probabilities and tests whether such effects are present.
- The broader sports-analytics literature treats Bradley–Terry and related paired-comparison models as tools for estimating competitor strength, with dynamic extensions for strength changes over time. These methods provide a principled baseline, but ordinary transitive ratings can miss opponent-specific interactions.
- This is a methodological hypothesis, not direct evidence that Japanese boat racers have stable pair-specific advantages. In boat racing, apparent pair effects may instead be caused by lane/course, motor, field composition, race tactics or a small number of encounters.

### 2. Candidate design
- Construct historical pairwise observations from each valid race: for each pair of racers in the same race, record which finished ahead, while preserving disqualification, withdrawal, dead-heat and abnormal-result states separately rather than forcing them into ordinary wins/losses.
- Fit a transitive baseline first: a time-varying racer-strength model that estimates each racer's general current ability. Then test whether a regularized pair-specific residual term improves prediction beyond that baseline.
- Keep matchup effects conditional on context where data permit: actual course/entry, venue, race grade, motor state and field strength. Do not pool all encounters as if the same two racers faced each other under identical conditions.
- Use hierarchical shrinkage toward zero for pair effects. Most racer pairs will have few direct encounters; an unobserved or weakly observed pair must not receive an extreme estimate.
- Separate a persistent pair interaction from tactical/strategic interaction that only appears when racers repeatedly occupy particular neighboring courses or compete for the same line. Treat these as distinct hypotheses and require sufficient observations for either.
- Do not use raw pairwise win percentages as features without uncertainty estimates. A 2–0 history and a 20–10 history are not equally reliable evidence, and both may be confounded by course and opponent strength.
- Convert the pairwise layer into a race-level feature or probability component only through a coherent six-boat joint-order model. Do not independently multiply pairwise probabilities; pairwise comparisons within a six-boat race are dependent and must satisfy coherent ranking constraints.
- Retain this as a challenger layer. It must add predictive value beyond general racer strength, venue/course effects and existing opponent-composition features before it can influence the six selected combinations.

### 3. Validation protocol
- Use chronological, meeting-blocked splits. Estimate pair effects only from encounters completed before each test race; prevent information from later meetings or future pair encounters from entering the rating.
- Compare: (A) current baseline; (B) dynamic transitive racer ratings; (C) ratings plus regularized pair-specific effects; and (D) context-conditioned pair effects. Keep eligible races and all other inputs identical.
- Report pair-encounter counts, posterior/standard-error uncertainty, shrinkage magnitude and coverage. Analyze whether estimated pair effects persist across time windows or disappear when venue, course and field strength are controlled.
- Run a permutation/negative-control test by shuffling racer identities within appropriately matched historical strata. A pairwise layer that appears equally predictive after identity shuffling is likely capturing context or leakage rather than a real racer-specific interaction.
- Evaluate pairwise probability calibration and full finishing-order log loss/Brier score, then separately evaluate the fixed 3-main + 3-backup hit rate, ROI, payout concentration and drawdown. Use meeting/day-clustered uncertainty intervals.
- Require gains across multiple untouched chronological windows and enough repeated pair encounters. If pair effects improve fit in training but not held-out prediction, reject the extra complexity; do not report descriptive matchup histories as predictive evidence.

### Batch 106 validation warning
The cited Pairwise-Elo paper demonstrates a general method on sumo, MMA, StarCraft II and LLM evaluations, not boat racing. Ordinary Elo/Bradley–Terry methods are also mostly demonstrated in head-to-head settings; the proposed conversion to six-boat finishing orders needs explicit dependence handling. No stable racer-pair advantage or project hit-rate/ROI gain is established. No production change is authorized.

- Evidence grade: A/B for general pairwise-rating methodology; C/indirect for transfer to six-boat races; untested for Japanese boat-race pair effects and project-specific benefit.
- Status: research only; not adopted.


## Batch 107 — Treat an active F penalty as a state-dependent start-policy shift, not a generic ability penalty

### 1. Evidence and motivation
- A Japanese within-racer comparison covering January 2024–September 2026 reports that, among 1,405 racers with at least ten starts in both states, official-race ST averaged about 0.020 seconds later when the racer carried an active-period F than when not carrying one; 93.9% of racers showed a later average. This is a descriptive matched-person comparison, not a fully randomized causal estimate.
- The same analysis reports that exhibition ST does not reveal the full race-day shift: the observed exhibition-ST difference was smaller than the official-race difference, while exhibition time changed little. Thus, using exhibition ST as a direct correction for the active-F effect may miss the behavioral component.
- A separate five-year descriptive dataset reports lower mean ST and win rates for F1/F2 groups, but group composition and sample-size differences mean those raw rates must not be interpreted as an isolated causal penalty.
- This refines, rather than replaces, Batch 090's start-execution distribution: active F status may shift the racer's start policy because the cost of another false start is state-dependent. It does not mean the racer's underlying speed or overall ability has fallen.

### 2. Candidate design
- Represent active-period F count and its validity window explicitly, using the same period definition as the official program. Do not confuse career F history, current-period F, and a recent F incident.
- Separate latent start capability from start-policy choice. The former describes the racer's ordinary execution distribution; the latter captures a possible cautious shift under an active penalty state.
- Estimate the within-racer change in official ST between active-F and no-active-F states, with hierarchical shrinkage by racer and controls for course, venue, class, race grade, field strength, wind/water state and calendar period.
- Model the probability of a later-than-usual start and the full ST distribution, not only a fixed additive 0.020-second adjustment. Allow the effect to vary with F count, remaining penalty exposure, course, and race context only when sample sizes support those interactions.
- Keep exhibition ST and exhibition time as separate observations. Do not assume exhibition ST fully reveals the official-race cautious shift; test whether the residual gap between expected official ST and exhibition ST is systematic and stable.
- Do not apply a blanket finish-probability deduction to every F-holding racer. Translate any validated start-policy shift through the race-level start and first-turn model, accounting for neighboring boats and the possibility that a slower start changes risk for both the racer and opponents.
- Avoid double-counting: if active F is already represented in an existing start model or course-specific prior, do not add a second manual penalty. Retain the feature as a challenger until incremental value is demonstrated.

### 3. Validation protocol
- Reconstruct active-F status exactly as known at each prediction cutoff; verify period boundaries and publication timestamps. Exclude any F information that became known only after the forecast.
- Use within-racer comparisons and chronological, meeting-blocked holdouts. Control for course, venue, grade, opponent composition, motor and environmental conditions; cluster uncertainty by racer and meeting.
- Compare: (A) no active-F state feature; (B) active-F indicator; (C) F-count-specific start-distribution shift; (D) shift plus exhibition-ST interaction. Keep all other inputs and eligible races identical.
- Evaluate official ST distribution calibration first, then first-turn/position probabilities and coherent full finishing-order probabilities. A better ST forecast alone is not proof of better finishing-order prediction.
- Report effect estimates separately for 1-course and 2–6 courses, F1 and F2+, racer subgroups, and venue groups; show sample sizes and uncertainty intervals. Do not generalize sparse F2+ estimates.
- Compare the fixed 3-main + 3-backup portfolio on identical settled races. Report hit rate, ROI, payout concentration and drawdown independently from probability calibration.
- Require repeatable gains in multiple untouched chronological windows. If the effect appears only in raw group averages or vanishes after within-racer/context adjustment, reject the feature. Check for duplicate application against existing F/start variables.

### Batch 107 validation warning
The 2026 within-racer analysis provides useful direct descriptive evidence but is not a randomized causal study and is not an independent project backtest. The RIETI 2026 study shows that competitive context can change effort and risk-taking in Japanese speedboat racing, but its mixed-sex competition question is not a direct estimate of active-F effects. Neither source establishes that an F-state feature improves six-ticket predictions. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: B for direct within-racer descriptive evidence; A/B for the broader principle that competitive context can alter effort/risk-taking; C/untested for project-specific predictive value.
- Status: research only; not adopted.


## Batch 108 — Separate racer-specific exhibition-to-race ST transfer from baseline start stability

### 1. Evidence and motivation
- A 2026 analysis of 1,189 racers with at least 500 exhibition-ST/official-ST pairs each reports a median within-racer correlation of only 0.026; only two racers exceeded 0.20. It separately identifies racers with relatively stable official-race ST. This supports treating exhibition transfer and race-start consistency as distinct properties, not one “start skill” score.
- A separate 2026 dataset of 17,908 races / 107,448 boat-start observations reports that the historical average ST was closer to the individual official ST than the single-run exhibition ST under its filters: within 0.05 seconds for 57.1% versus 35.5%, with correlations 0.230 and 0.098 respectively. The exact filters and sampling differ, so the numbers should not be pooled with other studies.
- A four-year 2022–2025 analysis of roughly 1.33 million boat-start records reports very low exhibition-to-official ST correlations (about 0.04–0.07 after exclusions). These independent descriptive analyses converge on a cautious conclusion: a single exhibition ST is generally a weak direct estimate of that racer's official start.
- This extends Batch 090's start-execution distribution and Batch 107's active-F state treatment. It does not duplicate either: the new question is whether each racer's *transfer function* from practice/exhibition to official race is stable, and whether that is distinct from their normal official-start variance.

### 2. Candidate design
- For each racer, estimate two separate latent properties from past data: (A) official-start stability (within-context residual variance / tail risk), and (B) exhibition-to-official transfer (within-racer slope/correlation after controlling for context).
- Use within-racer centered exhibition ST and official ST, not raw cross-racer correlation alone. Remove or separately model active-F states, false starts, late starts, course changes and abnormal observations; do not let a few extreme exhibition values dominate.
- Estimate a hierarchical regression with partial pooling. Individual estimates based on sparse observations must shrink toward the population distribution and carry uncertainty; do not publish a definitive “exhibition-following” label from a small sample.
- Include context controls available before the start: actual course, venue, race grade, wind/water conditions, active-F status, field composition and meeting/day. Distinguish stable racer behavior from changes caused by context or a changing penalty state.
- Test nonlinear transfer cautiously: an exhibition ST that is exceptionally early may be a deliberate practice probe rather than a linear indication of official intent. Use robust slopes or capped/spline effects only if pre-registered and validated.
- Feed the two properties into different parts of the forecast: transfer strength governs how much weight a single exhibition ST receives; official-start variance governs uncertainty and the range of plausible slit scenarios. Neither should be a blanket ability bonus.
- Keep historical average ST, course-specific ST and active-F state as separate established inputs. Compare whether the new transfer/stability estimates add information beyond them; prevent double-counting with Batch 090/107.
- Do not confuse ST consistency with fast ST. A racer can be consistently moderate, highly variable but sometimes fast, or exhibit a practice pattern that does not transfer to race day. Preserve level, variance and transfer as separate quantities.

### 3. Validation protocol
- Build a timestamp-valid paired dataset linking each exhibition observation to the same race's official ST. Track racer, race, venue, course, active-F status, timestamps and exclusions. Audit matching errors and selection bias before fitting.
- Use chronological meeting-blocked validation. Estimate each racer's transfer/stability parameters only from earlier starts; evaluate on later starts. Require a minimum history and show effective sample sizes and posterior uncertainty.
- Compare: (A) historical average/course-specific ST baseline; (B) baseline plus single exhibition ST; (C) baseline plus racer-specific transfer; (D) baseline plus transfer and official-start variance; (E) the same with active-F interaction. Keep race eligibility and all other inputs identical.
- First evaluate official-ST distribution forecasts: MAE, calibration, residual variance and tail-event prediction. Then evaluate slit/first-turn scenarios and coherent full finishing-order probabilities. Better ST prediction alone is not proof of better ticket outcomes.
- Report results by venue, course, active-F state, racer-history size and exhibition-ST extremity. Test whether transfer estimates remain stable across early/late chronological windows and do not simply reflect changing race conditions.
- Compare the fixed 3-main + 3-backup portfolio on identical settled races; report hit rate, ROI, payout concentration and drawdown independently. Include paired uncertainty intervals clustered by meeting/day and racer.
- Run a negative-control test using another race's exhibition ST or shuffled racer identities within matched strata. If the apparent individual transfer survives such controls, investigate leakage or confounding.
- Require repeatable out-of-time gains over multiple windows. If transfer improves only ST error but not finishing-order probabilities or the six-ticket portfolio, retain it as a start-uncertainty descriptor only; do not claim hit-rate/ROI improvement.

### Batch 108 validation warning
The cited datasets are descriptive analyses from independent racing-data sites, not peer-reviewed causal studies, and their eligibility filters differ. They support separating exhibition transfer from official-start stability as a testable feature-engineering idea, but do not establish that either property improves final-order predictions. No hit-rate/ROI improvement is claimed and no production change is authorized.

- Evidence grade: B for convergent large-sample descriptive evidence; C for the proposed racer-specific hierarchical transfer model; untested for project-specific finishing-order and six-ticket value.
- Status: research only; not adopted.


## Batch 109 — Test whether start-time volatility matters differently by actual course and tactical role

### 1. Evidence and motivation
- A recent all-24-venue descriptive analysis covering 55,171 races reports a large raw difference in inside-course win rates between racers grouped by historical ST variance. The difference narrows substantially after matching/stratifying by annual win rate and average ST; within the matched groups the reported inside-course gap is much smaller (roughly 3.4 percentage points on average).
- In the same analysis, the relationship appears concentrated on the inside: higher ST variability is associated with more late starts and lower inside win rates, while courses 2–4 show little or no consistent difference in the reported comparison. The author suggests a tactical explanation: an inside boat may be more vulnerable when its start is late, while an outside boat may sometimes benefit from taking a higher-variance aggressive start.
- This is descriptive, non-peer-reviewed evidence and does not establish causality. It is nevertheless a useful refinement to Batch 108: start volatility should not automatically be treated as one global racer penalty. Its value may depend on actual course and tactical role, and much of the raw association may be explained by ability and average ST.
- Official BOAT RACE explanatory material also identifies average ST, F/L records and motor performance as distinct race-card information, supporting the need to keep start behavior and equipment context separately represented rather than collapsing them into a single rating.

### 2. Candidate design
- Define historical ST volatility using only valid official starts before the prediction cutoff. Keep mean ST, variance/standard deviation, late-start tail probability and active-F state as separate variables.
- Estimate volatility within racer and actual-entry-course contexts where sample size permits. Do not use boat number as a substitute for actual course when lane changes occur.
- Test a course-by-volatility interaction, with particular attention to the inside (actual course 1) versus outside courses. Treat course 2–6 separately where enough observations exist; do not assume all outside roles are identical.
- Control for racer ability/form, average ST, class, experience, active F count, venue, race grade, motor state, opponent composition and water/weather conditions. Use hierarchical shrinkage so small course-specific histories do not create extreme volatility estimates.
- Separate the mechanism into two stages: (A) probability of a materially late official start given the racer's context-adjusted ST distribution; (B) how that start state changes first-turn position and finishing-order probabilities by actual course. Do not directly convert volatility into a fixed finish-position penalty.
- Test whether a high-variance inside racer is especially exposed to being overtaken by adjacent outside boats, while allowing that the same volatility may have a different or negligible effect for an outside racer. Any such interaction must be estimated from race-level joint outcomes, not inferred from marginal win rates alone.
- Keep Batch 108's exhibition-to-official transfer coefficient distinct from official-ST volatility. A racer may have a stable official ST but poor exhibition transfer, or variable official ST despite a consistent exhibition pattern.
- Do not treat the recent descriptive percentages as universal thresholds. Learn cutoffs and shrinkage from training data only, or use continuous standardized volatility.

### 3. Validation protocol
- Rebuild the historical ST distribution using strict as-of timestamps, excluding F/L and abnormal starts from the ordinary-start variance estimate while retaining their separate state indicators. Audit actual-course accuracy and minimum sample counts.
- Use chronological, meeting-blocked holdouts. Estimate racer/course volatility only from earlier races; prevent the test race or later races from contributing to the feature.
- Compare: (A) baseline with mean/course-specific ST; (B) add global racer volatility; (C) add actual-course-by-volatility interaction; (D) add late-start tail probability and first-turn transition model. Keep race eligibility and all other inputs identical.
- Report calibration of late-start probabilities and first-turn position by actual course, then coherent full finishing-order probability quality. Check whether any apparent inside effect survives adjustment for racer ability and mean ST.
- Run negative controls by shuffling racer volatility within matched ability/mean-ST/venue strata. If the interaction persists after identity shuffling, it may be a context artifact rather than a racer-specific effect.
- Evaluate the fixed 3-main + 3-backup portfolio on identical settled races; report hit rate, ROI, payout concentration and drawdown separately, with meeting/day-clustered uncertainty intervals. Show main and backup independently.
- Require repeated out-of-time gains across multiple venues and periods. If the feature only explains late starts or first-turn position but not final-order probabilities or ticket outcomes, retain it as a diagnostic/uncertainty signal only. No global penalty should be adopted from one descriptive analysis.

### Batch 109 validation warning
The 55,171-race all-venue analysis is a recent descriptive note, not a peer-reviewed causal study; its reported effect attenuates after matching ability and mean ST, and course-specific sample sizes and selection rules need independent reproduction. The official BOAT RACE page is explanatory material, not predictive validation. No evidence here establishes a project-specific hit-rate/ROI gain. No production change is authorized.

- Evidence grade: B/C for recent direct descriptive evidence; A for official definitions/context of race-card inputs; untested for the proposed course-conditioned volatility feature.
- Status: research only; not adopted.


## Batch 110 — Model adjacent-boat start gaps as a race-level attack opportunity, not isolated fast ST

### 1. Evidence and motivation
- A 2026 Japanese all-venue descriptive analysis of 55,171 races reports that when the outside/dash group has faster historical ST, the inside boat's win rate cannot be inferred from that group comparison alone. After matching the inside-versus-dash ability gap, the apparent advantage largely disappears. This warns against treating a field-level mean-ST gap as a direct attack signal.
- A separate 2026 analysis of roughly 202,720 Japanese boat races reports that a large official ST advantage by an outside boat over the immediately inside boat (about 0.08 seconds or more in its selected sample) is associated with more makuri outcomes. The analysis also reports that the pattern differs by race grade and losing method; it is descriptive, and its cutoff is not a universal threshold.
- Together, the evidence motivates a distinct race-level feature: the *local start gap between neighboring actual-course boats* may be more tactically relevant than a racer's absolute ST or the average ST of the inner/outer groups. This extends Batch 089's coupled six-boat interaction and Batch 109's course-conditioned individual volatility, without duplicating either: the focus here is the topology of relative start advantages across adjacent lanes.

### 2. Candidate design
- At each forecast stage, estimate a distribution for each boat's official ST using only pre-cutoff racer history, course, venue, active-F state, motor and conditions. Do not use the realized ST of the target race as a pre-race feature.
- Construct adjacent-course pairwise gap distributions for actual courses 1–2, 2–3, 3–4, 4–5 and 5–6. Preserve direction: an outer boat's expected lead over the boat immediately inside is not interchangeable with the reverse gap.
- Derive race-level features such as probability that an outside boat beats its immediate inside neighbor by 0.02/0.04/0.06/0.08 seconds, expected gap, uncertainty, and the number/location of adjacent gaps likely to be tactically material. Treat these as candidate summaries, not fixed rules.
- Keep actual entry course separate from boat number. If actual entry is uncertain at forecast time, average over plausible entry scenarios or widen uncertainty; do not assign pair gaps using assumed lane order.
- Link each adjacent gap to a plausible tactical transition: outside boat gains start advantage; inside boat is vulnerable to being overtaken/rolled; neighboring boats may be forced into a different turn path. Do not equate a start advantage automatically with a successful makuri—turning ability, motor, water state, opponent reaction and venue geometry still matter.
- Model multiple simultaneous gaps jointly. Two outside boats both predicted to lead their inside neighbors can interfere with each other; independent pairwise bonuses would double-count the same race-level opportunity. Use a coherent six-boat scenario model or a structured interaction layer.
- Separate predicted start-gap opportunity from realized post-start evidence. The former is usable before the race; actual ST and first-turn position are only for outcome explanation and model training after the event.
- Test race-grade and venue interactions, but shrink sparse subgroups. The reported 0.08-second value is a descriptive threshold from one filtered study, not a universal cutoff or a production rule.
- Keep the feature distinct from individual ST mean/variance and exhibition-to-official transfer (Batches 108–109). A stable racer can still face a large opponent-relative gap; a variable racer may have no meaningful gap against the adjacent boat.

### 3. Validation protocol
- Reconstruct the pre-start predicted ST distributions using timestamped historical information only. Audit actual-entry-course matching, ST units, F/L exclusions, and race-grade labels.
- Use chronological meeting-blocked holdouts. Fit racer ST distributions and all gap thresholds on past meetings only; never use target-race realized ST to generate its own forecast features.
- Compare: (A) baseline racer/course ST features; (B) add field mean-ST difference; (C) add directional adjacent-course gap probabilities; (D) add joint multi-gap interaction and tactical transition scenarios. Keep eligible races and all other inputs identical.
- Evaluate intermediate calibration of adjacent-pair ST-gap events, then first-turn position and makuri/makurare/sashi outcome classes where reliably recorded, then coherent full finishing-order probabilities. Do not treat improvement in predicting realized ST gaps as proof of improved final-order forecasts.
- Stratify by actual entry pattern, course pair, venue, grade, motor advantage and wind/water conditions. Report subgroup counts and uncertainty; test whether any apparent 0.08-second threshold survives as a smooth effect or is merely sample-specific.
- Run negative controls by permuting racer identities within matched course/venue/grade strata and by shuffling predicted ST distributions across races. A gap feature that remains predictive after these controls may be capturing context or leakage.
- Compare the fixed 3-main + 3-backup portfolio on identical settled races. Report hit rate, ROI, payout concentration and drawdown independently from pair-gap calibration, with meeting/day-clustered uncertainty intervals.
- Require repeatable out-of-time gains across multiple venues and periods. If pair-gap features improve tactical explanation but not joint finish probabilities or ticket outcomes, retain them as scenario diagnostics only; do not change production selection.

### Batch 110 validation warning
The cited Japanese studies are recent descriptive analyses, not randomized or peer-reviewed evidence of a causal threshold. Their race filters and definitions differ, and actual ST from the target race is unavailable before the start. The 0.08-second value must not be hard-coded without out-of-time validation. No project-specific hit-rate/ROI improvement is established and no production change is authorized.

- Evidence grade: B/C for direct Japanese descriptive race-data evidence; C for proposed pre-race adjacent-gap probability modeling; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 111 — Model post-F start recovery as a time-varying trajectory, not a permanent active-F flag

### 1. Evidence and motivation
- Batch 107 treats active-period F as a state-dependent start-policy shift. A further distinction is whether that shift is strongest immediately after the incident and then changes as the racer accumulates subsequent starts or approaches the end of the penalty period.
- Recent Japanese boat-race practitioner analyses explicitly recommend separating F1/F2, the timing of the F incident, subsequent official ST, and current exhibition behavior. These are useful hypotheses and operational observations, but are not controlled evidence that a particular recovery curve exists.
- BOAT RACE Biyori's official-channel material describes a display-ST versus actual-ST difference indicator, reinforcing that the gap between exhibition and official starts can be measured as its own signal. It does not by itself prove that the gap tracks post-F recovery.
- RIETI's 2026 study using more than 175,000 women's starts in Japanese speedboat racing finds that competitive context can alter effort and risk-taking as measured by ST and F events. This supports treating start behavior as context-sensitive rather than a fixed ability trait, but its research question is not a direct post-F recovery study.

### 2. Candidate design
- Preserve the active-F indicator and F count from Batch 107, then add incident recency: elapsed calendar days, number of official starts since the most recent F, and whether the racer has entered a new meeting since the incident.
- Estimate a time-varying post-F start-policy trajectory. Compare monotonic decay, piecewise stages (immediate aftermath / later starts / near period expiry), and a flexible but strongly regularized curve; do not assume recovery is linear or complete at a fixed number of starts.
- Separate F1 and F2 trajectories. F2 may have different incentives and selection effects, but do not hard-code a larger ST delay without sufficient data.
- Track official ST residuals after controlling for course, venue, race grade, opponent composition, motor and environmental conditions. The relevant signal is change relative to the racer's own expected ST, not raw ST alone.
- Include exhibition ST and the exhibition-to-official ST gap as separate observations. Test whether exhibition behavior becomes more informative as time passes after F; do not assume exhibition ST immediately reflects official start policy.
- Distinguish a true behavioral recovery from changing race assignments, course mix, grade, opponent strength, or the fact that only racers who continue to start remain observable. Model the probability of appearing in the sample and report selection sensitivity.
- Keep start-policy recovery separate from underlying racer ability, motor performance, and incident-related physical/technical condition. Do not interpret a slower ST as psychological fear without direct evidence.
- Translate a validated ST trajectory through the start/first-turn scenario model, not as a direct fixed finishing-position deduction. Avoid double-counting with active-F, ST volatility, and exhibition-transfer features in Batches 107–109.

### 3. Validation protocol
- Reconstruct the exact F incident date, official publication time, penalty-period boundaries, subsequent starts and prediction cutoffs. Verify whether the relevant F event was already known when each historical forecast would have been made.
- Use within-racer longitudinal comparisons with chronological, meeting-blocked validation. Estimate trajectories only from prior observations and cluster uncertainty by racer and meeting.
- Compare: (A) no F-state feature; (B) active-F/F-count indicators from Batch 107; (C) add time-since-F; (D) add number-of-starts-since-F and piecewise recovery; (E) add exhibition-to-official gap interactions. Keep all other inputs and eligible races identical.
- Control for actual course, venue, race grade, field strength, motor, environmental state, racer form and changing race assignments. Report F1 and F2 separately, and use shrinkage for sparse histories.
- Evaluate official-ST residual calibration and late-start tail probabilities first, then first-turn scenario accuracy and coherent finishing-order probability quality. An improved ST trajectory forecast is not evidence of improved six-ticket results by itself.
- Run negative controls by assigning pseudo-F dates to comparable non-F periods and by shuffling incident dates within racer histories. Apparent recovery patterns under these controls indicate seasonality, assignment effects or leakage.
- Assess survivorship/selection: compare all eligible post-F starts with the subset having complete exhibition data, and use sensitivity analysis for missing or withdrawn observations.
- Evaluate the fixed 3-main + 3-backup portfolio on identical settled races; report hit rate, ROI, payout concentration and drawdown separately with meeting/day-clustered uncertainty intervals.
- Require repeated out-of-time gains across multiple periods and enough F1/F2 histories. If recency adds no value beyond active-F status, retain the simpler Batch 107 representation. No blanket post-F delay or recovery bonus is authorized.

### Batch 111 validation warning
The practitioner sources provide hypotheses about F recency and exhibition observation, not controlled causal estimates. The RIETI paper supports context-sensitive effort/risk-taking in Japanese speedboat racing but does not estimate post-F recovery. The BOAT RACE Biyori indicator is a useful measurement concept, not proof of recovery. No project-specific hit-rate/ROI improvement is established and no production change is authorized.

- Evidence grade: B for general context-sensitive start behavior; C for practitioner-reported post-F timing hypotheses; untested for a post-F recovery curve and project-specific predictive value.
- Status: research only; not adopted.


## Batch 112 — Treat a parts replacement as a time-stamped intervention with uncertain response, not a fixed negative or positive motor score

### 1. Evidence and motivation
- A 2026 Japanese descriptive analysis reports 18,404 starts with a parts replacement and 312,220 without one. The raw first-place rates were 14.7% and 16.7%, respectively. The author notes that some replacements are followed by improved performance, but the aggregate replacement group performs worse; this is consistent with confounding by indication (parts are more likely to be changed when the motor is already unsatisfactory), not proof that replacement itself harms performance.
- The same analysis reports heterogeneous raw outcomes by component: piston-ring replacements were more common and had a smaller negative difference than several less frequent major-component replacements. These unadjusted component-specific rates are not causal effects and should not be converted into fixed component penalties.
- Official BOAT RACE explanatory material states that motors are allocated by lottery and regularly inspected/replaced on an annual cycle that differs by venue. A motor number therefore identifies a unit only within its current deployment cycle; historical performance from the previous cycle must not be carried forward as if it belonged to the same physical motor.
- RIETI's study of Japanese speedboat racing describes racer maintenance and adjustment of a multi-part engine, supporting the importance of equipment state and maintenance context. It does not estimate the predictive effect of a particular replacement.
- This extends Batch 087's motor lifecycle/maintenance context: the distinct question is how to represent the replacement as a time-stamped intervention, separate pre-change weakness from post-change response, and measure whether the next exhibition/run confirms improvement.

### 2. Candidate design
- Store each replacement as an event with race/meeting ID, timestamp, component, count/quantity if available, source, and whether the event was known before the forecast cutoff. Never overwrite the prior motor-state history.
- Separate three concepts: (A) pre-replacement motor condition/trend; (B) the fact and type of replacement; (C) observed post-replacement response. A replacement may be a reaction to poor condition, so its raw association with poor results must not be interpreted as a harmful treatment effect.
- Create component-specific candidate categories only where definitions and sample sizes are reliable. Keep major engine components, piston/ring changes, electrical/fuel-related changes and propeller-related adjustments distinct; do not combine unlike maintenance events into a single “parts changed” penalty.
- Measure post-change response using subsequent observations available before each later race: exhibition time/ST residual versus condition-adjusted expectation, motor rotation or other verified performance observations if available, and racer comments only as a separately coded low-reliability source. Keep the first post-change observation distinct from later stabilization.
- Estimate an event-time trajectory: immediate next run, subsequent starts within the meeting, and later meetings in the same motor-use cycle. Do not assume an immediate gain or a fixed recovery duration.
- Account for the reason for replacement when observable (inspection finding, poor performance, preventive maintenance, damage/incident); otherwise mark reason unknown. Do not infer a specific fault from the component name alone.
- Retain motor-cycle identity and venue-specific annual replacement date. Reset motor historical performance at the new cycle; use hierarchical priors for newly introduced motors rather than treating zero starts or zero top-two rate as poor performance.
- Separate motor-level effects from racer-motor compatibility and racer adjustment skill. A change may help one racer more than another; only estimate this interaction with sufficient repeated observations and shrinkage.
- Do not double-count with Batch 087 motor lifecycle/compatibility or Batch 103 condition-adjusted exhibition performance. The post-change response feature must be incremental to current motor metrics, raw/adjusted exhibition and racer ability.
- Keep replacement status as a context/uncertainty flag if response data are absent. Do not automatically lower or raise a racer's predicted ability because a component was changed.

### 3. Validation protocol
- Audit component labels, replacement timestamps, motor-cycle boundaries, and forecast-time availability. Confirm that the post-change exhibition/run really occurred after the replacement and before the forecast cutoff.
- Use chronological meeting-blocked validation. All motor performance estimates and post-change trajectories must be computed from information available before each target race.
- Compare: (A) existing motor metrics; (B) add generic replacement indicator; (C) add component-specific event indicators; (D) add post-change response observations; (E) add racer-motor compatibility only where repeated data support it. Keep eligible races and all other inputs identical.
- Address confounding by indication: compare pre-change trends between replacement and non-replacement cases, match/adjust on prior motor performance, meeting, venue, racer, component, race grade and incident state, and use event-study plots to check pre-trends. Do not describe adjusted associations as causal unless identification assumptions are defensible.
- Evaluate the next-run intermediate task separately from final finishing-order probabilities. Report whether the replacement predicts a measurable change in exhibition/official performance, then whether that information adds calibrated joint-order value.
- Stratify by component, motor age/cycle stage, venue, racer, and time since replacement. Report sample counts and uncertainty; suppress sparse component-specific estimates and avoid extrapolating from rare major repairs.
- Run negative controls using pseudo-replacement dates and shuffled component labels. If similar “effects” appear before the event or under shuffled labels, suspect trend confounding, selection or timestamp leakage.
- Compare the fixed 3-main + 3-backup portfolio on identical settled races. Report hit rate, ROI, payout concentration and drawdown independently, with meeting/day-clustered uncertainty intervals and main/backup split.
- Require repeated gains across untouched chronological windows and venues. If replacement status alone is negatively associated but post-change performance observations explain the response, retain the response feature rather than a blanket replacement penalty. No production weight change is authorized without out-of-time improvement.

### Batch 112 validation warning
The 2026 parts-replacement figures are aggregate descriptive statistics and are vulnerable to confounding by indication; they do not show that replacement causes worse results. The official BOAT RACE material supports annual motor-cycle resets and lottery allocation, while RIETI describes maintenance context, not component-specific predictive effects. No evidence establishes a project-specific hit-rate/ROI gain. No production change is authorized.

- Evidence grade: B/C for recent direct descriptive replacement data; A/B for official motor-cycle allocation/reset context; C for proposed event-time response modeling; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 113 — Convert raw wind vectors into venue- and course-relative exposure before modeling race effects

### 1. Evidence and motivation
- Batch 086 already proposed time-varying wind-vector snapshots; Batch 100 already proposed intraday water-state transitions. This batch does not add another raw wind feature. It adds a geometry-aware transformation layer: the same compass wind direction can act as headwind, tailwind, crosswind, or oblique wind relative to a particular start straight and turn zone, depending on venue orientation and local shielding.
- Official venue descriptions show why a universal “headwind helps X / tailwind helps Y” rule is unsafe. Tokuyama describes a sheltered bay and relatively stable home-side left-cross/tail-like wind, with calm conditions supporting its inside advantage; rising tide plus stronger wind can create chop and increase opportunities for 2/3-course turns. (Official Tokuyama venue guide.)
- Karatsu describes a north-south water layout and a recurring daily pattern in which early races are more often headwind and later races more often tailwind, linked to land/sea-breeze changes. Its guide also records the 2025-12 pit-location change, illustrating that venue geometry and operating configuration can change and must be versioned.
- Amagasaki's official guide describes strong-wind interactions that differ by direction: stronger headwind can make slow-course acceleration more difficult and favor center attacks, while stronger tailwind can make boats run wide at the first turn and create opportunities for inside-lane turns. These are venue-guide observations, not universal causal coefficients.
- Tsu's official guide notes that headwind/tailwind can materially alter start feel and that wind and speed vary through the day. This supports aligning weather to each race's actual start time rather than assigning one daily weather value.
- The evidence supports venue-relative representation and interaction testing, not a fixed direction-based betting rule.

### 2. Candidate design
- Maintain a versioned venue geometry table: start-line bearing, home-straight direction, first-turn location/orientation, approximate local shielding sectors, waterway axis, and any known layout/pit/turn-mark changes. Record source and effective dates for every geometry version.
- Convert meteorological wind direction/speed into a vector in a consistent coordinate convention. Project it onto venue-local axes to derive signed head/tail component and crosswind component relative to the start straight. Preserve the original raw vector and units for auditability.
- Where reliable geometry exists, derive a separate approximate component relative to the first-turn approach/turn zone. Do not assume the start-line headwind component equals the wind experienced at the first turn; treat local exposure as a separate, lower-confidence estimate.
- Add non-linear wind-speed bands or smooth terms and direction-by-speed interactions. A 1 m/s breeze and a strong wind from the same direction need not have proportional effects.
- Interact local wind components with actual course/formation, predicted start execution, racer ST stability, and venue. In particular, test whether head/tail exposure changes the start-time-to-first-turn transition, while crosswind exposure changes lane holding or turn-out behavior.
- Include time-of-day and within-day wind change explicitly. Do not use a single daily mean where race-time observations or short-window forecasts are available.
- Represent shelter/topography as venue-specific modifiers only when supported by documented geography or repeated measured data. Avoid hand-coded narrative labels such as “sheltered” becoming unconditional numeric bonuses.
- Keep tide/water level, wave/chop and current separate from wind projections. Their interactions may be tested, but correlated environmental variables must not be counted twice.
- Keep confidence/availability metadata: station location, observation age, whether wind is measured at the venue or a distant weather station, and whether direction is reported as the direction wind comes from or blows toward. Normalize direction conventions before projection.
- If venue bearing or observation quality is unknown, retain raw wind features and omit derived projections rather than fabricate geometry.

### 3. Validation protocol
- Audit coordinate systems, compass conventions, units, venue orientation, measurement-station distance, timestamp alignment, and geometry-version effective dates. Check special layouts and pit/launch-side changes before pooling historical races.
- First validate the transformation itself with hand-checkable examples: a wind aligned with the start straight should produce near-zero crosswind; a perpendicular wind should produce near-zero head/tail component; reversing direction should reverse component signs.
- Compare nested chronological models on identical races: (A) raw wind speed/direction; (B) venue-relative start-line components; (C) add first-turn exposure; (D) add course/ST/venue interactions; (E) add documented shelter modifiers. Retain raw features only if they add value beyond the transformed representation or help with measurement error.
- Evaluate intermediate outcomes separately: ST residual and variance, start-line rank, first-turn position/entry, turn-out/wide-running proxy if reliably coded, and final joint finishing-order calibration. A final-result association alone cannot establish the proposed mechanism.
- Use venue-blocked and time-blocked holdouts. Require gains across more than one venue and season; do not let one venue's direction pattern dominate a pooled coefficient.
- Test stability around seasonal wind shifts and known geometry/operating changes. If the effect changes after a venue layout change, split the geometry regime rather than averaging incompatible periods.
- Run placebo tests with rotated/reversed wind vectors and shuffled timestamps. If arbitrary directions perform similarly, the feature may be capturing season, time-of-day or other confounding.
- Compare the fixed 3-main + 3-backup portfolio on the same settled races. Report hit rate, ROI, payout concentration and drawdown independently, with meeting/day-clustered uncertainty intervals and main/backup split.
- Require incremental out-of-time calibration and portfolio improvement before adoption. If only ST/first-turn prediction improves but six-ticket hit/ROI does not, retain as an intermediate race-state feature for further research, not as a proven betting improvement.

### Batch 113 validation warning
Official venue guides document meaningful differences in wind exposure, daily wind changes and venue-specific interactions. These are descriptive venue explanations, not controlled causal estimates. The projection features are proposed transformations and must be checked against actual geometry, weather timestamps and historical outcomes. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A/B for official venue-specific descriptive evidence; C for the proposed geometry transformation and mechanism; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 114 — Model start-runway length and pre-start depth separately from the selected course

### 1. Evidence and motivation
- Batch 088 already addresses the probability of actual course entry; Batch 110 addresses adjacent-course start gaps and attack scenarios. This batch isolates a different variable: the longitudinal position at which each boat begins its final acceleration ("起こし") and the effective distance/time available to accelerate before crossing the start line.
- BOAT RACE's official guide to course-taking states that when multiple boats contest inside positions, the resulting "deep" entry can shorten the run-up distance to the start line; this can make timing more difficult and may create opportunities for dash boats. It also identifies the innermost boat in the dash formation ("カド") as strategically important. This supports treating course number and run-up condition as separate inputs, not equating an inside course with a uniformly favorable start.
- The official guide to start timing likewise explains that after course entry is settled, boats move toward the line to time their starts, and a deep entry or an unexpected course can make timing harder. These are official explanatory descriptions, not calibrated numeric effects.
- Practitioner material emphasizes that the visible course order alone does not establish each boat's acceleration-start position; the start exhibition may differ from the actual race. Such observations are useful for defining video annotations, but must not be treated as proof that the same position repeats in the race.
- Therefore, the proposed feature is not another "前付け" or "深イン" label. It is a measurable, boat-specific pre-start geometry/time variable, with explicit uncertainty when the camera view or data do not support measurement.

### 2. Candidate design
- Keep three fields distinct for each boat and race: predicted/actual entry course; longitudinal起こし position relative to the start line; and estimated effective run-up distance/time from起こし to the start line. Do not infer the latter two from course number alone.
- When synchronized video or trustworthy positional telemetry exists, annotate boat position at the acceleration onset and at line crossing. Convert pixel measurements only after camera calibration and perspective correction; raw screen distance is not physical distance when camera angle/zoom changes.
- Prefer physical distance and elapsed time where available. If only a fixed camera is available, store an ordinal/interval annotation (e.g., clearly short / ordinary / long / unobservable) with inter-annotator confidence rather than fabricating meters.
- Record the whole pre-start formation: order, lateral spacing, who contests inside positions, which boat becomes the innermost dash boat/corner, and whether the formation changes after the exhibition. A boat's own run-up can depend on the actions of other boats.
- Derive relative features: each boat's run-up versus its own historical baseline for that venue/course; run-up difference versus adjacent boats; and run-up relative to the other boats in the same start formation. Keep these separate from Batch 110's lateral/adjacent start-gap scenario.
- Model a non-linear interaction between run-up length, course, acceleration/exhibition evidence, racer-specific ST stability, and wind component. A longer run-up is not automatically better: it can permit more acceleration but also requires timing control; a shorter run-up may constrain acceleration but the boat may still execute a good start.
- Use exhibition-to-race transfer probabilities from Batch 108/102: exhibition formation and起こし are evidence about likely race setup, not guaranteed actual race conditions. Store exhibition and actual-race labels separately.
- Where no reliable video/telemetry exists, mark run-up as unavailable. Do not impute "deep" solely because a boat moved inside or because the resulting ST was slow; that would leak outcome information into the explanatory feature.
- Do not interpret an observed short run-up as a fixed finish-position penalty. Translate it through start execution and the first-turn state distribution, retaining alternative scenarios where the actual formation is uncertain.
- Keep a provenance record for each annotation: source clip, race/date, camera angle, frame interval, calibration method, annotator, and confidence. Do not require the user to manually upload footage; prioritize publicly accessible footage or already available records, and treat missing video as normal.

### 3. Validation protocol
- Build a small annotation reliability set before modeling. Have independent annotators label起こし position/run-up category from the same clips; report agreement and adjudicate unclear camera views. If agreement is poor, do not use the feature as a numeric predictor.
- Verify camera calibration on known fixed landmarks and test whether estimated distance changes spuriously with zoom, pan, crop or camera switching. Keep uncalibrated clips ordinal-only or exclude them.
- Audit temporal ordering: the feature must be observable before the forecast cutoff. Actual-race起こし/formation cannot be used in a pre-race forecast unless it is legitimately available at that stage; if only exhibition data are available, evaluate them as a forecast-time proxy.
- Compare nested chronological models on identical races: (A) course and existing ST features; (B) add exhibition-derived run-up category; (C) add calibrated physical distance/time; (D) add relative run-up and formation interactions; (E) add wind/acceleration interactions. Keep Batch 088 course-entry probabilities and Batch 110 lateral-gap features fixed to isolate incremental value.
- Evaluate intermediate outcomes first: actual ST residual, ST variance, line-crossing rank, and first-turn position/entry. Then assess calibrated joint finishing-order probabilities and the fixed 3-main + 3-backup portfolio.
- Use race-day/meeting-blocked holdouts and venue-blocked checks. Report separate performance for ordinary枠なり,前付け/深い進入, and changed exhibition-to-race formations, with sample counts.
- Run negative controls: randomly shift起こし timestamps/positions within clips, permute boat labels, and compare against camera-only nuisance features. If performance remains similar, the model may be exploiting clip/camera artifacts rather than race geometry.
- Report hit rate, ROI, payout concentration and drawdown independently on identical settled races, with meeting/day-clustered uncertainty intervals and main/backup split. Require improvement across untouched chronological windows and more than one venue before adoption.
- If the feature improves ST/first-turn prediction but not six-ticket outcomes, retain it as an intermediate-state research feature only. Do not claim betting value from explanatory plausibility.

### Batch 114 validation warning
Official BOAT RACE guidance supports the qualitative mechanism that contested/deep entry can shorten run-up and complicate start timing. It does not provide calibrated per-meter effects or establish that a longer run-up improves finishing probability. Numeric extraction requires calibrated footage/telemetry and annotation reliability; public video availability may be incomplete. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A for official qualitative rules/explanations; C for video-derived measurement design; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 115 — Separate the declared six-boat field, pre-start withdrawals, F/L exclusions and post-start incidents in forecast and settlement records

### 1. Evidence and motivation
- The official BOAT RACE guide explains that a false start (F) or late start (L) boat is excluded from the race and bets involving that boat are refunded. This is not equivalent to an ordinary low finishing position or a model miss.
- Official venue guidance describes the start exhibition as a chance to observe pit-out, course-taking and start timing, and notes that the actual race course may differ from the exhibition. The declared race card, exhibition formation and actual starter/settlement field are therefore distinct states.
- The official race-card guidance identifies racer, class, performance and motor data as prediction inputs, but the field used for a forecast must be frozen at its actual forecast cutoff. A later withdrawal, replacement or exclusion must not silently rewrite the earlier forecast snapshot.
- This is a distinct data-integrity and portfolio-accounting layer, not a new racer-skill feature. It prevents the model from learning from post-cutoff information and prevents refunds, cancellations or non-starters from being mislabeled as losing tickets.
- Official descriptions also distinguish pre-start F/L exclusion from ordinary race completion. Other abnormal states such as withdrawal before start, race cancellation, disqualification, and post-start accident must be stored according to the official result/settlement record, not collapsed into one generic “did not finish” category.

### 2. Candidate design
- Preserve a time-stamped event ledger per race: initial published field; changes to entries; exhibition participation; official start/withdrawal status; start F/L exclusions; post-start incidents; official result; and final ticket settlement.
- Store the six declared boat slots independently from the effective starter set. Each event should include boat/racer identity, event type, effective timestamp, publication/observation timestamp, source, and whether it was knowable at the prediction cutoff.
- Keep at least four separate field states: (A) published/declared entry; (B) field known at forecast cutoff; (C) actual race-start participants after pre-start withdrawals and F/L exclusions; (D) official settlement state. Do not overwrite one state with another.
- Freeze prediction inputs and the candidate combinations at the exact forecast timestamp. If a late change arrives before the chosen forecast cutoff, create a new versioned forecast; if it arrives after the cutoff, preserve the original forecast and evaluate it under the predeclared policy.
- Represent a pre-start withdrawal or substitution as a field-change event, not as an ordinary racer-performance feature. If an alternate entrant is officially substituted, record the new racer identity and all relevant timing; do not transfer the withdrawn racer's form, motor context or odds to the replacement.
- Represent F/L as an exclusion/refund state for ticket accounting, not as a bottom-place finish. Where the selected combination includes an F/L boat, apply the official refund/settlement treatment for that ticket and race. If a ticket does not include the excluded boat, settle it against the actual official result as specified by the rules.
- Keep post-start accident, disqualification, race cancellation and abandonment as distinct official states. Their effect on the final order and ticket settlement must come from the official result and payout records; do not infer a payout or invent a finishing order.
- Define an explicit evaluation policy for races with field changes: (1) original-cutoff forecast performance; (2) reforecast performance only if a documented later forecast was actually produced before betting cutoff; and (3) excluded/ineligible cases. Report these groups separately.
- Do not use post-cutoff withdrawal, F/L or incident outcomes as pre-race predictors. They may be used for settlement, quality control, or a separately defined live-update model only when observable before that live forecast.
- Maintain separate counts for forecasted races, eligible settled races, refunded tickets, partially refunded races, cancelled/void races, and unresolved settlement records. The ROI denominator must use actual invested amount after refunds, with an auditable rule for partially refunded combinations.
- Reconcile race IDs, boat numbers, racer IDs, result status, payout rows and ticket combinations against official source records. Flag missing/duplicate results and mismatched field sizes before scoring any model.
- When a race has fewer than six effective starters, do not silently force six-runner probability normalization or invent a missing racer. Use the official field state and a model representation explicitly designed for the actual field, or mark the race unsupported.

### 3. Validation protocol
- Build event-ledger unit tests for ordinary six-boat completion, pre-start withdrawal, official substitution, F/L exclusion with refund, post-start incident, disqualification, cancellation/void, partial refund and missing settlement data.
- Verify each test case against official result and payout records. Confirm that refund amounts and invested-capital denominators reconcile exactly to the published settlement.
- Conduct a cutoff audit: reconstruct what was published/observable at the original forecast timestamp and ensure no later event or revised field information enters the feature snapshot.
- Compare backtest results under (A) current settlement handling and (B) corrected event-ledger handling. Report changes in eligible sample count, hit rate, invested amount, returned amount and ROI; separate true model-prediction changes from accounting corrections.
- Recompute main and backup ticket outcomes independently, including combinations that contain an excluded boat and combinations that do not. Confirm that duplicate combinations, invalid boat IDs and unsupported field sizes are rejected.
- Run chronological replay tests using archived snapshots, and verify that the same forecast timestamp reproduces the same field state and settlement result.
- Keep model evaluation separate from event-frequency reporting. A high F/L or incident rate is not evidence that the pre-race model predicts those events unless the feature was available before the forecast and evaluated prospectively.
- No adoption decision should be based on a small number of refunded or void races. Report exact counts and use sensitivity analysis with and without exceptional-settlement races.
- This batch changes evaluation integrity and may change measured historical ROI without changing any prediction. Label such changes “settlement/accounting correction,” never “prediction improvement.”

### Batch 115 validation warning
Official BOAT RACE materials explicitly state that F/L boats are excluded and relevant tickets refunded. The exact handling of other withdrawal, cancellation, disqualification and incident cases must be taken from the applicable official result/payout records and rules. This batch is a proposed audit and accounting design; no project-specific error has yet been demonstrated and no hit-rate/ROI improvement is claimed. No production prediction change is authorized.

- Evidence grade: A for official F/L exclusion/refund and official race-state descriptions; B/C for the proposed event-ledger and replay design; untested for project-specific data corrections.
- Status: research only; not adopted.


## Batch 116 — Represent boat performance as phase-specific signatures: launch/acceleration, straight-line extension, and turn/exit

### 1. Evidence and motivation
- Batch 087 covers motor lifecycle/compatibility; Batch 103 covers condition-adjusted exhibition time; Batch 108 covers exhibition-to-official ST transfer. This batch adds a distinct decomposition: a single exhibition-time ranking can hide whether a boat is strong in initial acceleration, sustained straight-line speed, cornering stability, or turn exit.
- Official race-material examples from BOAT RACE Tamagawa show a combined information sheet containing exhibition time, start exhibition, lap/turn exhibition information, motor/boat statistics, recent results, parts replacement and racer comments. This illustrates that different observation channels exist and should not be collapsed into one scalar score.
- Official Miyajima race-paper data publishes component-related maintenance information and explanatory labels for parts changes, while practitioner/venue materials describe the importance of separating start-to-acceleration, straight-line and turn behavior. Such explanatory material is useful for defining observables, but is not itself evidence of predictive effect.
- An additional current-data source notes that venue-original exhibition metrics such as one-lap, turning and straight-line times are not available at every venue. Coverage is therefore structurally uneven; missing venue metrics must not be interpreted as poor performance or silently imputed as if measured.
- The proposed question is whether phase-specific performance features improve the predicted transition from start to first turn, turn exit to straight, and later lap segments, and whether their value depends on course and tactical role.

### 2. Candidate design
- Define separate performance dimensions, each with its own source and reliability: (A) initial launch/acceleration from start; (B) sustained straight-line extension; (C) corner entry/turning stability; (D) turn-exit acceleration; (E) repeated-lap consistency. Keep official measured times, video-derived observations and subjective comments in separate feature families.
- Use official venue-specific measurements where available (e.g., one-lap, turning, straight-line or other original exhibition metrics). Maintain a venue-by-date data dictionary for metric definitions, units, timing procedure and availability; do not assume that identically named metrics are comparable across venues without checking the measurement protocol.
- Where no official phase-specific measurement exists, use structured video annotation only if the view supports the observation. Possible ordinal labels include stable/unstable turn, inside line held / drifted wide, acceleration visible / not visible, and exit response strong / weak. Store annotator confidence and clip provenance; do not convert subjective labels into precise speed values.
- Estimate racer- and venue-adjusted residuals for each dimension. Compare each boat with peers in the same race and with its own recent baseline, controlling for course, wind, water state, motor age/cycle, maintenance events, and exhibition conditions.
- Keep phase-specific motor signature separate from racer execution. A racer may make a weak motor look competitive through a clean turn, or lose speed through execution error despite good underlying motor performance. Model racer-by-motor and racer-by-course interactions only with repeated evidence and shrinkage.
- Map dimensions to race-state transitions rather than a universal finishing-position bonus: launch/acceleration to start execution and first-turn entry; straight-line extension to overlap/attack opportunity; cornering stability to lane retention and turn-out; exit acceleration to post-turn position change; consistency to later-lap retention.
- Allow role-specific usefulness: launch and acceleration may matter more for some inner-course starts; extension may matter more for dash/attack scenarios; turn stability may matter more when the race is likely to be decided by close first-turn competition. These are hypotheses to test, not hand-coded rules.
- Add a missingness indicator and source-coverage flag for every metric. Distinguish “not published at this venue,” “not captured for this race,” “measurement invalid,” and “true measured low performance.” Do not treat missing official original-exhibition metrics as a negative signal.
- Preserve raw measurements and feature timestamps. Use only data available before the forecast cutoff; post-race segment times or replay observations can be used for retrospective labels, never as pre-race inputs.
- Do not double-count overall exhibition time with its component measurements. Test whether phase features add information after overall exhibition time, motor stats, ST and recent form; if not, prefer the simpler feature set.

### 3. Validation protocol
- Build a venue-metric coverage matrix across all 24 venues and time periods. Audit exact metric definitions, publication timing, units, data completeness and changes in measurement process. Identify whether a metric is genuinely absent or merely stored under a different field name.
- Test measurement reliability before outcome modeling. For video labels, use independent annotators, report agreement and exclude ambiguous camera views. For official timing metrics, check repeatability and any venue-specific scale differences.
- Compare nested chronological models on identical eligible races: (A) current model inputs including overall exhibition; (B) add phase-specific official measurements; (C) add structured video-derived phase labels; (D) add course/tactical-role interactions; (E) add racer-motor compatibility. Report each venue's eligible sample count and do not compare models on different race populations without a common-sample analysis.
- Evaluate intermediate state outcomes separately: launch/ST residual, first-turn position, turn-out/line retention, post-turn position change, and later-lap retention. Then test calibrated joint finishing-order probabilities and the six-ticket portfolio.
- Use venue-blocked holdouts to test transfer. A feature available only at a subset of venues must not create apparent gains merely because those venues have different baseline outcomes. Report both within-venue gains and cross-venue generalization.
- Run ablation tests removing overall exhibition time, motor history, and each phase dimension in turn. If a phase dimension contributes only because it duplicates a correlated existing metric, do not retain it as a separate weight.
- Run negative controls using shuffled phase labels, shifted race timestamps, and randomized venue metric mappings. If the feature remains predictive under invalid mappings, investigate leakage, venue confounding or data-pipeline errors.
- Compare the fixed 3-main + 3-backup portfolio on identical settled races. Report hit rate, ROI, payout concentration and drawdown separately, with meeting/day-clustered uncertainty intervals and main/backup split.
- Require repeated out-of-time gains across multiple venues and seasons. If phase decomposition improves intermediate race-state prediction but not six-ticket outcomes, retain it as a research diagnostic, not as a proven betting edge.

### Batch 116 validation warning
Official race-paper examples demonstrate that multiple exhibition and context fields can coexist, while venue-original metric availability is not uniform. Practitioner explanations help define performance phases but do not establish their predictive value. Cross-venue metric comparability, publication cutoff and video annotation reliability require auditing. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A/B for official examples of multi-channel race/exhibition data; C for phase decomposition and proposed video labels; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 117 — Separate listed racer weight, required ballast and effective race load; test weight effects conditionally

### 1. Evidence and motivation
- Official BOAT RACE guidance states minimum racer-weight standards of 52 kg for men and 47 kg for women, and explains that racers below the minimum must make up the difference with weight adjustment. The minimum standards were changed for men from 51 kg to 52 kg from races beginning on 1 November 2020; historical records must therefore be interpreted under the rule in force on the race date.
- Official BOAT RACE explanatory material says lower weight can be advantageous in general, while heavier weight may provide some stability in rough water. This is a conditional mechanism, not a universal linear rule that lighter always wins.
- A listed racer-weight field is not necessarily the same as total effective load during the race. If the source records the racer's own weight but not the ballast amount, the actual combined load and ballast placement are unknown. Do not infer them from the listed weight alone.
- Weight is strongly entangled with racer identity, sex/category, class, body build, age, conditioning, race selection and venue. Between-racer comparisons can therefore mistake differences in ability or field composition for a weight effect. A recent observational analysis also explicitly warns that its grouped win-rate comparisons do not isolate within-racer causal effects and that listed weight may omit adjustment weight.
- This batch adds a distinct physical/context feature family to Batch 116's boat-phase signatures. It does not assume weight has a large predictive contribution; it tests whether any incremental signal survives within-racer and race-context controls.

### 2. Candidate design
- Preserve the raw published weight, its timestamp, source and definition. Separately store the applicable minimum-weight rule by date and category, plus any explicitly published adjustment-weight/ballast amount and placement. Never manufacture missing ballast values.
- Where the data permits, derive (A) listed body-weight deviation from the applicable minimum; (B) documented ballast amount; and (C) documented effective combined load. Keep these fields separate and label unknown values as unknown.
- Model weight as a potentially nonlinear, conditional variable. Test smooth curves or predeclared bands rather than assuming each additional kilogram has a constant penalty. Avoid data-driven narrow thresholds without adequate sample size.
- Estimate within-racer changes over time, controlling for course, venue, class, opponent strength, motor condition, wind, wave/water state, race phase and meeting/day context. Use racer fixed effects or hierarchical partial pooling; report between-racer and within-racer estimates separately.
- Test interactions only as hypotheses: weight/load × rough-water state; weight/load × course; weight/load × start/acceleration phase; documented ballast × turn stability. Do not encode the qualitative rough-water stability claim as a fixed bonus before testing.
- Include rule-regime indicators around the 2020 men's minimum-weight change and other applicable historical rule changes. Do not pool pre-change and post-change observations as if they shared one threshold.
- If only the published body-weight field is available, call the feature “listed body weight,” not “race load.” If adjustment amount, ballast position or total load is unavailable, explicitly retain that limitation.
- Do not infer a racer's health, dieting behavior, fatigue or psychological state from weight changes. Use weight only as a recorded race-context variable and avoid attributing an individual cause.

### 3. Validation protocol
- Audit source schemas across venues and years: confirm what the displayed weight field means, whether it is captured at the relevant race/meeting time, whether adjustment weight is separately available, and whether missingness is systematic.
- Validate rule lookup against official date-effective rules, including the 2020 men's threshold change. Unit-test boundary cases immediately below, at and above each applicable minimum.
- Compare nested chronological models on identical races: (A) baseline without weight; (B) add listed body weight; (C) add documented adjustment/effective-load fields where available; (D) add predeclared conditional interactions. Use a common-sample comparison so optional ballast coverage does not create a false gain.
- Use within-racer chronological evaluation and racer-held-out evaluation separately. A gain that exists only between racers but disappears within racer should be treated as likely composition/identity confounding, not evidence of a portable weight effect.
- Check calibration and intermediate outcomes such as ST/launch residual, first-turn position and turn/exit performance before evaluating joint finishing-order probabilities and the fixed 3-main + 3-backup portfolio.
- Stratify by water-state severity and venue only when sample sizes support it; use hierarchical shrinkage and report uncertainty rather than unstable small-cell estimates.
- Run negative controls: shuffled weights within date/venue/class strata, future weight values shifted backward in time, and randomized rule thresholds. Investigate any apparent predictive effect under these invalid controls.
- Report feature coverage, sample counts, missing ballast rate, hit rate, ROI, payout concentration and drawdown independently. Require repeatable out-of-time incremental value across multiple venues before considering adoption.
- If weight adds no robust six-ticket benefit after controls, leave it out of the prediction score even if a descriptive association exists.

### Batch 117 validation warning
Official sources support the applicable minimum-weight rules, the need for weight adjustment below the minimum, and the possibility that water conditions alter the qualitative effect. They do not provide a calibrated per-kilogram performance coefficient or prove a project-specific prediction edge. Published weight must not be equated with effective race load when ballast data are absent. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A for official minimum-weight rules and qualitative explanation; B/C for observational associations and conditional modeling design; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 118 — Separate accident-rate qualification pressure from observed start/racing ability

### 1. Evidence and motivation
- Accident points and accident rate are administrative aggregates used in class qualification; venue-published race papers show accident rate as accident points divided by starts and describe a threshold relevant to class status. The point schedule can depend on incident type and race context, so a raw F count is not a complete reconstruction of the official rate.
- Official BOAT RACE interview material includes a racer describing how the beginning of a new qualification period changed their subjective sense of pressure after accident-rate accumulation. This is useful evidence that administrative period state may be behaviorally salient for at least some racers; it is not evidence that every racer changes start aggression in the same direction.
- Accident rate is not the same as a direct measurement of current risk preference, skill, or expected finishing position. It is affected by past incidents, number of starts, incident severity, race type and the remaining time in the qualification period. It may also affect class eligibility and future race selection, creating selection effects.
- Batch 107 and 111 examine F-related start-policy changes and post-F recovery. This batch instead tests whether proximity to an administrative accident-rate threshold or qualification-period boundary adds a distinct, time-varying context signal, without duplicating F-count or post-F recency.
- Public data may omit some point-bearing violations such as bad navigation or waiting-action violations. A reconstructed accident rate from incomplete public fields must be labeled partial, never treated as the official complete figure.

### 2. Candidate design
- Maintain a date-effective qualification-period calendar and official rule schedule. For each racer and forecast date, store only information already available by the forecast cutoff: published accident points/rate if available, known incident history, starts in the period, and days/starts remaining in the period.
- Keep separate variables for (A) official published accident rate; (B) independently reconstructed partial rate and its known omissions; (C) incident-type counts; (D) distance to the relevant administrative threshold; and (E) time remaining until period reset. Never silently substitute a partial rate for an official one.
- Test nonlinear proximity bands only as predeclared hypotheses. Do not assume a universal “near threshold means conservative” or “new period means aggressive” rule. Individual responses may differ, and the effect may depend on the race's strategic value and the racer's own history.
- Separate administrative pressure from underlying ability: estimate within-racer changes while controlling for course, opponent strength, venue, grade, motor condition, start opportunity, race type, meeting position and recent form. Use hierarchical racer-specific slopes with shrinkage; avoid noisy individual conclusions from a few starts.
- Examine intermediate behavior separately: ST distribution and variance, false-start/late-start incidence, first-turn position, tactical course changes and incident rate. Do not interpret a slower ST alone as proof of risk aversion; it may reflect start conditions, depth, wind or execution.
- Keep the qualification-period reset distinct from Batch 111's elapsed time since a particular F. Include F recency/F count as controls so the new feature cannot merely rediscover the post-F trajectory.
- Model administrative consequences and race behavior separately. A class downgrade or eligibility change may alter future opponent composition and race assignment; that is a field-selection pathway, not necessarily a direct change in a racer's performance.
- Avoid using future final-period accident totals, later class outcomes, or post-cutoff incidents in a historical forecast. Any live model must timestamp when the relevant public status became observable.

### 3. Validation protocol
- Audit official rule versions and period boundaries by date. Reconcile published accident-rate examples against source event records where possible; document missing violation categories and uncertainty in any reconstructed value.
- Compare nested chronological models on identical races: (A) baseline with ordinary racer/course/ST features; (B) add F count and post-F variables from Batches 107/111; (C) add qualification-period calendar only; (D) add official accident-rate/threshold proximity; (E) add racer-specific partial-pooled interactions.
- Use within-racer and racer-held-out tests separately. A between-racer association that vanishes within racer is not evidence of a portable pressure effect.
- Test the reset boundary using event-time windows before and after the qualification-period change, while controlling for calendar season, race assignment, class changes and other concurrent rule changes. Use placebo reset dates and pseudo-thresholds as negative controls.
- Evaluate ST calibration, start variance, first-turn state and incident outcomes before the calibrated full finishing-order distribution and fixed 3-main + 3-backup portfolio. Report hit rate, ROI, drawdown and payout concentration on identical settled races.
- Use meeting/day-clustered uncertainty intervals and minimum sample thresholds. Report official-rate coverage separately from partial-rate coverage; do not compare them as if they were the same feature.
- If the signal appears only in incident frequency or class assignment but not in forecastable race-state or ticket outcomes, retain it as a monitoring/context variable rather than a betting-score feature.
- Require stable out-of-time effects across multiple venues and qualification periods, plus no signal under placebo dates/thresholds, before any adoption proposal.

### Batch 118 validation warning
Official materials support the existence of accident-point/rate administration and provide individual testimony that period resets can affect subjective pressure. They do not establish a universal behavioral response or a calibrated prediction effect. Publicly reconstructed rates may omit violation categories and should not be represented as official complete values. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A for official/venue descriptions of accident-rate administration; B for individual interview evidence of perceived period pressure; C for proposed behavioral modeling; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 119 — Normalize feature meaning and observation windows before comparing racer statistics across venues

### 1. Evidence and motivation
- Official venue help pages document that nominally similar statistics can use different lookback windows. For example, one venue describes national average ST over the current term, national win rates over the prior six months, and local venue rates over three years; another venue documents a different local-history window and uses recent-ten-start data for lane-specific metrics.
- Official race-card documentation also distinguishes current-term values, recent six-month values excluding the current meeting, local multi-year values, and motor statistics measured from first use or over recent prior meetings. A field name alone therefore does not fully define its statistical meaning.
- BOAT RACE data vendors and official race-paper examples expose overlapping fields, but a “recent rate,” “average ST,” “motor rate,” or “lane rate” may differ by venue, period, cutoff, and denominator. Combining these without metadata can create false venue effects or silently compare unlike quantities.
- Batch 101 covers conditional feature importance and Batch 102 covers staged forecast updates. This batch adds a feature-contract/data-semantic layer: every value must carry its population, lookback, cutoff, update time, denominator and source definition before it enters cross-venue modeling.

### 2. Candidate design
- Attach a semantic metadata record to every feature: canonical name; source field name; source/venue; unit; population; lookback start/end; whether current meeting is included; calculation formula; denominator; publication timestamp; observation timestamp; and rule/schema version.
- Keep distinct canonical fields for current-term average ST, recent six-month ST, venue-history ST, lane-conditioned ST, recent-ten-start ST and meeting-to-date ST. Do not merge them into one “average ST” field.
- For win rates, retain numerator and denominator wherever available, not only the rounded percentage. Record whether the statistic is 1st-place, top-two, or top-three rate, and whether it is national, venue-specific, course-specific, class-specific or event-category-specific.
- For motor and boat statistics, store first-use date, current-use period, prior-meeting window and number of starts. A rate based on a small number of starts must not be treated as equally reliable as one based on a large sample.
- Convert time-windowed statistics into explicitly aligned features only after reconstructing their source windows. Where source windows cannot be aligned, preserve them as separate predictors with their own missingness and reliability flags rather than forcing a misleading common scale.
- Freeze the feature value and its source metadata at the actual forecast cutoff. A current-meeting result, later update, revised average or final period statistic must not leak backward into an earlier forecast.
- Use hierarchical calibration or within-source standardization only after verifying semantic equivalence. Venue-specific z-scores cannot repair fundamentally different populations or denominators.
- Preserve raw source values and derived values side by side. If a venue changes its published definition, create a new schema version and a documented transition; do not silently overwrite historical meaning.
- Add explicit states for “not published,” “not applicable,” “not yet updated,” “source unavailable,” and “invalid measurement.” These must remain distinct from a true zero or poor performance.
- Build a coverage map for all 24 venues and all feature families, including which fields are truly comparable, conditionally comparable, or venue-specific only.

### 3. Validation protocol
- Audit official venue help pages, race-card notes and source schemas for all 24 venues. Record exact lookback periods, meeting inclusion rules, update timing, denominators, units and known definition changes.
- Select representative historical race dates and manually reconcile a sample of source values against the official race-card definitions. Check rounding, truncation and denominator reconstruction.
- Run schema consistency tests: same canonical feature must have matching semantics, or the pipeline must reject the merge and preserve separate feature identities.
- Conduct leakage tests by replaying historical forecasts using only values published by each forecast cutoff. Deliberately inject a later update and confirm that the frozen forecast snapshot does not change.
- Compare models on a common set of races: (A) current raw fields; (B) semantically separated fields; (C) aligned comparable windows; (D) metadata-aware reliability/partial pooling. Report changes in sample coverage as well as predictive metrics.
- Use venue-held-out and time-held-out tests. If apparent gains disappear when a venue is held out, investigate venue-specific data definitions and source coverage before attributing the effect to racer ability.
- Evaluate calibration and intermediate outcomes before the fixed 3-main + 3-backup portfolio. Report hit rate, ROI, payout concentration and drawdown on identical settled races, with sample counts and uncertainty intervals.
- Run negative controls using intentionally mismatched lookback windows, shuffled metadata labels and shifted publication timestamps. The pipeline should detect invalid combinations or the model should lose the apparent signal.
- No feature should be promoted solely because a harmonized field name makes a cross-venue model easier to train. Require documented semantic equivalence and repeated out-of-time gains.

### Batch 119 validation warning
Official venue documentation confirms that lookback windows and definitions differ among statistics and venues. It does not establish that metadata normalization itself increases prediction accuracy; it is a prerequisite for valid comparisons and leakage control. Project-wide 24-venue schema coverage remains to be audited. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A for official venue documentation of field definitions and windows; B for cross-source data-contract design; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 120 — Separate current class label, qualification-period performance and race-assignment selection effects

### 1. Evidence and motivation
- BOAT RACE qualification rules use a defined six-month review period, with the resulting class applied in a later half-year. The review period and class-effective period are offset; a racer's current class is therefore not a real-time summary of only their most recent races.
- Qualification is not determined by win rate alone. The official criteria include performance thresholds and minimum start counts, while class distribution and eligibility constraints influence who is assigned to which races. The same racer can face different opponent populations before and after a class change.
- Race-paper descriptions of planned program races show that some races are intentionally assembled around class composition and lane placement (for example, a stronger-class racer placed in a designated lane against a mostly lower-class field). Such program design changes the relationship between class and observed finishing outcomes.
- A class label can consequently act as both a rough skill proxy and a marker of race-assignment selection. If a model gives a universal A1 bonus, it may double-count racer ability already captured by recent results and may mistake easier/harder opponent composition for a class effect.
- Batch 118 studies qualification-period accident-rate pressure; Batch 119 studies source-window semantics. This batch adds the downstream selection pathway from review-period results to effective class, race assignment and opponent strength.

### 2. Candidate design
- Store separately: (A) class effective on the race date; (B) class announced for the next period, with announcement timestamp; (C) qualification-period start/end; (D) qualification-period performance available at forecast cutoff; (E) the actual class-eligibility criteria relevant to that transition; and (F) race-program category/selection type.
- Do not backdate a future class announcement or final qualification result into an earlier forecast. A historical replay must use the class known and effective at that exact forecast time.
- Represent ability with direct performance measures (recent within-racer form, course-adjusted outcomes, ST, opponent-adjusted results) and treat class as a separate administrative/context variable. Test whether class adds predictive information after those direct measures.
- Build an opponent-strength measure for each race using the other five racers' pre-race ability estimates, class mix, and recent form. Keep own class, opponent composition and program category as distinct fields.
- Identify deliberately structured program races and ordinary races separately. Do not interpret a high-class racer's strong results in a favorable program as a pure class effect; likewise do not interpret a low-class racer's poor results against a stacked field as low ability without opponent adjustment.
- Model class transitions as events with announcement and effective dates. A transition may alter race assignments, travel/meeting frequency and opponent quality; test these as separate pathways rather than applying a discontinuous ability jump on the effective date.
- Where qualification-period performance is used, include only results accumulated up to the forecast cutoff. Do not use the eventual final rank, future start count or final class assignment as a pre-race predictor.
- Preserve class-specific eligibility rules and thresholds by historical date. Avoid hardcoding current criteria into older seasons; rule changes and minimum-start requirements must be versioned.
- For a new or changed class with limited observations, use partial pooling and uncertainty rather than assuming an immediate fixed performance shift.

### 3. Validation protocol
- Build a date-effective calendar for review periods, announcement dates and class-effective dates. Unit-test boundary dates immediately before, during and after each transition.
- Reconcile a sample of class labels and qualification-period statistics against official period results and announcements. Verify that class-effective date is not confused with the period in which the qualifying results were earned.
- Compare nested chronological models on identical races: (A) baseline racer/course/motor/ST features; (B) add current class; (C) add opponent-strength and program-category controls; (D) add class-transition event features; (E) add qualification-period trajectory available at cutoff.
- Evaluate ordinary races and structured program races separately, then report a common-sample aggregate. Use race-day and meeting-blocked uncertainty intervals.
- Conduct within-racer tests around class transitions. If performance changes coincide with altered opponent composition or program assignment but not with within-racer state measures, attribute the shift to selection/composition unless evidence supports an ability change.
- Use propensity/overlap diagnostics to identify combinations of class, venue, program type and opponent strength that have little comparable support. Do not extrapolate class effects into unsupported race populations.
- Run leakage controls by shifting class announcement dates backward and using eventual class labels in deliberately invalid snapshots; the replay pipeline must reject these future values.
- Evaluate intermediate outcomes and calibrated finishing-order probabilities before the fixed 3-main + 3-backup portfolio. Report hit rate, ROI, payout concentration, drawdown and sample counts on identical settled races.
- A class feature is eligible for adoption only if it adds stable out-of-time value beyond direct racer ability and opponent composition, across multiple venues and both ordinary and structured race programs.

### Batch 120 validation warning
Official materials establish the delayed qualification/effective-class structure, multiple qualification criteria and examples of deliberately structured race programs. They do not establish a universal causal class bonus or a project-specific predictive gain. Class may proxy both ability and selection into race populations; these effects must be separated. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A for official qualification-period/class criteria and venue program descriptions; B for selection-effect interpretation; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 121 — Add independent public-data mirrors as audit and discovery sources, not unquestioned ground truth

### 1. Evidence and motivation
- A newly identified public database, BOATEC, states that it exposes roughly 480,000 official-record races across all 24 venues from January 2018, with race, venue, racer and analysis views; it also describes downloadable analysis tables and daily updates. This may materially reduce the effort needed for broad exploratory research and venue coverage checks.
- TeiNavi describes its race, racer, exhibition, weather and result data as being based on BOAT RACE official publications, including program (B-file), result (K-file) and racer-term (fan-file) data, with updates as race information becomes available. This provides a second interface for checking field coverage and update behavior.
- BoatRace-DB describes using official downloadable race-result, program and racer-term files, with explicit notes about fields and derived calculations. It can be useful for checking historical definitions and independent transformations.
- These services are mirrors/transformations of official information, not independent observations of the race itself. Agreement between two mirrors that share the same official source does not constitute independent confirmation of a racing mechanism or predictive edge.
- Batch 119 addresses semantic harmonization. This batch adds a source-diversity and reproducibility layer: use mirrors to discover coverage, cross-check transformations and identify candidate signals, then anchor final labels and settlement to the official source of record.

### 2. Candidate design
- Add a source registry for each public dataset: operator, stated upstream source, data families, venue coverage, historical start date, update cadence, publication lag, terms/access constraints, schema documentation and known limitations.
- Treat BOATEC as a candidate broad historical exploration source; treat TeiNavi as a candidate live/near-live cross-check interface; treat BoatRace-DB as a candidate historical schema and calculation audit source. Reconfirm current availability and terms before automation.
- For each field, preserve source-specific raw value and provenance. Do not overwrite official-source values with a mirror value. Store source timestamp, retrieval timestamp, race key, transformation version and any source-specific rounding.
- Build a reconciliation sample across all 24 venues and multiple years for core fields: race identity, declared entrants, actual course, ST, finish order, decision method, exhibition time, weather, motor/boat identifiers and payout. Measure exact agreement, missingness, duplicates, delayed updates and systematic differences.
- Use mirrors to discover possible derived features and research questions (e.g., venue/course patterns, weather/sea-state stratification, motor/exhibition relationships), but do not treat a site's AI prediction, ranking or aggregated rate as a verified label.
- For derived statistics, reconstruct them from the same underlying race-level records where possible. Compare numerator, denominator, time window, exclusions, rounding and inclusion of F/L or abnormal outcomes before accepting a displayed percentage.
- Keep official result and payout records as the settlement authority. A mirror's settled result can flag a discrepancy but cannot silently change the project's canonical outcome without official reconciliation.
- Respect access terms, rate limits, robots/automation restrictions and personal-data minimization. Prefer documented downloadable files or supported interfaces; do not bypass access controls or rely on fragile scraping where a permitted data route exists.
- Record source outages and update lag explicitly. A missing mirror update must not be interpreted as a missing race or zero-valued feature.

### 3. Validation protocol
- Conduct a source audit before ingesting any new mirror: confirm current terms, stable identifiers, update schedule, historical coverage, schema, and whether the source is genuinely upstream-independent or merely a re-presentation of official data.
- Create a stratified reconciliation set covering all 24 venues, multiple years, day/night meetings, ordinary and special races, and normal/abnormal settlements. Compare source records against official source-of-record files.
- Report field-level agreement, missingness, duplicate rate, timestamp lag and discrepancies separately. Do not report one aggregate accuracy figure that hides field-specific errors.
- Reconstruct selected aggregates from race-level data and compare them with published mirror statistics. Verify lookback windows and denominators under Batch 119 rules.
- Run a historical replay using only the timestamp at which each source field was actually available. Ensure that a later corrected mirror value cannot leak into an earlier forecast.
- Use mirrors for discovery and cross-validation, but maintain an untouched official-source chronological holdout for final model evaluation. Do not tune feature definitions on the final holdout.
- If the mirror's coverage differs from the official dataset, compare models on an identical common sample and report coverage changes separately. Never attribute a gain caused by sample composition to better prediction logic.
- Require a full lineage trail from raw source to feature, forecast, result and ticket settlement. Any unresolved core-field mismatch should block use of that record in model training/evaluation.
- No prediction feature or model component is adopted merely because a mirror publishes it or an external AI reports strong results. Project-specific six-ticket hit rate, ROI, payout concentration and drawdown must be evaluated on the same frozen race set.

### Batch 121 validation warning
The identified sites describe broad access to official-record-derived data and may be useful for discovery, coverage audits and reconciliation. They are not independent ground truth where they share BOAT RACE upstream records, and their own derived metrics/AI outputs require schema, timestamp and formula checks. Availability and terms must be rechecked before automated use. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: B for the services' own descriptions of coverage and upstream data; A only for the underlying official source-of-record once reconciled; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 122 — Test spatial gradients in venue weather and water-surface conditions, not only one venue-wide reading

### 1. Evidence and motivation
- The BOAT RACE Biwako venue AI/data page publishes its own weather observations at three water-area positions (1-mark side, center and 2-mark side), alongside general weather/wave information. This demonstrates that at least one venue exposes spatially resolved conditions rather than a single scalar weather reading.
- Official BOAT RACE materials also describe venue-specific original exhibition measurements and water-surface characteristics; official Fukuoka venue guidance emphasizes that wind direction changes can coincide with different wave/undulation states. These sources support treating local water-area conditions as potentially heterogeneous, not assuming that a single weather station fully represents every part of the course.
- Batch 086 addresses time-varying wind snapshots, Batch 100 covers intraday water-state/tide transitions, and Batch 113 transforms wind vectors relative to course direction. This batch is distinct: it asks whether spatial differences across the water area (1-mark, center, 2-mark) predict which phase/side of the race is affected, after controlling for the overall venue weather state.
- Spatial sensor readings may not be available at every venue or every race. Missing spatial coverage must not be interpreted as calm conditions or zero gradient. Sensor position, height, shielding, calibration and timestamp alignment can also create apparent gradients unrelated to actual boat-level exposure.

### 2. Candidate design
- Where published, store each sensor location separately with its coordinates/venue map reference, measurement height if documented, sensor type, units, calibration/maintenance metadata and exact observation timestamp.
- Retain raw local wind direction/speed, temperature, pressure and any available wave/water observations at 1-mark side, center and 2-mark side. Do not collapse them into one average before preserving the raw values.
- Derive only physically interpretable gradients after checking sensor alignment: 1-mark-to-center and center-to-2-mark differences, along-course and cross-course components, and short-window temporal change. Treat direction as circular data; do not subtract compass degrees naively across the 0/360 boundary.
- Keep the venue-wide official weather reading as a separate baseline. Candidate features are local deviation from venue-wide conditions, spatial range, direction disagreement and time-varying gradient; avoid treating a single sensor discrepancy as a real spatial pattern.
- Align observations to the race forecast cutoff and expected race start. Use only readings already published/observable at that time. If sensors update at different intervals, retain per-sensor timestamps and do not forward-fill stale readings without an age flag.
- Relate spatial gradients to race-state transitions, not a universal lane bonus: start-line conditions, first-turn entry/turn stability, 1-mark approach/exit and later-lap retention. The likely effect may depend on course geometry, wind direction, tide/current phase and the boat's path through the water.
- Separate true water-surface wave/undulation measurements from atmospheric wind readings. A local wind gradient is not itself a wave measurement; do not label it as such without an independent sensor or validated physical transformation.
- Build a venue coverage registry. For venues with no spatial sensor network, retain the feature as unavailable and use the ordinary weather model; do not fabricate equivalent values from a single distant station.
- Apply reliability weighting only from documented sensor age, quality flags and calibration. Do not infer sensor quality from whether its reading agrees with a model expectation.

### 3. Validation protocol
- Audit whether spatial readings are archived historically or only displayed for the current meeting. Confirm exact sensor positions, units, update intervals, timestamps and whether readings are measured or derived.
- For venues with multiple sensors, compare simultaneous observations and inspect missingness, stale readings, outliers, sensor resets and maintenance periods. Establish repeatability before building gradients.
- Compare nested chronological models on identical eligible races: (A) venue-wide weather baseline; (B) add time-varying course-aligned wind from Batch 113; (C) add spatial sensor deviations/gradients; (D) add predeclared interactions with course, tide/water state and race phase.
- Evaluate intermediate outcomes first: ST residual/variance, first-turn entry and position, turn stability, and post-turn position changes. Then evaluate calibrated full finishing-order probabilities and the fixed 3-main + 3-backup portfolio.
- Use venue-blocked holdouts and a strict common-sample comparison. Report results for sensor-covered races separately from the all-venue model so that different venue/sample composition cannot masquerade as a spatial-feature gain.
- Run negative controls: shuffle sensor-location labels, shift one sensor's timestamp, reverse spatial ordering, and compare gradients from non-race periods. A valid signal should weaken under these intentionally incorrect mappings.
- Test sensitivity to sensor placement and height; if the effect changes materially under small timestamp/position perturbations, treat the feature as unreliable.
- Report sensor coverage, data age, missingness and quality exclusions with sample counts. Compare hit rate, ROI, payout concentration and drawdown on identical settled races, with meeting/day-clustered uncertainty intervals.
- Require repeatable out-of-time benefit across multiple meetings and more than one venue with comparable sensor geometry before adoption. If only intermediate-state prediction improves, retain as a research diagnostic rather than a ticket-selection feature.

### Batch 122 validation warning
The Biwako page demonstrates spatially separated local weather observations, while official venue material supports venue-specific water-surface and wind context. This does not establish that the gradients are archived consistently, comparable across venues, or predictive of finishing outcomes. Historical availability, sensor metadata and measurement reliability must be audited first. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A/B for the existence of venue-specific spatial observations and water-surface context; C for proposed gradient features; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 123 — Preserve finish-time margins as a graded outcome, not only ordinal finishing positions

### 1. Evidence and motivation
- Official BOAT RACE result pages expose ordered finishing places and recorded race times for classified boats, alongside start information and the official winning combination. The published result is richer than a single six-boat permutation, although not every boat necessarily has a displayed time in every result.
- The result time is a race-level elapsed time for each classified boat, not a direct measurement of the gap at the finish line. Differences between displayed times can be used only as a coarse margin proxy after verifying timing definition, rounding precision and which boats have valid times.
- The official English BOAT RACE explanation describes the 1800 m race as three laps of 600 m and confirms that the contest is decided by boats racing around the two turn markers. Final time therefore reflects the full race, including start, turns, incidents and pace, rather than isolated finish-line speed.
- This batch is distinct from Batch 092 (coherent full finishing-order probabilities) and Batch 095 (abnormal/incident outcomes): it proposes retaining the degree of separation between classified positions as an auxiliary learning target, to distinguish a narrow miss from a decisive miss and improve error diagnosis. It must not replace official order or settlement labels.

### 2. Candidate design
- Store official finishing rank, raw displayed race-time string, parsed numeric time, time precision, missing-time reason where known, official result status and source timestamp as separate fields.
- Preserve the original time string and parsing audit trail. Do not silently convert blank, non-finisher, disqualified, withdrawn or incident-affected rows to zero or an imputed time.
- Derive pairwise time differences only when both boats have valid, comparable official times from the same race and the timing convention is confirmed. Label the measure displayed_elapsed_time_gap, not finish_line_gap.
- Because displayed times may be rounded (for example, to tenths of a second), treat small differences within display resolution as interval-censored/ambiguous rather than exact physical margins. Do not infer sub-tenth ordering from rounded values; official rank remains authoritative.
- Use time-gap target as an auxiliary task: estimate whether predicted first/second/third boats were close to or far from the actual rank boundary, and whether a wrong ordering was a near miss or a large performance separation.
- For a predicted 3-boat set, calculate separate diagnostics for correct top-three membership, exact ordered trifecta, pairwise order inversions, and time-gap-weighted severity of each inversion. Keep these as separate metrics; do not collapse them into one score that hides exact ticket performance.
- Where all six boats have comparable times, examine within-race normalized gaps (e.g. relative to the race median or winner's time) to reduce distortion from venue/day speed conditions. Where only some boats have times, avoid treating the observed subset as a complete six-boat pace ranking.
- Evaluate whether margin residuals identify systematic model weaknesses: underestimated dominant leaders, overestimated late challengers, incorrect first-turn scenario, or a predicted close contest that became decisive. These are post-race diagnostics, not features available before the race.
- If video or intermediate timing is available from an authorized source, keep it as a separate higher-resolution label. Never pretend final race time reveals exact first-turn or finish-line separation.

### 3. Validation protocol
- Audit a sample across venues and race classes to confirm which finishers receive official time values, time precision, blank-value conventions and whether timing precision changed historically.
- Reconcile parsed data against the official result page. Check that parsed order and settlement outcome match the official record before computing any margin metric.
- Compare exact same settled races and same prediction snapshots. Baseline model uses ordinal outcomes only; auxiliary model adds margin-based training/diagnostics. Keep all inputs strictly pre-race; post-race times may only be labels.
- Use chronological and meeting-blocked holdouts. Evaluate whether auxiliary margin targets improve probability calibration, top-three membership, exact-order log loss/rank score and the fixed 3-main + 3-backup ticket hit rate/ROI.
- Report relationship between margin error and actual ticket miss type. A near miss must not be counted as a hit, and any weighted diagnostic must not alter official return calculation.
- Run sensitivity tests to displayed rounding: exclude near-resolution gaps, treat them as intervals, and compare with raw numeric subtraction. If the result depends on arbitrary treatment of rounded ties, reject the metric.
- Stratify by venue, race class, weather, incident status and number of boats with valid times. Avoid comparisons driven by selective missingness among lower finishers.
- Require consistent out-of-time improvement on the same race sample before adding the auxiliary target to training. If it only improves post-race explanation, keep it as an evaluation diagnostic rather than a ticket-selection input.

### Batch 123 validation warning
Official result pages establish that finishing order and displayed race times are available for at least some classified boats. They do not establish that displayed elapsed-time differences equal precise finish-line margins, nor that all six boats always have comparable times. Timing precision, rounding, missingness and historical consistency require a multi-venue audit. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: A for official result order/time fields; B for the three-lap race structure; C for proposed margin-based auxiliary labels; untested for project-specific six-ticket benefit.
- Status: research only; not adopted.


## Batch 124 — Treat water temperature as a distinct, time-aligned environmental variable

### 1. Evidence and distinction
- Official BOAT RACE pre-race information pages publish water temperature alongside air temperature, wind speed, wave height and start-exhibition information. Examples across different dates show materially different water-temperature readings, including cold-season and warm-season conditions.
- Official race-result sheets also record race-level weather, wind and wave conditions, demonstrating that environmental context can be attached to settled outcomes. Pre-race feature use must nevertheless rely only on readings available before the relevant race.
- This batch is distinct from Batch 086 (time-varying wind), Batch 100 (intraday water-state/tide transitions) and Batch 122 (spatial water-surface/weather gradients): the new candidate is the measured temperature of the water itself, its timestamp/measurement scope, and whether it adds predictive information beyond air temperature and other environmental variables.
- No assumption is made that warmer or colder water necessarily benefits a particular course, racer, motor or performance phase. The direction and practical value must be learned from controlled historical comparisons.

### 2. Candidate data design
- Capture water temperature as a numeric field with original displayed value, unit, source URL, venue, observation timestamp, race association and source-reported observation scope (e.g. current time or earlier race reference).
- Keep water temperature separate from air temperature, wind speed/direction, wave height, tide phase and any derived water-state index. Never substitute air temperature for missing water temperature.
- Preserve the exact observation time. If the official page labels the reading as being at an earlier race or at a general observation time, do not label it as a measurement at the target race's start.
- Build lag features only from observations genuinely available before the target race: latest prior value, elapsed time since observation, and within-day change when at least two valid prior readings exist.
- Avoid forward filling across long gaps without an explicit maximum-age rule. Store missingness and age-of-reading indicators; do not fabricate venue readings.
- Test non-linear effects and interactions only as hypotheses: water temperature × air temperature, water temperature × time of day, water temperature × venue, water temperature × motor identity/maintenance state, and water temperature × racer/boat performance profile. Apply regularization and minimum sample thresholds to avoid sparse interaction overfit.
- Do not infer water viscosity, density, engine temperature, propeller behavior or a mechanical causal pathway from the displayed water-temperature field alone. These would require direct measurements or separate engineering evidence.
- Retain venue-specific measurement protocols and sensor location metadata where available. A reading from one sensor or point should not be treated as a whole-course average unless the source establishes that scope.

### 3. Validation protocol
- Audit official pages across all 24 venues and seasons to establish whether water temperature is consistently available, its units, observation timing, sensor scope and historical stability.
- Compare four nested models on identical settled races and identical pre-race snapshots: baseline without water temperature; add latest water temperature; add observation age/intraday change; then add only pre-registered interactions.
- Use chronological and meeting-blocked holdouts, and report venue-level coverage so apparent gains are not driven by a small subset of venues or warm/cold seasons.
- Control for air temperature, season, time of day, wind, wave height, tide phase, venue and race class. Check collinearity and ensure the water-temperature coefficient is not merely standing in for season or time.
- Run missingness sensitivity checks, age-of-reading cutoffs and shuffled-water-temperature negative controls. A shuffled or stale reading should not retain the same apparent benefit.
- Evaluate probability calibration, top-three membership, exact-order performance and the fixed three-main/three-backup ticket hit rate and ROI on the same out-of-time sample. Keep any improvement in explanation separate from improvement in actual ticket returns.
- Require replicated incremental gain across multiple venues and time periods before considering any use in ticket selection. If the variable only helps in a narrow seasonal/venue subset, gate it to that verified scope or leave it diagnostic-only.

### Batch 124 validation warning
Official pre-race pages confirm that water temperature is published in at least some venue/date/race contexts, but the examples do not establish complete 24-venue historical coverage, uniform sensor protocols or stable observation timing. No verified causal mechanism or project-specific predictive gain has been established. Water temperature must not be used as a simple warm/cold rule. No production change is authorized.

- Evidence grade: A for existence of official displayed water-temperature observations; C for proposed feature engineering and interaction hypotheses; untested for project-specific hit-rate/ROI benefit.
- Status: research only; not adopted.


## Batch 125 — Separate actual water-current vectors from tide phase and surface-wave observations

### 1. Evidence and scope
- Peer-reviewed work on on-water racing identifies water flow and depth as environmental variables below the surface, distinct from wind, waves and water temperature. It also emphasizes that environmental effects are difficult to quantify without appropriately located measurements.
- Research on rowing-course hydrodynamics has modeled basin-scale circulation and local boat-flow effects, showing why water depth, wind stress, boundaries and turbulence can interact. This is transferable physical context only; it is not direct evidence that a particular BOAT RACE venue or course has a measurable current-related advantage.
- Batch 100 already covers tide phase and intraday water-state changes; Batch 122 covers spatial differences in surface observations. Batch 125 adds the distinction between a tide/calendar proxy and the actual local water-velocity vector (direction and speed), including possible vertical and spatial variation. Tide phase alone must not be treated as a direct current measurement.

### 2. Candidate representation
- If an authoritative venue or public hydrological source provides current measurements, store raw current speed, direction, units, sensor depth, sensor location, timestamp, averaging interval, instrument/source identity and quality flags.
- Keep current observations separate from tide height/phase, water level, wave height, wind vector, water temperature and venue-wide weather summaries.
- Where coordinate conventions and course orientation are known, transform the measured vector into course-relative components (along-course and cross-course). Preserve the original vector and transformation metadata so that coordinate errors can be audited.
- Align observations to the target race's pre-start time. Store age of observation and avoid carrying stale measurements forward across unobserved periods.
- Treat depth-profile measurements separately from surface current. Do not assume a surface reading represents the flow experienced by the hull or propeller.
- Do not derive a current vector from tide phase, water level, wind direction or visible surface texture alone. If no direct current measurement exists, mark the field unavailable; do not create a synthetic current label.
- If course geometry and sensor coverage permit, examine whether local flow varies around the start area, first turn and backstretch. Do not infer a local flow map from a single sensor.
- Candidate interactions (current component × course direction, venue geometry, water depth, wind, and race phase) are exploratory only. Require adequate sample size and shrinkage; avoid assigning fixed course advantages without replicated evidence.

### 3. Validation protocol
- First perform a source-availability audit across the 24 venues: direct current data, sensor type, depth, location, historical archive, update frequency, licensing/access and whether readings are available before race start.
- Establish whether any candidate source measures current velocity itself or only tide/water level. Reject proxies mislabeled as direct current observations.
- Check sensor calibration, timestamp alignment, coordinate orientation and continuity. Compare nearby sensors only when their locations and depths are documented.
- Run nested, same-race comparisons: baseline with existing weather/tide features; add direct current only where genuinely measured; then test course-relative vector components. Keep the sample identical within each comparison.
- Use venue-blocked and chronological holdouts. Report coverage and sample size by venue; do not claim all-venue transfer from a single waterway or a small number of sensors.
- Use negative controls: shuffle current vectors across races, reverse direction labels, perturb timestamps, and compare against tide-only models. A signal that survives incorrect spatial or temporal alignment is likely confounding or leakage.
- Evaluate probability calibration, top-three membership, exact-order performance, and the fixed 3-main + 3-backup ticket hit rate/ROI. Track whether any benefit is concentrated in particular venues or conditions.
- Require replicated out-of-time improvement and evidence that the source is genuinely pre-race before considering ticket-selection use. Otherwise retain current as a research-only environmental descriptor.

### Batch 125 validation warning
The cited hydrodynamic and on-water racing literature supports treating water flow as a distinct physical environmental factor, but it does not establish a measurable current effect on BOAT RACE outcomes or prove that direct current data are publicly available at the 24 venues. No current vector may be inferred from tide phase alone. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: B for the general relevance of flow/depth in on-water hydrodynamics; C for transfer to six-boat motorboat racing; unverified for BOAT RACE venue-level data coverage and project-specific predictive benefit.
- Status: research only; not adopted.


## Batch 126 — Audit static course bathymetry and depth confinement as venue-level context

### 1. Evidence and distinction
- Marine hydrodynamics research shows that water depth relative to hull draft, together with vessel speed and channel confinement, can change resistance, pressure distribution, trim and wake behavior. The relationship is nonlinear and can vary across subcritical, critical and supercritical depth-based Froude regimes.
- Recent numerical work on planing craft and experimental/numerical work on confined waterways reinforce that depth and lateral boundaries can matter physically, but the studied hulls, speeds and geometries are not equivalent to BOAT RACE hydroplanes. These papers support a hypothesis to investigate, not a direct performance rule for the six racing lanes.
- This batch is distinct from Batch 100 (tide phase / intraday water-state transitions), Batch 122 (spatially varying surface weather/water observations), Batch 124 (water temperature) and Batch 125 (measured current vectors). It concerns relatively stable venue/course geometry: bathymetry, depth profile, course width, bank/boundary proximity and their measurement uncertainty.
- Because race courses are managed water areas and public, lane-resolved bathymetry may not be readily available, the first task is a source-coverage audit. No venue depth or lane advantage may be invented from maps, photographs or general geography.

### 2. Candidate data design
- For each venue, seek authoritative hydrographic or venue engineering records that specify water depth, measurement date, reference datum, spatial resolution, sensor/survey method and whether the values represent maintained course depth or surrounding water.
- Keep static course geometry separate from dynamic water level, tide, current, wave height and weather. A charted depth at a stated datum is not the same as actual water depth on race day.
- If supported by source data, represent depth as a spatial profile or grid rather than a single venue average. Record lane/course coordinates and the relationship between measurement locations and start, first turn, backstretch and final turn.
- Store course width and boundary geometry only where measured/officially documented. Distinguish natural bank, retaining wall, floating boundary, shoal and dredged channel; do not assume a hydrodynamic bank effect without a relevant physical basis.
- Where hull draft or underwater geometry is not publicly measured for the racing boat, do not calculate a false depth-to-draft ratio. Keep depth and draft fields separate and mark draft unavailable.
- Treat venue bathymetry as a slow-changing venue attribute with survey date and validity interval. Require re-survey or a source update before assuming it remains current after dredging, construction, sedimentation or other waterway changes.
- If reliable lane-resolved depth exists, exploratory features may include minimum documented depth along a course segment, depth variation across lanes and depth-change near turns. Avoid deriving features at finer spatial resolution than the source supports.
- Do not translate large-ship shallow-water formulas or published percentage resistance changes directly into a boat-race speed correction. Hull type, scale, operating regime, water depth and course geometry differ.

### 3. Validation protocol
- First audit all 24 venues for official depth charts, engineering descriptions, public bathymetric surveys, course dimensions and update dates. Record unavailable venues explicitly; do not fill gaps with nearest-coast or generic map depth.
- Independently verify coordinate reference systems, vertical datum, units, survey date and whether the depth applies inside the actual racing course.
- Establish whether depth changes meaningfully over the racing area and whether available resolution can distinguish lane/turn segments. If not, retain only a coarse venue descriptor or reject the feature.
- Test only venues with credible coverage. Compare baseline predictions against baseline plus verified static bathymetry on the exact same races, using venue-blocked and chronological holdouts.
- Control for venue identity, course geometry, season, water level/tide, weather and race class. Since a static venue feature is highly confounded with venue identity, use within-venue or carefully designed cross-venue tests to show incremental value beyond a venue intercept.
- Run negative controls by shuffling venue-depth assignments across venues and by using stale survey versions. Check whether any apparent signal disappears when venue identity and other fixed venue traits are controlled.
- Evaluate probability calibration, top-three membership, exact-order accuracy and the fixed 3-main + 3-backup ticket hit rate/ROI. Report venue coverage and uncertainty; do not claim 24-venue generalization from a small subset.
- Require replicated incremental out-of-time benefit and reliable survey provenance before any ticket-selection use. Otherwise keep bathymetry as a documented research covariate only.

### Batch 126 validation warning
The cited hydrodynamics literature establishes that depth and confinement can affect some vessel hulls, but does not establish the magnitude or even the direction of effects for BOAT RACE hydroplanes. Public, current, lane-resolved depth data across all 24 venues have not been established. No formula or venue-specific depth advantage should be imported from unrelated ship classes. No project-specific hit-rate/ROI gain has been established; no production change is authorized.

- Evidence grade: B for general vessel-depth/confinement physics; C for transfer to BOAT RACE hydroplanes; unverified for official 24-venue bathymetry coverage and project-specific predictive benefit.
- Status: research only; not adopted.


## Batch 127 — Separate venue water salinity / freshwater-seawater regime from generic venue identity

### Research question
Does the water-body regime (freshwater, brackish, seawater, or managed pool) add predictive information beyond venue identity, temperature, wind, wave height, and measured water flow?

### Evidence and rationale
- Official BOAT RACE materials describe the 24 venues as including sea, lake, river, and dedicated-pool settings; water type is therefore a meaningful venue-level descriptor, not a universal constant across all venues.
- Water salinity changes density and other fluid properties, but evidence from general fluid mechanics does not establish a measurable effect on Japanese hydroplane boat-race outcomes. Treat this as a testable mechanism, not a prediction rule.
- Batch 126 covers course depth and geometry; Batch 124 covers water temperature; Batch 125 covers flow direction/speed. This batch adds water composition / salinity regime as a distinct candidate descriptor.

### Data design
1. Create a venue metadata field for documented water-body regime: freshwater, brackish/mixed, seawater, managed pool, or unknown.
2. Store salinity only when an actual measured value, unit, location, and timestamp are available. Never infer salinity from a venue name or broad geographic location.
3. Keep static venue classification separate from race-day measured water properties; record source, measurement method, spatial coverage, and missingness.
4. If direct salinity data are unavailable, use the categorical venue regime only for exploratory stratification, not as a substitute for numeric salinity.
5. Test interaction with temperature and water density only where measurements support it; do not double-count venue identity or water temperature.
6. Treat venue-specific baseline effects as controls so that salinity is not credited merely for identifying a venue.

### Validation gate
- First audit all 24 venues for reliable public evidence of water-body type and actual salinity measurement availability.
- Compare venue-only baseline against baseline plus water regime, and against measured salinity only on common complete samples.
- Use venue-blocked and time-ordered validation; report coverage and confidence intervals.
- Run negative controls by shuffling regime labels across venues and salinity timestamps within venue.
- Require repeatable out-of-sample improvement in calibrated probabilities and ticket-level hit rate / ROI, with adequate settled sample size, before any adoption.
- No measurable boat-race predictive gain is established by the cited general fluid-mechanics rationale; no production change is authorized.

### Batch 127 validation warning
General marine/freshwater physics supports differences in water properties, but large-ship hydrodynamic findings cannot be transferred directly to small hydroplane racing craft. Venue type is a proxy, not a measured salinity value. Keep this feature exploratory until direct data and out-of-sample evidence exist.


## Batch 128 — Measure follower-specific exposure to the leader's wake, rather than using a generic wake penalty

### Research question
Can observable wake exposure explain why a trailing boat loses speed or changes its line, after accounting for lane, speed, distance, and tactical interaction?

### Evidence and scope
- Official BOAT RACE explanatory material notes that waves in a leading boat's wake can disadvantage following boats, while also describing overtaking and close battles. This supports treating wake as a plausible race-state factor, not assuming a fixed penalty for every trailing boat.
- General planing-hull hydrodynamics identifies complex interactions among spray, wave breaking, ventilation, and flow separation. These studies provide mechanism context only; they do not quantify Japanese BOAT RACE wake penalties.
- Prior batches cover coupled first-turn scenarios (089), lateral start gaps (110), and phase-specific performance signatures (116). This batch adds the follower's *observed exposure* to a specific preceding boat's wake over later race phases.

### Observation design
1. If replay video is publicly accessible and can be processed without user uploads, annotate each visible boat's approximate position, heading/line, and phase.
2. Record wake source boat, follower boat, relative bearing/angle, approximate separation, overlap with visible wake corridor, and exposure duration; attach timestamp and confidence.
3. Distinguish direct wake crossing, sustained following within disturbed water, adjacent-lane exposure, and no visible exposure. Keep unknown separate from no exposure.
4. Record visible response separately: speed/position loss, steering-line change, spray/impact, or no discernible response. Do not infer speed loss from visual impression alone.
5. Separate wake exposure from the follower's own tactical choice, hull/engine performance, wind, and pre-existing position.
6. Do not assume the leader always harms the follower; wake may be avoided, crossed strategically, or become irrelevant depending on geometry and conditions.

### Validation gate
- Start with a small, manually auditable sample of replay footage and test annotation agreement between independent reviewers.
- Compare baseline race-phase / lane / relative-position model with and without wake-exposure features on identical races.
- Use race-grouped and time-ordered holdouts to prevent frames from the same race leaking across train/test.
- Include negative controls by shuffling wake-source identities and exposure timestamps within race.
- Report video coverage, occlusion, annotation reliability, and missingness; do not label unavailable footage as zero exposure.
- Require reproducible improvement in intermediate position/speed outcomes and downstream calibrated finish-order probabilities before considering use.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 128 validation warning
The official source supports the qualitative existence of wake effects, not their size or universal direction. Video-based exposure labels are observational and may be confounded by line choice and boat speed. Do not add a blanket penalty to trailing boats or claim causal effects without stronger measurement.


## Batch 129 — Model overlapping wake fields from multiple boats and ambient waves

### Research question
When a boat encounters disturbed water, can the observed effect be explained by the superposition and timing of wakes from multiple boats plus ambient waves, rather than attributing the response to a single leader?

### Evidence and rationale
- Experimental work on planing-boat wakes identifies distinct divergent and transverse wave components and measures their spatial and temporal evolution. This supports treating wake as a changing field, not a static corridor.
- Hydrodynamic studies report that wake shape and amplitude depend on speed, hull, depth, and channel constraints; interactions and interference can therefore vary with geometry and timing.
- Batch 128 records follower-specific exposure to an identified wake source. Batch 129 adds overlapping sources and ambient-wave context, without assuming linear superposition or a fixed additive penalty.

### Observation design
1. Where replay video permits, identify multiple plausible wake sources for each follower and retain source identity, timestamp, approximate direction, separation, and confidence.
2. Record whether visible wave fronts appear to overlap, cross, reinforce, or partially cancel; use an explicit uncertain/occluded category when visual evidence is insufficient.
3. Record ambient wave state before the local encounter and distinguish it from waves plausibly generated by racing boats.
4. Track the follower's line, heading, and position before and after the encounter. Do not infer speed loss or force from visual appearance alone.
5. Keep source-specific exposure, combined exposure, and observed response as separate variables; do not collapse them into one hand-scored penalty.
6. Treat wake interactions as potentially nonlinear and phase-dependent. Avoid assuming that two wakes simply add or cancel by a fixed formula.

### Validation gate
- Begin with a small, auditable replay sample and assess inter-rater agreement for source attribution and overlap labels.
- Compare baseline race-phase / position / ambient-water model, Batch 128 single-source exposure, and multi-source overlap features on identical races.
- Split by whole race and by date; prevent frames from one race leaking into both training and test sets.
- Use negative controls that shuffle source identities and encounter times within race, and compare against unrelated visible surface disturbances.
- Report visibility, camera angle, occlusion, annotation reliability, and coverage; missing video must remain unknown, not zero exposure.
- Require replicated out-of-sample gains in intermediate race-state prediction and calibrated finishing-order probabilities before considering ticket-level evaluation.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 129 validation warning
Published planing-boat and ship-wake experiments provide physical context but do not directly quantify effects in six-boat Japanese hydroplane races. Visual overlap is not proof of hydrodynamic reinforcement or cancellation. Treat annotations as uncertain observational features and require independent validation.


## Batch 130 — Observe turn-entry yaw, roll, and line stability as a coupled maneuver signature

### Research question
Can observable turn-entry and turn-exit motion—especially heading change, heel/roll, and lateral line deviation—provide information about maneuver execution beyond a single exhibition turn-time or finishing position?

### Evidence and rationale
- Research on planing-hull maneuverability models turning and zig-zag responses with coupled degrees of freedom; model behavior depends on speed, hull geometry, loading, and rudder input. This supports a coupled-motion framing rather than treating heading and roll as independent scores.
- Reviews of high-speed craft maneuvering describe coupling among yaw, roll, sway, and trim, while also noting limited generalizable experimental data for some stability characteristics.
- Batches 110, 114, and 116 cover start-gap tactics, approach geometry, and phase-specific performance. Batch 130 focuses specifically on observable maneuver execution through the turn: entry, apex, and exit.

### Observation design
1. If replay footage is available with a sufficiently stable camera view, annotate each boat's approximate heading/trajectory at turn entry, apex, and exit.
2. Record visible heel/roll direction and magnitude only with a calibrated or repeatable visual reference; otherwise use coarse categories and low confidence.
3. Measure line deviation and recovery: entry width, apex position, exit drift, and time/frames to resume a stable heading.
4. Separate maneuver outcome from maneuver quality: a wide line may be tactically intentional, and a tight line may still lose speed or position.
5. Include initial speed proxy, relative position, lane, wave/wake exposure, and venue geometry as confounders; do not infer actual speed from pixel displacement without camera calibration.
6. Keep racer-specific repeatability separate from boat/motor and venue effects. Do not label a single unusual turn as a stable racer trait.

### Validation gate
- Establish camera calibration, frame rate, viewing angle, and annotation repeatability before extracting numeric motion features.
- Compare baseline race-phase / position / exhibition model with and without turn-motion features on the same race set.
- Split by whole race, venue, and time; guard against leakage from multiple frames of one maneuver.
- Use negative controls such as shuffled boat identities and shifted maneuver timestamps.
- Evaluate intermediate outcomes first (position change, line stability, recovery duration), then calibrated finishing-order probabilities and ticket outcomes.
- Require independent video annotation and replication across venues; report visibility and missingness.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 130 validation warning
General planing-hull maneuverability research does not directly describe Japanese six-boat hydroplane racing craft. Apparent heel and trajectory are affected by camera perspective and tactical choice. Do not infer hidden forces, speed, or racer skill from uncalibrated video.


## Batch 131 — Treat propeller operating regime, ventilation, and cavitation as distinct performance mechanisms

### Research question
Can race-boat performance changes be linked to propeller operating regime and intermittent loss of thrust, rather than attributing all acceleration differences to motor condition or racer ability?

### Evidence and relevance
- A Japanese Society of Naval Architects paper indexed by J-STAGE reports full-scale racing-boat propeller design and testing, including tests at the Kiryu racing site and cavitation-tunnel comparisons. Its abstract reports that performance differences depended on the prescribed design conditions; this is unusually direct evidence involving racing boats, though it is not a modern six-boat race prediction study.
- Recent experimental/numerical work on high-speed planing craft describes ventilation (air entering the propeller region) and cavitation (vapor cavities caused by local pressure reduction) as different multiphase phenomena that can reduce propulsive efficiency.
- Batch 087 and 112 cover motor lifecycle and parts replacement; Batch 116 covers phase-specific boat performance. Batch 131 adds propeller/water interaction as a separate mechanism, not another generic motor score.

### Observation and data design
1. Preserve official propeller/setup records and any documented maintenance or replacement event with effective date; never infer propeller specification from race outcome.
2. Separate confirmed propeller configuration from suspected operating symptoms. Do not label cavitation or ventilation from ordinary race video unless diagnostic evidence supports it.
3. Where video or telemetry exists, record phase-specific acceleration anomalies, spray/air ingestion indicators, vibration/noise only if actually measured, and recovery timing with source and confidence.
4. Treat propeller behavior as an interaction among setup, load, speed, trim, water state, and maneuver phase; do not assume a configuration is universally superior.
5. Separate propeller effects from motor output, hull condition, racer throttle/steering decisions, and wake exposure.
6. Maintain missing/unknown categories; public race records alone may not reveal propeller operating state.

### Validation gate
- First determine whether reliable public or project data expose propeller configuration, setup changes, or diagnostic measurements for a meaningful sample.
- Compare baseline model, baseline plus verified setup metadata, and baseline plus verified operating-state observations on identical races.
- Use time-ordered and venue-blocked holdouts; group all observations from a race together.
- Test whether candidate features improve intermediate phase-specific performance predictions before finish-order probabilities and ticket outcomes.
- Use negative controls such as shuffled setup-change dates and unrelated race phases.
- Report data coverage, uncertainty, and confounding; require replicated out-of-sample improvement before adoption.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 131 validation warning
The J-STAGE study is directly relevant to racing-boat propeller design but does not establish that cavitation or ventilation can be detected reliably from public replay footage, nor that these mechanisms explain any particular prediction miss. Do not convert theoretical plausibility into an unverified racer or motor penalty.


## Batch 132 — Track equipment-generation cohorts and the 2025 modified cavitation-plate rollout

### Research question
Can documented motor hardware-generation changes explain shifts in turning stability or race outcomes, and how can the rollout be separated from venue, motor-number, racer, and calendar-time effects?

### Direct official evidence
- The Japan Motor Boat Racing Association announced a modified cavitation plate intended to improve turning stability and help prevent capsizing/falling accidents.
- The official notice states that introduction began at BOAT RACE Karatsu on 2025-09-05 and would proceed sequentially at venues when new motors were introduced.
- The stated development history includes research beginning in FY2019, prototype testing in simulated races, and an assessment that the modified rear corner shape improved turning stability without impairing running performance.
- This is a documented equipment intervention, not merely a theoretical hydrodynamic hypothesis. However, the official announcement does not itself establish a measurable betting-prediction effect.

### Data design
1. Build a venue-by-date hardware cohort table: old/new motor generation, confirmed first-use date, transition window, and evidence source.
2. Do not assume all motors at a venue changed on the same day; use individual motor or installation records where available. If only venue-level timing is known, mark cohort assignment as uncertain.
3. Record motor number, racer, race date, venue, course, weather/water state, and any known maintenance/parts replacement.
4. Separate pre-rollout, transition, and post-rollout periods. Exclude ambiguous transition observations from the primary comparison or model them explicitly.
5. Keep turning-stability outcomes (turn loss, line deviation, capsize/incident flags where officially recorded) separate from finishing rank and odds.
6. Treat the modified plate as a hardware-generation indicator, not as a motor-quality score or guaranteed performance advantage.

### Validation gate
- First collect official rollout dates and confirm coverage across venues; do not extrapolate Karatsu's start date to every venue.
- Use event-study / staggered-adoption comparisons with venue and calendar-time controls where data permit.
- Compare like-for-like race phases and control for racer, course, motor lifecycle, weather, and concurrent rule/equipment changes.
- Use pre-trend checks and negative-control outcomes unlikely to be affected by turning stability.
- Report transition uncertainty, venue coverage, incidents and sample sizes; account for rare-event uncertainty.
- Require replicated out-of-sample improvement in race-state or calibrated finish-order predictions, followed by ticket-level evaluation, before adoption.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 132 validation warning
The official source supports the intended design effect and staged rollout, not a quantified causal effect on finish order or betting return. Staggered rollout may be confounded by venue motor replacement schedules and time trends. Do not code all post-2025 races as modified-hardware races.


## Batch 133 — Separate propulsive thrust margin from hull resistance across race phases

### Research question
Can phase-specific acceleration and speed maintenance be understood as the balance between available propulsive thrust and hull/water resistance, rather than treating straight-line speed or motor rating as a single ability measure?

### Evidence and rationale
- A Japanese study specifically on racing-boat propellers tested full-scale craft and compared propeller designs at the Kiryu racing site. Its results show that performance differences depended on design and operating conditions; one design's advantage in cavitation-tunnel tests did not automatically produce a remarkable full-throttle speed difference in every full-scale comparison.
- General planing-craft engineering describes the balance between thrust and resistance and notes that planing attitude and wetted geometry change with speed. These mechanisms are relevant context but are not direct measurements of current Japanese race boats.
- Batch 131 addresses propeller operating regime and ventilation/cavitation; Batch 116 separates launch, straight, turn, and exit signatures. Batch 133 adds the *net thrust margin* concept: a boat accelerates only when effective thrust exceeds resistance, and the margin can change by phase and operating state.

### Observation and data design
1. Treat net thrust margin as latent unless thrust, torque, RPM, and speed are directly measured; public finish results alone cannot identify it.
2. Where telemetry exists, preserve synchronized thrust/torque/RPM/speed channels, calibration, sampling rate, and missingness.
3. Where only official exhibition and race observations exist, use phase-specific performance proxies (e.g., acceleration or speed retention) without labeling them as thrust or resistance.
4. Separate propeller configuration, motor lifecycle, hull/setup condition, load, trim, water state, and racer control as possible contributors.
5. Model straight acceleration, sustained straight running, turn entry, and turn exit separately; resistance and effective propulsion need not have the same relative importance in each phase.
6. Avoid comparing raw speed proxies across venues or camera perspectives without calibration and a common measurement definition.

### Validation gate
- Audit whether any synchronized telemetry or reliable setup records are available before attempting physical parameter estimation.
- Compare baseline phase-specific performance model with models adding verified propulsion/setup metadata, using identical race samples.
- Use time-ordered and venue-blocked holdouts; group observations by race and boat.
- Test calibration and measurement repeatability; use negative controls such as shuffled telemetry timestamps and unrelated phases.
- Evaluate intermediate acceleration/speed-retention predictions first, then calibrated finishing-order probabilities and ticket-level outcomes.
- Require replicated out-of-sample gains and sufficient settled races before adoption.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 133 validation warning
The thrust-resistance framework is physically sound, but current public race data do not directly measure net thrust margin. Do not estimate thrust or hull resistance from finishing time alone, and do not infer a weak motor from poor speed without controlling for racer input, propeller, trim, load, and water conditions.


## Batch 134 — Encode first-turn approach geometry as measurable venue features

### Research question
Can static first-turn geometry explain venue-specific differences in how much room each course has to approach and execute the opening turn, beyond a generic venue label or historical course win rate?

### Evidence and rationale
- Official Toda venue material documents a narrow overall water width, a narrower home-side width near the first mark, and a deliberately offset first turn mark. It describes how this layout changes the approach path and constrains turning space.
- BOAT RACE's own educational material explains the geometric path-length difference between an inside lane that must angle toward an offset first mark and an outer lane with a straighter approach. This is a venue-geometry mechanism, not simply a statistical "Toda bias".
- Official Tamagawa and Shimonoseki venue materials provide other examples of venue-specific first-mark width and water-layout dimensions. These sources support recording actual dimensions, but not assuming one dimension has a universal linear effect on results.

### Data design
1. Create a versioned venue-geometry registry with source URL, document date, effective date, measurement definition, units, and confidence for each field.
2. Capture separately: water width at the start line, home-side width at first mark, back-side width at first mark, first-mark offset relative to the second mark/shoreline, and any published approach or pit-to-mark distances.
3. Preserve the original diagram or source measurement; do not infer a missing dimension from a low-resolution map or a third-party ranking.
4. Derive lane-specific approximate approach-path geometry only when the course diagram and measurement anchors support it. Store assumptions and uncertainty alongside the derived value.
5. Keep static geometry distinct from dynamic water depth, water level, current, wind, and temporary course configuration.
6. Model interactions with actual entry course, start timing/gap, racer turning profile, motor/propulsion phase signature, and race state. Do not use a venue-wide geometry score as a blanket penalty or advantage for a lane.
7. Version geometry changes after construction, mark relocation, or operational changes; do not silently apply current geometry to historical races.

### Validation gate
- Audit official measurement coverage and definition consistency across all 24 venues before building a complete registry.
- Compare baseline venue/course model with models adding verified geometry features on the exact same races.
- Use venue-held-out and time-ordered validation to test transfer, alongside within-venue comparisons where sufficient data exist.
- Test physically motivated interactions (geometry × entry course; geometry × start gap; geometry × turning signature) rather than searching many arbitrary venue-feature combinations.
- Use negative controls such as shuffled venue geometry assignments and geometry values shifted to unrelated venues.
- Report source coverage, measurement uncertainty, missingness, and sample sizes; partial coverage must not be represented as a complete 24-venue map.
- Require replicated out-of-sample gains in calibrated finish-order probabilities and ticket-level evaluation before adoption.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 134 validation warning
Published venue descriptions often combine dimensions, operating advice, and retrospective course statistics. Treat the physical dimensions as source facts only when explicitly measured; treat claims about which tactics are favored as hypotheses to test. A narrow first-mark width or offset does not by itself prove a particular course has a higher or lower win probability.


## Batch 135 — Quantify trailing-wake exposure by boat, phase, and encounter geometry

### Research question
Can the effect of a preceding boat's wake be represented as a time-local exposure measurement, rather than a generic statement that following boats are disadvantaged?

### Evidence and rationale
- A Japanese naval-architecture study specifically examines small racing-boat motion under steady wind, trailing waves generated by a preceding boat, and the superposition of wind and wake disturbances. It reports that combined disturbances can produce materially different motion/safety outcomes from considering one disturbance alone.
- Batch 089 already treats the first turn as a coupled six-boat state and recognizes wake-related interference. Batch 135 adds a measurement layer: which boat was exposed to which preceding boat's wake, at what phase, for how long, and under what relative geometry.
- The study concerns boat motion and safety, not betting prediction or a validated finish-order effect. It motivates a measurable hypothesis, not a fixed wake penalty.

### Observation and data design
1. If suitable synchronized video is available, track each boat's approximate position and heading over time; retain frame rate, camera perspective, calibration method, and tracking confidence.
2. Define candidate exposure intervals when a boat follows another within a geometrically plausible wake corridor. Store leader-follower identity, relative distance, lateral offset, relative speed, encounter duration, and race phase.
3. Separate direct wake crossing, sustained following in a wake corridor, side-by-side overlap, and no plausible exposure. Do not infer wake contact solely from boats being close.
4. Treat wake intensity as latent unless surface disturbance is directly measurable; use exposure geometry as a proxy and label it accordingly.
5. Record wind direction/speed and local water state at the same time where available, because wake and ambient disturbances may interact.
6. Separate exposure to a specific boat from generic congestion and from a racer's own steering/throttle response. A boat may choose to leave a wake corridor, so exposure is partly endogenous.
7. Do not infer exposure from final finishing order or use post-outcome video annotations as pre-race inputs. This is an in-race state feature only when the forecast task explicitly updates after the relevant frames.
8. Preserve missing video, occlusion, camera cuts, and uncertain boat identity as missing/low-confidence observations; never fill them with assumed exposure.

### Validation gate
- First test whether public replay footage offers sufficient frame rate, stable camera coverage, and consistent boat visibility to track trajectories for a representative multi-venue sample.
- Manually annotate a blinded subset to estimate tracking and wake-corridor classification agreement before automated extraction.
- Compare baseline race-state model, baseline plus relative-position features, and baseline plus wake-exposure proxies on identical races and forecast cutoffs.
- Use race-grouped, time-ordered, and venue-held-out validation; prevent frames from one race leaking across train/test partitions.
- Test wind × wake-exposure interactions only with synchronized observations and pre-specified hypotheses.
- Use negative controls such as time-shifted trajectories, reversed leader-follower assignments, and randomized lateral offsets.
- Evaluate intermediate motion/position predictions first, then calibrated finishing-order probabilities and ticket-level outcomes. Report video coverage, tracking uncertainty, and selection bias from races with usable footage.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 135 validation warning
The cited study supports the physical relevance of combined wind and trailing-wave disturbances, but does not quantify wake exposure for modern Japanese six-boat races or establish a universal performance penalty. Video geometry is not a direct measurement of wake height or force. Do not apply a fixed penalty to a racer merely because another boat is ahead.


## Batch 136 — Treat displayed start timing as rounded measurement, not exact latent launch time

### Research question
How should the model handle hundredth-second displayed ST values when tactical conclusions depend on small differences between neighboring boats?

### Official evidence
- BOAT RACE's official guide explains that the flying-start window is defined relative to the official clock and that start exhibition timing has no race-penalty consequence; exhibition course and timing can differ from the actual race.
- The official rule material describes start adjudication with slit photographs and specifies a reference edge of the slit line for judgement. The public displayed ST is conventionally expressed to hundredths of a second.
- These are distinct data products: a rounded displayed ST statistic, an official start/false-start adjudication record, and a high-resolution image used by officials. They must not be treated as interchangeable precision measurements.

### Data design
1. Store the original displayed ST string/value and its stated decimal precision; do not manufacture extra decimal places.
2. Represent a displayed hundredth-second value as an interval consistent with rounding (subject to the source's documented convention), rather than as an infinitely precise point.
3. Keep official F/L status and adjudication outcome in separate fields from the displayed numeric ST.
4. Keep start-exhibition ST separate from race ST; record the actual entry course and the source timestamp for each.
5. When constructing adjacent-boat ST gaps, propagate interval uncertainty. If the intervals overlap, classify the gap as unresolved rather than asserting a precise ordering.
6. Avoid universal one-hundredth-second tactical thresholds. Test candidate gap thresholds as uncertain, context-dependent features and control for course, start formation, racer, venue, and race grade.
7. Preserve missing values and source-specific formatting; do not convert blank, F, L, or other nonnumeric statuses into numeric zero.

### Validation gate
- Audit the exact precision and rounding conventions of each source before merging ST data.
- Compare point-value gap features with interval-aware gap probabilities on identical historical races.
- Evaluate calibration of predicted ST distributions and adjacent-boat ordering, not only correlation with displayed ST.
- Use time-ordered and venue-held-out validation; group all six boats from one race together.
- Run sensitivity checks under plausible rounding intervals and remove races with ambiguous source precision.
- Use negative controls such as randomized hundredth-second rounding and shuffled boat labels.
- Report the fraction of adjacent gaps that remain unresolved after precision is accounted for.
- Require replicated out-of-sample improvement in calibrated race-state and finish-order predictions before adoption.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 136 validation warning
The official source supports the distinction between start rules, exhibition, and adjudication; it does not prove a particular statistical rounding model for every third-party data feed. Confirm each feed's actual formatting before applying interval conversion. Do not treat the public ST decimal as the exact timestamp of bow-line crossing.


## Batch 137 — Preserve photo-finish adjudication and near-tie label uncertainty

### Research question
How can the research dataset distinguish an authoritative official finishing order from rounded elapsed-time fields when two boats finish too closely for the displayed time to express their separation?

### Evidence and rationale
- Official venue guidance explains that close finishes may be decided by photo-finish review. This means the authoritative order can depend on adjudication evidence finer than the precision of ordinary public timing displays.
- Batch 123 adds finish-time differences as a secondary measure of closeness. Batch 137 addresses a different issue: the reliability and provenance of the *outcome label* itself when the finish is extremely close.
- The official result is the settlement target; rounded time values are supporting measurements and must not override the adjudicated order.

### Data design
1. Preserve the official settled finishing order and settlement status as the primary outcome label, with source URL, retrieval time, and any later correction/version.
2. Store displayed race time and precision separately from official rank; never reconstruct the rank by sorting rounded times.
3. If an official photo-finish notice, image, or adjudication flag is available, record its existence and reference, but do not infer an unreported margin or manually overrule the official result.
4. Add a near-tie/label-review flag only when supported by an official notice or a defensible documented timing-resolution rule. Otherwise keep closeness as an uncertain secondary indicator.
5. Separate photo-finish review from false-start adjudication, withdrawals, accidents, and dead heats or other special settlement cases; each has a different effect on the target and ticket settlement.
6. When joining independent result feeds, reconcile official rank and settlement status first. Preserve conflicting source values for audit rather than silently selecting the most convenient one.
7. For model training, use the official settled rank as the categorical target. Do not use displayed rounded time as a pseudo-exact continuous margin unless measurement precision and definition are documented.

### Validation gate
- Audit official-result correction history and the availability of photo-finish flags or images across venues and years.
- Measure disagreement rates between official settled order and independently mirrored result feeds, especially in near-tie cases.
- Compare models trained on official rank labels with any candidate timing-derived labels only on identical races; official rank remains the reference standard.
- Exclude unresolved or unsettled cases from ticket ROI evaluation until settlement is authoritative; report exclusions separately.
- Use a blinded audit sample to verify that near-tie flags are reproducible and do not leak post-race adjudication into pre-race features.
- Test whether near-tie frequency predicts uncertainty in secondary timing measures, not whether it changes the official outcome.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 137 validation warning
The source confirms that photo-finish decisions can matter in close races, but it does not provide a universal numeric threshold for a near tie or imply that public replay images have official adjudication resolution. Never derive a precise physical gap from rounded times or unofficial video. The settled official result remains the ground truth for model evaluation and betting settlement.


## Batch 138 — Separate clock-time adaptation from named meeting time bands and race-program selection

### Research question
Does actual local clock time change race conditions or racer/motor performance, and can that be distinguished from venue identity, race number, program strength, and the selection of which races are scheduled in morning/day/night bands?

### Evidence and rationale
- The official BOAT RACE guide notes that daytime and post-sunset races can differ in ambient temperature, visual reference points for starting, lighting, and how surface waves appear to racers. This supports treating time-linked operating conditions as potentially relevant, but does not quantify their independent effects.
- A recent all-race descriptive aggregation reports different inside-course win rates across morning, day, and night groups, while also showing substantial differences among venues within the same band. Its authors caution that venue composition and event scheduling confound the raw time-band comparison.
- The same aggregation notes that summer twilight schedules and midnight events make broad labels imperfect proxies for actual sunlight and clock time. Therefore, "night race" is not a single physical condition.

### Data design
1. Preserve scheduled start time and actual start time separately, in venue-local time; retain date, race number, and any delay/postponement.
2. Derive continuous solar variables where location/date/time support them: minutes relative to sunset, solar elevation, and civil-twilight status. Keep these separate from administrative labels such as morning/day/night/midnight.
3. Record actual ambient temperature, humidity, wind, visibility/lighting conditions, and water-state observations at the closest valid timestamp; do not use a broad time-band label as a substitute for measured weather.
4. Store venue lighting configuration and documented upgrade/maintenance effective dates only where official records exist. Do not assume all night venues have identical illuminance, color temperature, glare, or shadow conditions.
5. Keep race number, grade, series stage, seeded/program category, racer class, and lineup strength as separate covariates because event scheduling can make later races systematically different.
6. Distinguish within-venue comparisons across different clock times from between-venue comparisons across named time bands. Prefer matched or stratified comparisons within the same venue, race number/grade/program structure, season, and comparable weather.
7. Model racer-specific night/day adaptation only with adequate repeated observations and partial pooling; do not infer a stable trait from a small number of night starts.
8. Preserve time-varying conditions and update cutoffs; a forecast at morning card publication cannot use the actual sunset, weather, or lighting observations measured later unless it is explicitly a later forecast stage.

### Validation gate
- Audit exact start-time availability, timezone handling, schedule revisions, and environmental sensor timestamps.
- Compare a venue/race-program baseline with models adding continuous clock/solar variables, measured environmental variables, and documented lighting configuration in staged increments.
- Use within-venue matched comparisons and venue-held-out validation; include season and calendar-time controls.
- Test whether clock-time features add predictive value after controlling for venue, race number, grade, lineup strength, weather, and water state.
- Check calibration and subgroup stability for morning, twilight, post-sunset, and midnight periods; avoid treating low-sample groups as reliable.
- Use negative controls such as shuffled start times within venue-date and solar variables assigned to the wrong date/location.
- Report sample coverage, schedule/lighting documentation, uncertainty, and the amount of overlap between time groups.
- Evaluate calibrated finishing-order probabilities and fixed-ticket hit rate/ROI on identical settled races; no adoption based only on descriptive inside-win-rate differences.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 138 validation warning
The official guide describes plausible operational differences, and descriptive aggregates show time-band associations, but neither isolates a causal lighting or clock-time effect. Named time bands are strongly entangled with venue, season, race number, grade, and program selection. Do not add a blanket night bonus to inside boats or a night penalty to outside boats.


## Batch 139 — Measure wind gustiness and short-window variability separately from mean wind

### Research question
Does short-duration wind fluctuation near the start and first turn add information beyond the mean wind vector and periodic snapshots already covered in Batches 086 and 113?

### Evidence and rationale
- The Japan Meteorological Agency distinguishes instantaneous wind from a 10-minute mean and describes natural surface wind as turbulent, with rapid fluctuations in both speed and direction (gusting).
- A Japan Meteorological Agency research paper on surface observations defines gust events using short-window wind speed relative to the preceding 10-minute mean, demonstrating that a single mean value can conceal materially different short-duration behavior.
- Meteorological measurement guidance commonly distinguishes a 3-second gust from a 10-minute mean, but sampling and reporting conventions vary. These definitions cannot be assumed for venue sensors unless metadata confirms them.
- This batch is distinct from Batches 086 (time-stamped snapshots and mean-vector evolution), 113 (course-relative wind direction), and 122 (spatial differences between sensor positions): it focuses on the *distribution and volatility within a short observation window*.

### Data design
1. Preserve raw wind samples where available, including sampling frequency, averaging interval, sensor response, height, location, calibration, and timestamp.
2. Keep 10-minute mean speed/direction, short-window maximum (with explicitly defined averaging duration), gust factor, standard deviation, coefficient of variation, and directional variability as separate fields.
3. Calculate gust factor only when numerator and denominator use compatible, documented periods and units; do not mix instantaneous peak, 3-second mean, and 10-minute mean without recording the definitions.
4. Derive course-relative gust components only after transforming each short-window vector into the venue/course coordinate system; retain the original north-referenced vectors.
5. Align the measurement window to forecast cutoff, start, and first-turn phase separately. Do not use post-start gust observations in a pre-start forecast.
6. Record whether a sensor reports only threshold-exceeding gusts or maxima at fixed intervals; missing gust reports must not be interpreted as zero gustiness.
7. Treat sensor-site gustiness as a proxy for conditions experienced by boats unless sensor placement and exposure are shown to represent the race surface.
8. Test interactions with course, start formation, boat heading, and spatial sensor position only where sample size supports them; do not assign a universal penalty to outer or inner lanes.

### Validation gate
- Audit venue sensor sampling/reporting definitions and whether high-frequency raw data are archived; a published mean wind figure alone is insufficient for volatility features.
- Compare baseline model, baseline plus mean wind vector, and baseline plus short-window gustiness features on identical races and forecast cutoffs.
- Validate intermediate prediction of short-window wind behavior before testing race-state and finishing-order probabilities.
- Use time-ordered and venue-held-out validation; account for sensor height, exposure, missing gust reporting, and weather-regime differences.
- Run sensitivity analyses across documented gust durations and averaging windows; do not select the best window on the final holdout.
- Use negative controls such as shuffled timestamps, randomized gust windows, and wind features measured after the prediction cutoff.
- Report coverage, sensor comparability, uncertainty, and whether any gain persists after mean wind, course-relative direction, and venue are controlled.
- Evaluate calibrated finishing-order probabilities and ticket-level hit rate/ROI on identical settled races before adoption.
- No project-specific predictive gain is established; no production change is authorized.

### Batch 139 validation warning
Meteorological evidence establishes that gusts and mean wind are different measurements, not that gustiness improves boat-race predictions. Wind stations may be distant from the water or use incompatible averaging conventions. Do not infer gusts from a single mean-wind reading, and do not interpret missing gust data as calm conditions.


## Batch 140 — Track rainfall onset, intensity, and accumulated wetting as distinct time-varying inputs

### Research question
Does the timing and pattern of rainfall near a race provide information beyond a simple rain/no-rain flag or daily precipitation total, and can any effect be separated from wind, visibility, and venue water conditions?

### Evidence and rationale
- The Japan Meteorological Agency defines precipitation over explicit accumulation windows and provides analyzed rainfall at 1 km grid resolution, updated every 30 minutes; its rapid-update product uses 10-minute updates. This allows local, time-aligned rainfall history to be reconstructed more precisely than a daily weather label.
- The JMA notes that localized heavy rain can develop over a short period and affect a limited area, so a distant station or daily total may miss the rainfall actually occurring at a venue.
- BOAT RACE's official educational material describes the 24 venues as having different water types (seawater, freshwater, brackish water) and discusses water properties as relevant environmental context. It does not establish a quantified race-performance effect of rainfall or prove that rainfall measurably changes salinity during a meeting.
- Batch 138 covers clock-time/daylight and schedule confounding; Batch 139 covers wind gustiness. Batch 140 adds precipitation's own onset/intensity/accumulation trajectory, while keeping any resulting water-surface change as an unverified downstream hypothesis.

### Data design
1. Preserve precipitation source, grid/station location, observation timestamp, accumulation window, units, quality flags, and retrieval timestamp.
2. Keep separate fields for current 10-minute rainfall, rolling 30/60-minute totals, prior 3/6-hour accumulation, event onset time, duration, peak intensity, and time since rain stopped.
3. Use venue-local grid cells and nearby gauges; do not treat a regional forecast or distant airport station as a direct observation at the race surface.
4. Distinguish observed rainfall from forecast rainfall and ensure each forecast stage uses only information available at its cutoff.
5. Align rainfall windows separately to exhibition, start, and first-turn time. Do not let later rainfall leak into earlier predictions.
6. Keep rain/no-rain, rainfall intensity, accumulation, and change-of-state indicators separate; a dry interval after rain is not equivalent to a venue that remained dry.
7. Record concurrent wind, temperature, humidity, visibility, and measured water-state variables separately. Do not infer salinity, water density, wave height, or surface friction from rainfall alone.
8. If water conductivity/salinity, turbidity, or other water measurements exist, retain them as independently measured variables with location and calibration; otherwise leave those mechanisms unobserved.
9. Model interactions with venue water type and drainage/exposure only when supported by venue-specific records. Do not assign a universal rain penalty or lane bias.

### Validation gate
- Audit whether high-resolution historical rainfall can be aligned to race start times and whether the venue is covered by a representative grid/gauge.
- Compare baseline model, baseline plus conventional weather, and baseline plus time-resolved rainfall features on identical races and prediction cutoffs.
- Use within-venue, same-season comparisons and venue-held-out validation; control for wind, visibility, time of day, race number, and event program.
- Test rainfall onset and cessation separately from accumulated amount; pre-register plausible windows to avoid searching many arbitrary intervals.
- Use negative controls such as rainfall shifted to a different hour/day or assigned from a distant unrelated grid cell.
- Report grid/gauge distance, missingness, update latency, accumulation-window definitions, and uncertainty.
- Evaluate intermediate environmental-state prediction first, then calibrated finishing-order probabilities and ticket-level hit rate/ROI on identical settled races.
- Require replicated out-of-sample improvement before adoption; no project-specific predictive gain is established and no production change is authorized.

### Batch 140 validation warning
JMA sources establish how rainfall can be measured and how localized events can be missed by coarse summaries; BOAT RACE material establishes venue water-type differences. Neither source proves that rainfall changes a specific venue's race outcomes through salinity, water density, wave state, or boat handling. Treat these as hypotheses requiring direct measurements, not automatic feature effects.


## Batch 141 — Separate solar glare, direct/diffuse radiation, and water-surface viewing geometry

### Research question
Can direct sunlight and reflected glare create race-specific visibility or visual-tracking conditions that are not captured by clock time, broad weather labels, or sunshine duration alone?

### Evidence and rationale
- JMA surface-observation documentation lists sunshine duration, global solar radiation, and visibility as distinct observed elements, and describes the instruments and observation arrangements. This supports keeping radiation and visibility as separate measurements rather than treating them as interchangeable.
- JMA publishes direct and diffuse solar-radiation data for selected stations, with documented observation times and quality/missing-value conventions. These are potential environmental proxies, but station coverage is sparse and does not directly measure glare at each boat-race venue.
- BOAT RACE official material describes venue water surfaces and differences in surrounding environments. It supports venue-specific geometry as relevant context, but does not quantify glare effects on racers or prove a lane advantage.
- Batch 138 addresses clock-time adaptation and schedule confounding. Batch 141 focuses on the physical illumination field and its geometry; clock time is only a coordinate for solar position, not the explanatory feature itself.

### Data design
1. Retain direct solar radiation, diffuse solar radiation, global solar radiation, sunshine duration, cloud cover, and visibility as separate variables with source, timestamp, units, quality flags, and station/grid distance.
2. Compute solar elevation and azimuth from race venue coordinates and exact race timestamp; retain the raw timestamp and calculation convention.
3. Where the course layout is documented, derive a venue-relative solar bearing and compare it with the direction of the main straight, start line, and first-turn viewing/approach axes. Do not infer racer eye direction or line-of-sight without evidence.
4. Treat reflected glare from the water as an unobserved mechanism unless a direct camera/sensor measure is available. Solar angle and radiation are proxies, not direct glare readings.
5. If official race video is available, evaluate image-based brightness clipping, contrast loss, and glare coverage only with fixed camera identity, exposure/white-balance metadata where possible, and a reproducible frame-sampling protocol. Do not interpret camera glare as proof that a racer experienced the same visual impairment.
6. Separate daylight level from direct-beam intensity and diffuse illumination. A bright overcast sky may have high diffuse light but little direct-beam glare; a low sun can have a different geometry at similar total radiation.
7. Align all features strictly to the forecast cutoff. Keep post-start images or later observations out of pre-race features.
8. Keep venue, season, cloud, rain, fog, visibility, wind, and race program as confounders or interaction terms only when sample size supports them.

### Validation gate
- First audit station coverage and temporal resolution for all 24 venues; record station distance and whether measurements are observed, interpolated, or modeled.
- Test whether solar-position and direct/diffuse-radiation variables add information beyond clock time, date/season, cloud, visibility, and conventional weather.
- Use within-venue and venue-held-out evaluation; compare same solar-angle ranges across different clock times/seasons where data permits.
- Pre-register a small set of physically motivated course-relative angle bands; avoid arbitrary angle-bin fishing.
- Use negative controls such as solar azimuth rotated to an unrelated direction or timestamps shifted to another race day.
- Evaluate calibration and finishing-order probability first, then ticket hit rate/ROI on identical settled races and prediction cutoffs.
- Require independent replication and measurable out-of-sample gain before adoption. No project-specific gain is established and no production change is authorized.

### Batch 141 validation warning
JMA data establish that radiation, sunshine duration, and visibility can be separately observed, but the cited station products do not provide direct per-venue water-glare measurements. BOAT RACE venue descriptions do not establish a measured glare effect on racer performance. Treat glare and racer visual impairment as hypotheses; do not assign a universal sunlight penalty or lane bias from solar angle alone.


## Batch 142 — Distinguish wave period and frequency structure from wave height and venue roughness labels

### Research question
When measurable water-surface oscillation exists, does its period/frequency structure explain boat response or turn stability beyond a single wave-height value, wind speed, tide phase, or a coarse “rough/calm” label?

### Evidence and rationale
- MLIT's NOWPHAS provides coastal wave observations including significant-wave conditions and period-band wave information, plus historical downloads. This demonstrates that wave conditions can be represented by more than one height number, but coverage is at coastal observation stations rather than all boat-race courses.
- Government hydrology documentation defines wave period as the time for a wave cycle to return to the same phase and describes wave height and period statistics separately. It also distinguishes maximum, significant, and mean-wave statistics; these are not interchangeable.
- Official venue descriptions show substantial differences in course environment: some venues are protected pool-like basins, while others are connected to coastal/tidal water or have local water-level and wave effects. These descriptions support venue-specific measurement and caution against applying offshore wave observations universally.
- Batch 100 covers intraday water-state transitions, Batch 122 covers spatial gradients, Batch 125 covers current direction/speed, Batch 126 covers depth/course geometry, and Batch 135 covers trailing wakes. Batch 142 isolates the temporal period/frequency signature of ambient surface motion, not current, local spatial variation, or another boat's wake.

### Data design
1. Preserve the exact sensor/station, coordinates, distance and bearing to the course, measurement method, timestamp, sampling window, quality flags, and missingness.
2. Keep significant wave height, maximum wave height, mean wave height, significant period, mean period, peak period, direction, and period-band energy as separate variables when available.
3. Do not infer wave period from wave height or a “rough water” description. If period is unavailable, record it as missing.
4. Treat NOWPHAS or offshore/coastal observations as external context only. Determine whether the station is hydraulically connected and representative of the actual competition surface before using it as a course-level feature.
5. For enclosed pools and freshwater venues, prefer direct course-side measurements or validated local observations; do not substitute distant coastal measurements.
6. If video-based surface tracking is attempted, use fixed camera calibration and frame timestamps to estimate surface-wave propagation only where spatial scale and perspective are known. Label wake-generated waves separately from ambient wind/tide-driven surface motion.
7. Where direction is available, represent wave direction relative to course axes and race phase; retain direction uncertainty and avoid treating circular direction as a linear scalar.
8. Align measurements to the forecast cutoff and keep pre-race ambient conditions separate from wave patterns created after boats begin racing.
9. Avoid overfitting period bands. Predefine a small set of physically motivated bands and test whether they add value beyond height, wind, tide/current, venue, and water-type features.

### Validation gate
- Audit which of the 24 venues have a direct, representative wave-period measurement; publish a coverage matrix before any modeling.
- Test the feature only on venues with defensible measurement provenance, then separately test transfer to other venues.
- Compare height-only, period-only, height-plus-period, and baseline environmental models on identical races and cutoffs.
- Use within-venue/time-block evaluation and venue-held-out tests; account for wind, current, tide, depth, water type, and course geometry.
- Use negative controls such as period series shifted by a day or from an unrelated station.
- Evaluate intermediate surface-state estimates, calibrated finishing-order probabilities, and ticket-level hit rate/ROI separately.
- Require replicated out-of-sample gain and sufficient coverage before adoption. No project-specific gain is established and no production change is authorized.

### Batch 142 validation warning
NOWPHAS and government wave definitions establish that period/frequency structure is measurable at suitable coastal stations; they do not establish that those stations represent boat-race courses. Venue descriptions are qualitative and cannot replace direct measurement. Do not assign a universal long-period/short-period penalty or infer a lane advantage without venue-specific, time-aligned evidence.


## Batch 143 — Separate ambient heat load (WBGT) from air temperature and test cumulative exposure cautiously

### Research question
Does a heat-load indicator combining humidity, radiant heat, and wind add predictive information beyond air temperature and humidity alone, and is there any measurable association with racer performance after accounting for race duration, venue, schedule, and selection effects?

### Evidence and rationale
- Japan's Ministry of the Environment defines outdoor WBGT using wet-bulb, globe, and dry-bulb temperatures, with weights 0.7, 0.2, and 0.1 respectively. This makes WBGT conceptually distinct from air temperature alone and explicitly includes humidity/evaporative cooling and radiant heat.
- The Ministry provides measured WBGT at 47 locations and estimated current WBGT at 794 locations; estimated values use air temperature, humidity, solar radiation, and mean wind. The site documents quality flags, missing data, and the possibility that local activity environments can be hotter or otherwise differ from the reference observation.
- JMA's AMeDAS network observes temperature, humidity, wind, and precipitation at many stations, providing possible component inputs and provenance checks.
- Sports heat consensus literature describes the importance of environmental heat load and hydration/recovery for prolonged exercise. Boat-race competition is not equivalent to prolonged endurance sport; this literature is only mechanistic background and does not establish a boat-race performance effect.
- Batch 138 covers clock-time confounding and Batch 141 covers radiation/solar geometry. Batch 143 adds a composite heat-load index and cumulative pre-race exposure, while retaining its component variables so that the composite does not hide which factor contributes.

### Data design
1. Store WBGT as measured, estimated, or forecast; never mix these without a source-type field. Retain the underlying wet-bulb/globe/dry-bulb or temperature/humidity/radiation/wind components where available.
2. Keep air temperature, relative humidity, mean wind, solar radiation, globe temperature, WBGT, and heat-alert categories as separate fields. Do not treat them as interchangeable.
3. Record station/grid location, distance to venue, timestamp, averaging window, quality flag, sensor method, and whether a value was imputed or modeled.
4. Create time-aligned snapshots for race start and pre-start windows; optionally calculate prior 1-, 3-, and 6-hour exposure summaries. Do not use later observations or a same-day future race's weather in earlier predictions.
5. Keep ambient venue heat separate from individual racer physiological state. Do not infer dehydration, fatigue, body temperature, hydration strategy, or health status from WBGT or race results.
6. Where publicly available, test whether repeated same-day starts under high heat are associated with altered performance, but distinguish cumulative exposure from race number, rest interval, event schedule, racer selection, and venue.
7. If racer-level physiological or hydration data are not lawfully and reliably available, do not create proxies that imply individual health state. Use only public, non-sensitive environmental data.
8. Include interactions only where pre-specified and supported by sample size; a universal heat penalty or age-specific heat penalty is not justified.

### Validation gate
- Build a coverage audit across all 24 venues for WBGT observations/estimates and the component meteorological data; document station distance and data quality.
- Compare baseline, baseline plus conventional weather, and baseline plus WBGT/component features on identical races and prediction cutoffs.
- Test whether WBGT adds value beyond its constituent variables, avoiding double-counting highly correlated features.
- Use within-venue, same-season and time-block validation, with venue-held-out testing where coverage permits.
- Separate first-race vs repeated-start contexts and control for race number, rest interval, class/program assignment, and event schedule.
- Use negative controls such as shifted WBGT timestamps and distant unrelated observation points.
- Evaluate calibration and finishing-order probabilities before ticket hit rate/ROI; require replicated out-of-sample improvement and sufficient venue coverage before adoption.
- No project-specific gain is established and no production change is authorized.

### Batch 143 validation warning
WBGT is a recognized environmental heat-load indicator, but the Ministry's values are reference-site measurements or modeled estimates, not direct measurements of every racecourse or any individual racer. Endurance-sport findings cannot be transferred directly to short boat races. Do not infer racer dehydration, fatigue, or health condition from ambient WBGT, and do not apply a generic hot-weather performance penalty without direct, replicated boat-race evidence.


## Batch 144 — Test ambient-air density as a possible motor-performance modifier, not a racer or motor rating

### Research question
Do temperature, station pressure, and water-vapour pressure combine into an air-density/oxygen-availability signal that explains any within-motor variation in performance, beyond the separate weather variables and existing motor/racer features?

### Evidence and rationale
- JMA surface observations include pressure, temperature, and humidity; its AMeDAS network provides high-resolution temperature/humidity and other weather observations, although coverage and station distance vary. Preserve the exact observation site and timestamp rather than assuming a venue-level measurement.
- Small internal-combustion-engine experiments report that atmospheric pressure and intake-air temperature can affect engine output; the direction and magnitude depend on engine design and operating conditions. This supports a testable mechanism, not a transferable numerical correction for regulated boat-race motors.
- Marine outboard service documentation explains that air density depends on temperature, pressure, and water-vapour content and can affect engine power. Manufacturer documentation is useful engineering context, but its stated magnitudes and operating assumptions must not be applied to boat-race engines without direct evidence.
- Batch 143 adds WBGT/heat-load; Batch 144 is deliberately different: it tests a possible engine-combustion pathway. Keep heat stress, radiant load, and racer physiology out of this feature.
- Sources: JMA surface observation and AMeDAS descriptions; an AFIT experimental thesis on a small fuel-injected two-stroke engine; marine outboard service documentation on atmospheric effects.

### Data design
1. Preserve raw station pressure, air temperature, relative humidity, dew point or vapour pressure, timestamp, station elevation, distance/direction from venue, quality flag, and source. Distinguish station pressure from sea-level-reduced pressure.
2. Derive moist-air density or dry-air partial pressure only when the required inputs and units are available. Store formula/version and raw inputs; do not silently substitute missing humidity or pressure.
3. Keep derived density separate from temperature, pressure, humidity, and WBGT. Because these variables are mathematically and physically correlated, do not treat them as independent evidence or add all of them indiscriminately.
4. Align observations to the prediction cutoff and start time; create a small predeclared set of windows (e.g. latest valid observation and prior 1-hour mean/range). Never use post-start observations.
5. Treat the engine/motor as a shared race-level mechanical system, not as an individual racer trait. Where serial number, allocation, maintenance/parts changes, and motor identity are available, retain them; do not assume all motors respond equally.
6. Separate potential combustion effects from hull drag, propeller/water interaction, cooling, fuel/mixture setup, engine temperature, and driver execution. Public weather data alone cannot identify these mechanisms.
7. Test interactions only with adequate data: air-density proxy × motor identity/maintenance state, venue, and race phase. Do not impose a universal weather-based motor ranking or adjust a motor's baseline rating from theory alone.

### Validation gate
- Audit coverage and representativeness of pressure/temperature/humidity observations at all 24 venues before feature construction.
- Compare baseline; baseline plus raw weather; baseline plus density proxy; and density proxy with motor/maintenance interactions on identical races and prediction cutoffs.
- Use within-motor repeated observations where motor identifiers are stable, while controlling for racer, venue, season, motor allocation, maintenance/parts changes, and opponent field.
- Hold out dates and venues; include negative controls such as shifted weather timestamps and unrelated distant stations.
- Evaluate intermediate motor-performance outcomes separately from finishing-order probabilities, ticket hit rate, and ROI. Check whether any apparent effect is stable across venues and motor populations.
- Require replicated out-of-sample gain, calibrated uncertainty, and sufficient data coverage before adoption. No project-specific gain is established and no production change is authorized.

### Batch 144 validation warning
The cited engine studies and outboard manuals establish only a plausible general engineering mechanism. They do not measure the specific regulated boat-race engine fleet, its calibration, or the magnitude of any race-day effect. Do not transfer reported horsepower percentages, infer an engine's actual intake conditions from a distant weather station, or use this feature to rank motors until direct, time-aligned boat-race evidence survives controlled out-of-sample testing.


## Batch 145 — Measure visible running attitude and hull-motion stability by race phase

### Research question
Can replay video provide repeatable observations of each boat's visible running attitude and motion stability, and do those observations explain performance beyond speed proxies, exhibition measurements, motor data, and phase-specific performance features?

### Evidence and rationale
- High-speed planing-craft engineering treats running trim, wetted geometry, lift, resistance, and dynamic stability as coupled quantities. Technical assessments describe how trim and resistance vary with speed and sea state; this supports measuring attitude as a physical state, not assuming that a visually high bow is always beneficial.
- Experimental work on hydrofoil-assisted craft measures trim angle, resistance, and vertical motion as separate outcomes. Its hull configuration differs from standard race boats, so it supports the measurement distinction only; its effect sizes and performance conclusions must not be transferred.
- Existing Batch 116 separates launch, straight, turn/exit, and repeatability; Batch 134 covers approach geometry. Batch 145 adds the boat's observable body attitude and short-term motion stability within those phases, rather than another speed or trajectory feature.
- Public replays may offer visual evidence, but camera angle, zoom, perspective, frame rate, compression, spray, occlusion, and tracking identity can make apparent angles unreliable. A camera view is not a calibrated side-on measurement.

### Data design
1. Define phase windows before annotation: launch/acceleration, straight, turn entry, apex, and turn exit. Record the timestamp/frame range and boat identity for every observation.
2. Annotate visible bow-to-waterline angle (apparent trim), pitch oscillation, roll/list where discernible, repeated fore-aft oscillation/porpoising, spray/ventilation-like visual events, and recovery after a disturbance as separate labels. Mark unobservable rather than guessing.
3. Separate image-plane apparent angle from true physical trim. Estimate true angle only where camera calibration, known reference geometry, and perspective correction are available; otherwise retain a qualitative or ordinal visual label.
4. Record camera ID/view, frame rate, resolution, zoom/pan, occlusion, visibility, and confidence. Require identity tracking across frames and explicitly flag possible boat swaps or missed frames.
5. Do not label a boat's attitude as a handling defect from one frame. Use a short sequence and distinguish sustained behavior from transient wave/wake impacts, contact, steering input, and camera motion.
6. Keep attitude labels separate from speed, finishing position, exhibition time, and inferred motor quality. Annotators must be blind to result/payout where feasible; double-annotate a sample and quantify inter-rater agreement.
7. Treat any suspected mechanical or safety issue as an observation for review, not a diagnosis. Do not infer hidden setup, damage, or racer intent from video alone.

### Validation gate
- First test annotation reliability on a balanced sample across venues, camera angles, race phases, weather, and boat positions. Report agreement and unobservable rate before predictive modeling.
- Compare baseline; baseline plus existing phase features; and baseline plus reliable attitude/motion labels on identical races and prediction cutoffs.
- Hold out whole dates, venues, and camera views to ensure the model is not learning camera-specific artifacts.
- Control for wind, wave/wake exposure, course geometry, boat identity, racer, motor, and phase; include negative controls such as labels shifted to unrelated frames.
- Evaluate whether labels explain intermediate phase performance before testing calibrated finishing-order probabilities, ticket hit rate, and ROI.
- Require replicated out-of-sample gain and robust annotation reliability. No project-specific gain is established and no production change is authorized.

### Batch 145 validation warning
General planing-craft and hydrofoil studies establish that trim and motion are meaningful engineering variables, not that a particular visible attitude predicts boat-race success. Video perspective can reverse or exaggerate apparent angles. Do not assign a universal high-bow/low-bow penalty, infer true trim without calibration, or adopt video-derived features before blinded annotation reliability and out-of-sample validation.


## Batch 146 — Separate assigned motor potential from racer-specific propeller setup and tuning response

### Research question
Within the same assigned motor and race meeting, does a racer's propeller setup/tuning process explain performance changes beyond the motor's historical baseline, racer ability, and general meeting form?

### Evidence and rationale
- Official BOAT RACE guidance states that motors and propellers are allocated to racers by lottery and that racers adjust the supplied propeller during the meeting. The official guide notes that propeller adjustment can affect motor condition/performance. This establishes that assigned hardware and racer-controlled setup are distinct factors.
- Official material describes the supplied propeller as a standardized Yamato two-blade unit with nominal dimensions, while racers can adjust it. A common nominal specification does not mean each racer's actual setup state is identical after adjustment.
- High-speed marine propulsion procedures from ITTC explain that propeller performance depends on operating condition and propulsor/hull interaction; cavitation and ventilation can alter thrust and running condition. This is engineering context only, not a measured effect for the race fleet.
- This batch is distinct from Batch 087 (motor lifecycle/compatibility), Batch 112 (parts replacement), and Batch 131 (propeller-water interaction/cavitation): it isolates the racer's setup/tuning state as a time-varying factor within a meeting, rather than treating motor identity or a physical failure mode as the explanation.

### Data design
1. Keep assigned motor ID, boat ID, propeller identity/specification if available, racer ID, venue, meeting, and race timestamp as separate entities. Do not collapse motor and propeller into a single opaque "engine score".
2. Record each documented propeller adjustment with timestamp, type/category, direction/magnitude if officially disclosed, source, and confidence. If the exact adjustment is not public, mark setup as unknown; never infer blade pitch, cup, rake, or other geometry from a generic comment such as "ペラ調整".
3. Distinguish setup state before exhibition, after exhibition, and before the official race only when the timeline is documented. Do not use post-race comments or later adjustments in an earlier prediction.
4. Create within-meeting trajectories: motor baseline before the racer receives it; performance after assignment; performance after each documented adjustment; and carryover when another racer previously used the same hardware. Keep racer, motor, propeller, and meeting effects separable.
5. Treat adjustment count as a weak process indicator, not a quality score. More adjustments may reflect experimentation, a difficult starting condition, or reporting habits; fewer adjustments may reflect a stable setup or missing reports.
6. Separate outcomes by phase (launch, straight, turn/exit) and include exhibition observations, but avoid using the same exhibition measurement both as a setup proxy and as an independent validation outcome.
7. Record source completeness and reporting bias. Official public records may not expose exact geometry or all workshop changes; missing setup data must remain missing, not be filled with a racer-style assumption.

### Validation gate
- Audit whether public, timestamped setup/propeller-adjustment records exist and cover enough racers, meetings, and venues. If exact setup states are unavailable, restrict the study to documented event-level observations and do not claim to measure propeller geometry.
- Compare motor-only baseline; motor plus racer-motor compatibility; and motor plus time-varying documented setup/tuning features on identical races and prediction cutoffs.
- Use within-motor and within-racer repeated comparisons across meetings; control for allocation lottery, meeting progression, parts changes, weather, water state, opponent strength, and race schedule.
- Hold out entire meetings and dates; test whether apparent gains survive after excluding meetings with unusually rich reporting.
- Use negative controls such as adjustment reports shifted to the wrong race or reports from a different motor/meeting.
- Evaluate phase-level performance and probability calibration before ticket hit rate/ROI. Require replicated out-of-sample improvement and robust source coverage before adoption.
- No project-specific gain is established and no production change is authorized.

### Batch 146 validation warning
Official guidance confirms that racers can adjust supplied propellers, but it does not provide a complete, standardized, timestamped history of each adjustment or prove that more adjustment improves performance. Do not infer undocumented propeller geometry, treat adjustment frequency as skill, or credit a racer's setup with gains that may be due to motor allocation, meeting progression, weather, or reporting bias.


## Batch 147 — Treat motor tilt angle as a declared setup choice with course- and phase-dependent trade-offs

### Research question
Does the declared motor-to-hull tilt angle add predictive information when interpreted as a setup choice that trades initial acceleration/turning stability against straight-line extension, conditional on venue rules, racer tactics, weather, and race scenario?

### Evidence and rationale
- Official BOAT RACE guidance defines tilt as the angle at which the motor is mounted to the boat and states the commonly used discrete settings (approximately -0.5° through 3°, subject to venue restrictions). It describes smaller angles as generally favoring initial acceleration and larger angles as generally favoring straight-line extension.
- Official guidance also notes that the usable angle range differs by racecourse. Therefore, a raw tilt value is not directly comparable across venues without the venue's allowed range and race-date rule context.
- Official material on racer maintenance says racers prepare motors and propellers in light of venue characteristics, weather, and their own racing style. Tilt should therefore be treated as a deliberate setup decision, not an intrinsic motor-quality or racer-ability rating.
- Engineering and racing sources on other planing craft similarly describe setup trade-offs among acceleration, top speed, running attitude, and handling, but their hulls, propellers, and race formats differ. Their quantitative effects must not be transferred to Japanese boat racing.
- Batch 146 concerns propeller adjustment/tuning; Batch 147 isolates the publicly declared motor tilt setting. Batch 116 concerns phase-specific boat performance; this batch asks whether a known setup choice shifts the balance among those phases.

### Data design
1. Store the declared tilt angle exactly as published for the specific race, with source, observation time, venue, and allowed venue range. Distinguish missing, not announced, and unavailable values from zero degrees.
2. Align the tilt announcement with the prediction cutoff. Do not use later updates or the official-race setting in a prediction made before it was announced.
3. Encode tilt as both a numeric value and a venue-relative position within the permitted range. Do not assume the relationship is linear or identical across venues.
4. Keep tilt separate from propeller adjustment, motor parts replacement, motor identity, racer identity, and hull/boat assignment. Preserve each as its own time-varying or static field.
5. Predefine phase-specific hypotheses: smaller tilt may support launch/initial acceleration and a more planted turn response; larger tilt may support straight-line extension but could change turn stability/response. These are hypotheses, not universal rules.
6. Model the setting as a choice influenced by venue, course, weather, water state, racer style, motor condition, and intended tactic. Account for selection/confounding: a racer may choose a higher tilt precisely because they intend an outside attack or have a particular motor condition.
7. Record any venue-specific exceptional settings or rule changes; never assume every venue permits the same maximum or minimum.
8. Where official announcements are only race-day snapshots, do not infer that the setting remained unchanged throughout all practice runs or prior races.

### Validation gate
- Build a 24-venue, date-specific tilt-rule and announcement-availability matrix before modeling.
- Compare baseline; baseline plus venue/course; baseline plus motor and propeller/setup fields; and baseline plus tilt with predeclared phase interactions on identical races and prediction cutoffs.
- Use within-racer, within-venue repeated comparisons where possible; control for motor allocation, propeller changes, parts replacement, weather, water state, lane/course, race number, and opponent field.
- Use propensity or matched comparisons to reduce setup-choice confounding; hold out entire dates and venues.
- Test intermediate launch, straight, and turn/exit outcomes before calibrated finishing-order probabilities and ticket hit rate/ROI.
- Include negative controls such as tilt values shifted to another race or a venue-ineligible tilt value.
- Require replicated out-of-sample improvement and sufficient official announcement coverage before adoption. No project-specific gain is established and no production change is authorized.

### Batch 147 validation warning
Official BOAT RACE material supports the existence and broad intended trade-off of tilt settings, but it does not establish a universal causal performance effect or an optimal setting for any racer, motor, course, or weather condition. Because tilt is selected in response to the expected race and equipment condition, naive correlations are confounded. Do not score high tilt as universally fast, low tilt as universally safe, or infer setup from video when the declared value is missing.


## Batch 148 — Separate steering-handle resistance/setup from racer skill and hull stability

### Research question
Does the documented steering-handle adjustment (lighter or heavier steering feel) relate to racer-specific control consistency or turning outcomes, after separating the boat's mechanical condition, racer preference, course geometry, and race situation?

### Evidence and rationale
- Official BOAT RACE guidance states that racers adjust steering-handle feel; some prefer a lighter turning action, while others set it heavier with stability as a priority. This directly establishes a racer-adjustable control-interface setting and a potential trade-off in preference.
- The same official guidance distinguishes steering-handle adjustment from repair of boat damage, which is handled by the venue's repair staff; severe damage may result in reassignment of the boat. This reinforces the need to distinguish routine setup from damage/repair events.
- BOAT RACE's general equipment guidance says racers prepare equipment in light of venue characteristics, weather, and their own racing style. This supports treating steering feel as a contextual setup choice rather than a fixed racer trait.
- Batch 145 examines visible hull attitude/motion; Batch 147 examines motor tilt; Batch 148 adds a distinct control-interface variable. A heavy steering feel must not be interpreted as objectively greater hull stability, nor a light feel as objectively faster steering, without measurements.
- External human-factors literature on control-system force feedback suggests that control resistance can influence operator input and workload, but it is not direct evidence for boat-race steering geometry or performance. The primary project evidence must therefore come from official disclosures and race-level repeated observations.

### Data design
1. Store steering-handle adjustment only when explicitly documented. Record the original wording, timestamp, source, racer, boat ID, venue, meeting, and whether the statement describes a setting, a preference, or a repair.
2. If no numeric force/torque measurement is published, retain only a cautious categorical label (e.g. reported light/heavy/standard/unknown). Do not invent a physical torque value or assume that different racers' labels are calibrated to the same scale.
3. Keep steering setting separate from motor tilt, propeller adjustment, hull/boat identity, damage, repairs, and racer ability. Preserve the timeline of boat reassignment or repair.
4. Treat the setting as a selected preference potentially conditioned on racer technique, course shape, water state, wind, boat condition, and intended tactical role. Record these confounders where available.
5. Define phase-specific outcomes before analysis: steering corrections or trajectory smoothness if reliably measurable; turn-entry/exit line and speed retention; course deviation; and repeatability across comparable situations. Do not equate a visually tight turn with superior handling if speed loss or tactical context is unknown.
6. Video-derived steering behavior must be annotated blind to finishing result where feasible. Camera angle, body posture, handle visibility, and frame rate can obscure actual input; do not infer handle force from hand motion alone.
7. Track missingness and source wording. A racer comment about "handling" or "steering" is not automatically proof of a handle-resistance adjustment.

### Validation gate
- Audit whether official or credible public records expose steering-handle settings with sufficient timestamp and racer/boat identity coverage. If not, keep this as a qualitative research note rather than a model feature.
- Compare baseline; baseline plus boat/motor/venue; and baseline plus documented steering-setting categories on identical races and prediction cutoffs.
- Prefer within-racer and within-boat repeated comparisons, while controlling for venue, course geometry, wind, water state, repairs/damage, motor/propeller setup, and race tactics.
- Hold out entire meetings and dates; test for reporting bias by comparing racers with frequent comments against those with little public setup information.
- Use negative controls such as labels shifted to another race or a different boat assignment.
- Evaluate intermediate control/trajectory measures before calibrated finishing-order probabilities and ticket hit rate/ROI. Require replicated out-of-sample gain and adequate coverage before adoption.
- No project-specific gain is established and no production change is authorized.

### Batch 148 validation warning
Official material establishes that racers may adjust steering feel and that preferences differ; it does not provide standardized force measurements or prove a causal effect on steering precision, stability, or results. Treat public descriptions as noisy categorical observations. Do not infer hidden setup from racer identity, body posture, or a single replay, and do not convert "heavy" or "light" into a universal positive/negative score.


## Batch 149 — Separate hull-bottom surface condition and roughness from motor and setup effects

### Research question
Does a documented change in hull-bottom surface condition (cleaning, coating condition, scratches, dents, repairs, or roughness) explain repeatable performance variation after controlling for racer, boat assignment, motor, propeller, tilt, water state, and race phase?

### Evidence and rationale
- Planing-craft hydrodynamics research identifies hull surface roughness as a contributor to frictional resistance and shows that roughness distribution can affect total resistance, lift, sinkage, and running trim. A 2024 CFD study of a full-scale planing boat examined biofouling-related roughness and found modeled changes in resistance and running state; these numerical magnitudes are specific to its reference hull and assumptions, not transferable to race boats.
- A 2025 numerical study of planing-craft hulls found that both the magnitude and spatial distribution of roughness matter; the effects differ from simple flat-plate expectations because pressure gradients and wetted regions vary along a planing hull.
- Research on full-scale hull roughness cautions that equivalent roughness correlations are not universal across coatings and surfaces; direct measurement or validated surface-specific methods are preferable.
- This is distinct from Batch 131 (propeller-water interaction/cavitation), Batch 145 (visible running attitude), and Batch 146–148 (racer-adjustable motor/propeller/steering settings). Batch 149 concerns the physical condition of the boat's wetted hull surface and documented repairs/cleaning, not the propulsion unit or a visual attitude label.

### Data design
1. Track boat/hull identity separately from racer and motor identity. Record assignment changes, repair/replacement events, and the exact time interval during which each hull condition applied.
2. Capture only documented surface-condition events: cleaning, coating work, visible damage, repair, inspection, and any published maintenance note. Preserve original source wording, timestamp, location on hull, and confidence.
3. If calibrated measurements exist, retain roughness parameters, instrument/method, sample locations, units, and measurement uncertainty. If only video or photographs exist, use cautious categorical labels (e.g. visible damage suspected / not observable); do not estimate micrometre-scale roughness from ordinary replay footage.
4. Distinguish hull-bottom roughness from surface contamination, paint/coating, scratches, dents, impact damage, transom/keel/appendage condition, and waterline deposits. Do not combine them into a single cleanliness score without validated measurement.
5. Keep repair/cleaning timestamps and before/after windows. Do not attribute a performance change to the hull if motor, propeller, tilt, racer, ballast, or weather changed at the same time.
6. Define phase-specific outcomes in advance: launch/acceleration, straight-line extension, turn/exit, and repeatability. Keep apparent speed from video separate from measured time/speed and account for camera angle and tracking error.
7. Treat the physical hull condition as a time-varying boat-level feature, not a permanent racer ability or motor rating. Unknown condition remains unknown; do not assume all boats are equally smooth or equally maintained.

### Validation gate
- Audit whether official public records provide boat identity and timestamped cleaning, damage, inspection, or repair data. If coverage is insufficient, retain the topic as a qualitative hypothesis and do not manufacture a hull-condition feature.
- Compare baseline; baseline plus boat identity/assignment; and baseline plus verified hull-condition events on identical races and prediction cutoffs.
- Use within-boat repeated comparisons before/after documented events, controlling for racer, motor, propeller, tilt, ballast, repairs, weather, water state, venue, and opponent field.
- Hold out entire meetings and boats; include negative controls such as repair timestamps shifted to another race or events associated with a different boat.
- Evaluate phase-level performance and probability calibration before ticket hit rate/ROI. Require replicated out-of-sample gain, measurement reliability, and broad enough coverage before adoption.
- No project-specific gain is established and no production change is authorized.

### Batch 149 validation warning
Planing-craft studies establish a plausible relationship between hull roughness and resistance, but they do not measure the specific race-boat hulls or establish that public race records reveal their surface condition. CFD results and commercial-vessel fouling percentages must not be transferred to boat racing. Do not infer hidden hull roughness from a slow race, a photograph, or a racer comment about "出足"; require documented, time-aligned condition evidence and controlled validation.


## Batch 150 — Phase-specific throttle-release and re-acceleration control, separate from motor output

### Research question
Can a racer's throttle-control pattern—when they release, maintain, or reapply throttle through start approach, turn entry, apex, exit, and straight—provide predictive information beyond motor capability, setup, start timing, and visible boat trajectory?

### Evidence and rationale
- The official BOAT RACE guide states that the racer operates the steering handle with the right hand and throttle lever with the left; the lever raises or lowers motor output, and releasing it reduces output. The race boat has no brake, so deceleration relies on reducing motor output and water resistance.
- The official basic-turn guide describes a common sequence of reducing speed before the turn, steering through the 180-degree turn, then progressively accelerating toward the straight. The official full-throttle-turn guide describes maintaining throttle through the turn as a distinct technique.
- These sources establish that throttle release/maintenance/reapplication are meaningful control actions, but they do not provide measured lever position, engine RPM traces, or proof that a particular pattern is universally faster. A visible hand movement is not a calibrated throttle measurement.
- This topic is distinct from Batch 090 (start execution/ST distribution), Batch 108 (exhibition-to-official ST transfer), Batch 110 (inter-boat start-gap scenarios), Batch 116 (phase-level boat performance), and Batch 145 (visible hull attitude). Batch 150 focuses on the racer's control input and timing, not the resulting speed or hull motion alone.

### Data design
1. Define phase windows before annotation: pre-start acceleration and adjustment; first-turn approach; turn entry; apex/maximum direction change; exit; back straight; second-turn approach and exit. Use venue geometry and camera calibration where possible.
2. Annotate only visible, confidently attributable actions: throttle hand/lever appears maintained, released, or re-applied; approximate event time; confidence; camera view and occlusion. Use unknown when the lever or hand is not visible.
3. Do not estimate exact lever angle, percentage opening, engine RPM, torque, or acceleration from ordinary replay video. Avoid interpreting arm/body movement as throttle action unless the lever-hand relationship is clear.
4. Separate action timing from outcome: record throttle-action event first, then independently measure phase split, trajectory, speed proxy, turn radius/exit direction, and finish result. This avoids labeling a control action as successful merely because the boat later finished well.
5. Treat throttle behavior as racer-by-context behavior: condition on course, turn approach geometry, opponent proximity, water state, wind, motor/propeller/tilt, and incident/avoidance context. A release may be a tactical response to traffic, risk, or a compromised line rather than poor skill.
6. Separate full-throttle-turn classification from the continuous timing of release/reapplication. Record evidence level and do not assume that a single camera angle reveals whether throttle was fully maintained.
7. Keep racer-specific tendencies only after repeated, comparable observations across races and venues; do not turn one replay into a stable racer trait.

### Validation gate
- First audit whether public replay footage consistently exposes the throttle lever/left hand at sufficient frame rate and angle. If visibility is poor, classify this feature as unavailable rather than imputing it.
- Establish annotation agreement between independent reviewers on action class and event timing; publish coverage and disagreement rates.
- Compare nested models on identical race cutoffs: baseline; baseline plus phase/context features; baseline plus verified throttle events. Hold out entire meetings and dates.
- Use within-racer comparisons and control for course, field strength, motor, propeller, tilt, hull condition, weather/water, start quality, and traffic/incident context.
- Test phase-specific outcomes first, then calibrated finish-order probabilities and the existing 3-main/3-backup ticket hit rate and ROI. Include negative controls using shifted event timestamps and unrelated camera segments.
- Require repeatable out-of-sample gains and adequate annotation coverage before considering production use. No feature is adopted by this note.

### Batch 150 validation warning
Official sources confirm the lever's function and describe different turn-control techniques, not the predictive value of replay-derived throttle labels. Hand/lever visibility, frame rate, perspective, occlusion, and simultaneous steering/body movement can make annotation unreliable. Never infer exact throttle position or motor output from video appearance; do not interpret a deliberate release to avoid a collision or manage a start as weak acceleration. No hit-rate or ROI improvement is established, and production logic remains unchanged.


## Batch 151 — Partial pooling for sparse racer × venue × course effects
### Research question
Can the probability model retain genuine racer-specific and venue/course-specific tendencies without overreacting to tiny samples? The target is sparse interaction effects (for example, a racer's performance at one venue from one course), not a blanket venue adjustment.

### Evidence and rationale
- Hierarchical/partial-pooling models provide a middle ground between complete pooling (one common effect) and no pooling (independent estimates for every subgroup). Estimates for small-sample groups are pulled toward a broader parent estimate, while groups with more evidence retain more of their own signal.
- The Stan case study on repeated binary trials explains partial pooling and evaluates predictive calibration and uncertainty; sports-performance literature also highlights repeated-measure dependence and the need for group-aware validation.
- This is relevant to boat racing because 24 venues × 6 courses × many racers creates a large number of thinly sampled intersections. A raw subgroup hit rate can look extreme from only a few starts and should not be treated as a stable tendency.
- This is not the same as Batch 081 (context-adjusted contribution), 083 (career trajectory), 096 (cross-venue transfer), 101 (correlated-feature importance), or 106 (pairwise matchup). Batch 151 addresses estimation stability when a potentially useful subgroup has limited observations.

### Candidate model design
1. Keep the current frozen probability model and the traditional score model as immutable baselines.
2. For a clearly defined outcome (start execution, top-3 finish, or ordered finishing position), estimate nested effects: global baseline → venue effect → course-within-venue effect → racer effect → racer-by-venue/course interaction. Use only hierarchy levels supported by the actual sample and identifiers.
3. Apply stronger shrinkage to sparse interactions and allow data-rich effects to move farther from the parent estimate. Estimate shrinkage from training data only; do not hand-pick it from test outcomes.
4. Include recency only as a separately tested time component. Do not let recent form silently replace the longer-run racer effect.
5. Preserve uncertainty intervals and sample counts for every subgroup. If a subgroup has too little evidence, return a parent-level estimate rather than a confident fabricated local rule.
6. For six-boat race probabilities, integrate the adjusted racer strengths into a coherent joint finishing-order model; do not independently modify six marginal probabilities in a way that breaks probability mass or ordering coherence.
7. Avoid duplicate counting: if venue/course or racer tendencies are already represented in the model's features, test incremental interaction effects conditionally rather than adding the same signal twice.

### Validation gate
- First audit whether the current historical data has reliable racer IDs, venue, actual course, start/finish outcomes, and time-ordered prediction cutoffs. Report sample counts and missingness by hierarchy level.
- Compare on identical chronological holdouts: current frozen probability model; pooled model; no-pooling subgroup estimates; partial-pooling model. Tune all hyperparameters inside training windows only.
- Also run leave-one-meeting-out and, where feasible, leave-one-venue-out tests to distinguish within-known-group performance from transfer to unseen groups.
- Score probability quality with log loss and Brier score plus calibration by sample-size band; then assess ordered finish probabilities, 3-main/3-backup hit rate, ROI, and drawdown at the same stake and odds/payout convention.
- Use bootstrap or posterior intervals clustered by meeting/date; do not treat all races as independent observations.
- Require a meaningful out-of-sample gain across multiple time blocks, no material calibration harm, and no single-venue dependence before considering adoption. Keep the new layer in shadow mode until that gate passes.

### Batch 151 validation warning
Partial pooling is a candidate method, not a demonstrated improvement for this repository. The cited methodological examples do not use boat-race data. Small samples should widen uncertainty and shrink estimates; they must not be used to invent a racer tendency. No hit-rate or ROI gain is established, and this note does not authorize production changes.


## Batch 152 — Pairwise preference cycles and aggregation diagnostics in the live probability model
### Research question
Does converting pairwise racer-comparison logits into one averaged utility per racer discard meaningful non-transitive comparisons, and can cycle diagnostics or alternative aggregation improve ordered-finish probabilities?

### Repository-specific observation
- The current frozen inference implementation computes a pairwise logit for every lane pair, averages the signed comparisons involving each lane into a single utility, then exponentiates utilities and applies a Plackett–Luce-style sequential ranking distribution.
- This is a practical way to turn pairwise signals into one coherent ranking distribution, but it compresses all pairwise relationships into six scalar utilities. It does not expose whether the pairwise comparisons form strong cycles (A>B, B>C, C>A), nor whether one racer's average utility hides sharply context-dependent pairwise edges.
- The current parameter file identifies the model as pairwise_plackett_luce_2025_v1 and reports 54,815 training races / 822,225 pair rows. These counts are metadata, not independent evidence that the deployed six-ticket selection is calibrated.
- This is distinct from Batch 092's broad requirement for a coherent full finishing-order distribution: Batch 152 specifically audits the information loss in the existing pairwise-logit-to-utility aggregation step and proposes a controlled comparison of aggregation methods.

### Candidate diagnostics and alternatives
1. Preserve the exact current model and predictions as immutable baseline. For each race, retain the 15 pairwise logits before utility aggregation.
2. Measure cycle strength for every three-racer subset: sign-cycle frequency, minimum edge magnitude in a cycle, and weighted cycle intensity. Summarize by venue, course certainty, field strength, and prediction confidence.
3. Measure pairwise transitivity and rank reversals under small perturbations of feature inputs or model coefficients. Distinguish robust cycles from near-zero/noisy edges.
4. Compare current mean-utility aggregation with (a) Bradley–Terry maximum-likelihood utility fitting to the pairwise probabilities, (b) regularized least-squares projection of pairwise logits onto a transitive utility scale, and (c) a cycle-aware ranking model only if sample size and compute permit.
5. Do not simply force every pairwise edge to agree with the final ranking. Report residual edge disagreement after projection and retain uncertainty when the pairwise graph is cyclic.
6. Use the same underlying pairwise scores and identical race inputs for every candidate, so the test isolates aggregation rather than changing features or training data.
7. Ensure each candidate yields a normalized distribution over ordered three-lane outcomes and, if extended to complete orders, a normalized distribution over all six-lane permutations.

### Validation gate
- Add a diagnostic-only replay first; do not change live or shadow picks during the initial audit.
- Use chronological holdouts and entire-meeting holdouts. Fit any alternative aggregation parameters on training data only.
- Compare pairwise predictive log loss, ordered top-three log loss, Brier score, calibration by probability band, and six-ticket probability coverage. Then compare the fixed 3-main/3-backup hit rate, ROI, and drawdown with identical stake and payout assumptions.
- Report cycle frequency, average edge strength, and the share of races in which alternative aggregation changes any of the six selected tickets. Break out by sample size, venue, course-known status, and race-condition strata.
- Include negative controls by permuting lane labels within races and by perturbing negligible pairwise edges; a large apparent gain under these controls indicates a faulty evaluation pipeline.
- Require replicated out-of-sample gains in probability quality and no material hit-rate/ROI degradation before a candidate may proceed to shadow comparison. No candidate is adopted by this note.

### Batch 152 validation warning
A cycle in model-implied pairwise preferences is not automatically a real tactical interaction; it may arise from noisy estimates, correlated features, or misspecification. Bradley–Terry and Plackett–Luce assumptions may themselves be inadequate. This repository-specific code observation motivates an experiment, not a claim of model failure. No measured hit-rate or ROI improvement is established, and production logic remains unchanged.


## Batch 153 — Probability calibration by subgroup and selective shrinkage audit
### Research question
Are the live probability model's predicted probabilities reliable not only overall but also across venues, courses, confidence bands, field conditions, and sample-size groups—and can post-hoc or hierarchical calibration correct systematic subgroup errors without damaging global calibration?

### Evidence and rationale
- Proper probabilistic forecasting requires checking whether events assigned probability p occur at approximately frequency p, not merely checking classification accuracy. Calibration can differ between subpopulations even when aggregate calibration appears acceptable.
- Hierarchical partial pooling can stabilize estimates for small groups, but calibration corrections fitted separately to tiny subgroups are especially prone to overfitting. The correction must shrink toward a global or parent-group mapping when subgroup evidence is weak.
- Methodological examples in hierarchical repeated-trial modeling explicitly assess predictive calibration on held-out outcomes; sports analytics research emphasizes repeated measurements and group structure. These establish a sound validation approach, not proof of gain on boat-race data.
- This is distinct from Batch 093/094 drift monitoring (change over time), Batch 092 coherent order distributions (normalization and joint ordering), Batch 151 partial pooling of racer-condition effects, and Batch 152 pairwise aggregation cycles. Batch 153 checks the reliability of the resulting probabilities across meaningful subgroups.

### Candidate audit
1. Start with frozen predictions recorded before the race cutoff and join only settled outcomes. Preserve exact prediction timestamp and feature availability; exclude post-cutoff leakage.
2. Audit calibration of top-1 lane probabilities, ordered top-three combination probabilities, and six-ticket coverage probability separately. Do not confuse top-1 calibration with exact trifecta calibration.
3. Report reliability diagrams, calibration intercept/slope, Brier score, log loss, and observed-vs-predicted rates by probability bins. Use adaptive bins with minimum sample thresholds and show counts and uncertainty intervals.
4. Break down only predeclared, decision-relevant groups: venue, actual-course-known vs unknown, confidence band, field strength, weather/water regime where coverage permits, and race-date blocks. Avoid searching dozens of arbitrary subgroups and reporting only favorable slices.
5. Quantify the gap between aggregate and subgroup calibration. A model may look calibrated overall while systematically overestimating one venue/course and underestimating another.
6. If a correction is justified, compare global logistic recalibration, isotonic calibration with sufficient data, and hierarchical calibration with partial pooling across subgroup mappings. Fit calibration on a separate chronological calibration window, not the final test period.
7. Keep ranking and ticket selection unchanged in the first calibration experiment to isolate probability correction. A separate later experiment may test whether calibrated probabilities improve ticket selection or stake allocation; no stake changes are part of this note.

### Validation gate
- Verify settled labels, payout joins, timestamp integrity, duplicate races, and minimum date coverage before calculating metrics. The previously recorded shadow evaluation with zero valid settled joins remains insufficient for outcome-based conclusions until the required settled-date threshold is met.
- Use chronological train/calibration/test partitions and meeting/date-clustered uncertainty intervals. Do not randomly split races from the same meeting across calibration and test.
- Compare frozen baseline vs each calibration method on identical held-out races using log loss, Brier score, calibration slope/intercept, reliability error, and subgroup coverage. Also report whether the correction changes any of the six tickets.
- Require improvement in out-of-sample proper scoring and no material degradation in the key subgroup or six-ticket coverage before promoting a calibrator to shadow comparison.
- Report all prespecified subgroups, including those with no improvement; do not select only winning venues or probability bins.
- Do not claim ROI improvement unless the same frozen ticket set is separately settled and evaluated using actual payout records. No production update is authorized.

### Batch 153 validation warning
Calibration is not the same as increasing hit rate or ROI. A probability correction can improve log loss while leaving the selected tickets unchanged, or can improve aggregate calibration while worsening a small venue subgroup. Sparse subgroup results need wide uncertainty intervals and shrinkage; they must not become confident venue rules. No measured repository-specific gain is established. Production logic remains unchanged.


## Batch 154 — End-to-end point-in-time feature availability and replay-leakage audit
### Research question
Can every feature used for a boat-race prediction be proven to have been available at that prediction's actual decision time, including official before-information snapshots, changing exhibition/course data, derived racer statistics, and later corrections? Does historical evaluation replay the exact information vintage rather than the latest version now stored?

### Repository inspection and concrete findings
- Inspected the current research-branch `main.py`, `snapshot_storage.py`, and `trifecta_live_model.py`. This is a code-path audit, not a claim that a measured prediction result is wrong.
- `load_official_beforeinfo_map()` reads official snapshots for the date and chooses the latest `captured_at` per race. `race_with_official_beforeinfo()` overlays the snapshot's `course_number` and `exhibition_time` into the race preview supplied to the probability model.
- The probability-shadow row stores `official_snapshot_captured_at`, `official_snapshot_minutes_left`, and `generated_at`, which is a useful start for lineage. In the current live flow, the map is loaded before the race loop and the row's generation time is recorded during that loop; this ordering makes the selected snapshot plausibly pre-generation for that run.
- However, the selection function itself does not accept a prediction cutoff or explicitly assert `captured_at <= generated_at`. It selects the latest snapshot available in the loaded store, not the latest snapshot explicitly constrained to an arbitrary historical prediction timestamp. Therefore, a replay reconstructed later from mutable/latest snapshot data could accidentally give an earlier prediction a later exhibition or course observation.
- `record_prediction_snapshots()` stores the race payload and prediction together with a `captured_at` timestamp, while official snapshots are a separate stream. A historical replay must join these streams by race key and decision cutoff, not merely by race key or by taking the latest row.
- `snapshot_storage.latest_by_race()` also defines "latest" by capture time for a race; this is appropriate for current-state retrieval but is not by itself a point-in-time historical join.
- The probability feature builder consumes racer stats, motor rate, average start timing, exhibition time, age, and course assignment. For every one of these, event date alone is insufficient: the audit needs the time the value became observable from the source, not just the time the underlying event occurred.

### Candidate logic and data-pipeline improvements
1. Define one immutable `prediction_cutoff_at` for each forecast and pass it explicitly into every feature/snapshot retrieval function. Do not derive the cutoff independently at multiple points in the loop.
2. Add a point-in-time selector: for each race and feature stream, choose the latest observation with a valid `captured_at <= prediction_cutoff_at`; reject future, malformed, timezone-ambiguous, or missing timestamps rather than silently using them.
3. Preserve both `event_time` (when the underlying race/statistic occurred) and `available_at` / `captured_at` (when this source made the value available). For corrected or revised source values, retain immutable versions instead of overwriting historical values.
4. Freeze the complete feature vector actually passed to inference, its source snapshot IDs/timestamps, model version, feature-code version, cutoff, and generated time. A stored prediction list alone is not a substitute for the feature vector that produced it.
5. Add an automated invariant test that deliberately inserts a later official snapshot and verifies that a replay at an earlier cutoff returns exactly the earlier feature values and unchanged predictions. Also test equal timestamps, timezone offsets, missing timestamps, duplicate snapshots, and late-arriving corrections.
6. Run a leakage ablation on the same chronological holdout: (a) existing replay, (b) strict point-in-time replay, and (c) feature-family removal for any stream whose availability cannot be established. Compare feature parity, top-three log loss/Brier, six-ticket coverage, fixed 3-main/3-backup hit rate and ROI. Keep payout settlement and race inclusion identical.
7. Audit rolling statistics and racer-level aggregates separately: ensure the target race is excluded, and that each historical value uses only races whose results had already been published/ingested by the forecast cutoff. A race that finished earlier is not necessarily a statistic already available in the source feed.
8. Keep this audit diagnostic/shadow-only until the same historical races can be reconstructed from immutable snapshots. If the old source vintage was never retained, mark those rows unreconstructable instead of substituting today's value.

### Validation gate and team handoff
- Knowledge team: maintain a field-by-field registry of source, event time, availability time, capture time, update/correction behavior, and intended decision cutoff.
- Logic team: implement the cutoff-aware selector and immutable feature-vector capture as an isolated candidate; do not change the production predictor as part of this research note.
- Validation team: run the late-snapshot injection test and strict point-in-time replay on chronological, meeting-separated holdouts. Report how many rows are fully reconstructable, how many are excluded, and whether predictions change.
- Integration team: accept only if the audit passes, the evaluation is reproducible, and any claimed metric change survives untouched out-of-sample testing. If predictions change but metrics do not improve, retain the audit fix only if it corrects a demonstrated validity defect; do not market it as a hit-rate/ROI improvement.

### Batch 154 validation warning
The inspected live ordering does not establish that the current production inference is using future information: the official snapshot map is loaded before predictions are generated, and timestamps are recorded. The concrete gap is that the selector is not cutoff-parameterized and the repository needs an explicit, automated proof that historical reconstruction cannot use later snapshots. No leakage-caused performance inflation, hit-rate gain, or ROI gain has yet been measured. This batch authorizes an audit/candidate test only; production logic remains unchanged.


## Batch 155 — Missingness mechanism, feature-family dropout, and source-coverage robustness
### Research question
Does missing race data merely reduce information, or does the pattern of missing values itself encode source timing, venue workflow, race conditions, or racer characteristics? Are the current rank and probability models handling the same missing-data situation in incompatible ways that distort their comparison?

### Repository inspection and concrete findings
- Inspected the current research-branch `main.py` and `trifecta_live_model.py` feature construction.
- In the rank-point predictor, each metric is used only when all six boats have a numeric value. If even one boat is missing a metric, that entire metric's ranking contribution is discarded for all six boats. The `missing_metrics` field records the metric name, but the live rank score does not distinguish why it was missing.
- In the probability model, continuous features are represented as a value plus a missingness indicator. Missing values are filled with fixed defaults (for example, exhibition, start timing, and age each have a default), and a separate indicator tells the model that the value was absent. This is a materially different missing-data policy from the rank model's whole-feature-family dropout.
- This means a paired rank-vs-probability comparison can change because of both ranking logic and missing-data treatment. Unless coverage patterns are stratified or the missing-data policy is controlled, the experiment may attribute an improvement to the wrong component.
- Existing `missing_metrics` records which metric failed the all-six completeness rule, but does not yet encode per-lane missingness, missing reason, source age, source identity, or whether the field was structurally unavailable versus delayed/failed ingestion.

### Evidence and interpretation
- Prediction research distinguishes missing completely at random, missing at random conditional on observed information, and missing not at random; complete-case deletion can reduce usable data and introduce bias, while simple imputation can understate uncertainty. The appropriate approach depends on the missingness mechanism and the prediction-time deployment process. <https://cris.maastrichtuniversity.nl/ws/portalfiles/portal/111593424/Heugten_2022_Missing_Data_in_Prediction_Research.pdf>
- Research on prediction under informative missingness shows that missingness-pattern-specific prediction can outperform several generic strategies in some settings, but gains depend strongly on the mechanism and effect size; it is not a universal rule to add missing flags. <https://academic.oup.com/biostatistics/article/21/2/236/5092384>
- Benchmarks find that no single imputation method dominates across all datasets and missingness patterns; model family and missingness rate matter. Therefore, no blanket choice of default imputation, deletion, or indicator-only handling should be assumed best for boat-race data. <https://www.sciencedirect.com/science/article/pii/S1532046423001612>

### Candidate diagnostics and model comparisons
1. Build a per-race, per-lane, per-feature missingness matrix. For every absent value, retain a reason category where observable: structurally not supplied, not yet published at cutoff, source request failure, parse/validation failure, invalid/out-of-range value, or unknown. Do not infer a reason when it is unavailable.
2. Measure missingness rates and co-missingness by venue, race time relative to deadline, source, course-known status, feature family, and date. Test whether missingness patterns predict the outcome after controlling for available pre-race information; treat this as predictive association, not causal evidence.
3. Separate two questions: (a) is a feature missing because it was unavailable at the real decision time? (b) is it missing because the acquisition/parsing pipeline failed? A source failure indicator may describe system reliability rather than race dynamics and may not transport across deployment environments.
4. Compare four controlled policies on identical chronological folds: current rank all-six complete-case feature-family dropout; current probability default-plus-indicator; train-fold-only median/conditional imputation plus missing flags; and a pattern-specific fallback model trained only where a predefined missingness pattern has adequate support. Keep model capacity and ticket selection fixed where possible.
5. Add a per-lane partial-coverage rank baseline that ranks only observed boats but explicitly normalizes the available comparison set and records the number of observed lanes. Do not silently compare scores computed from different denominators; test whether missing boats create unfair score inflation or deflation.
6. Test synthetic masking on complete historical races at realistic, empirically observed rates and patterns. Mask entire feature families, individual lanes, and correlated groups of fields; compare prediction degradation against naturally missing races. Synthetic masking tests robustness but cannot establish the real-world missingness mechanism.
7. Fit all imputation parameters and missingness-pattern thresholds on training data only. Apply unchanged to later validation/test periods. No full-dataset imputation, random race splitting across the same meeting, or outcome-informed imputation at live prediction time.
8. Report proper probabilistic scores and calibration, plus fixed six-ticket coverage, hit rate, ROI, drawdown, prediction availability, and subgroup performance by missingness pattern. Include counts and uncertainty intervals; a policy that improves score only by excluding difficult races is not an acceptable win.

### Validation gate and team handoff
- Knowledge team: maintain source- and field-specific missingness reason/coverage definitions and identify which fields are genuinely available before each prediction cutoff.
- Logic team: implement a diagnostic missingness matrix and isolated candidate policies; preserve current rank and probability baselines unchanged.
- Validation team: run paired chronological/meeting-separated tests and synthetic masking; isolate the effect of missingness policy from ranking/model changes.
- Integration team: promote a candidate only after repeated out-of-sample improvement, adequate coverage, stable subgroup behavior, and no material six-ticket ROI/hit-rate degradation. If missingness indicators merely encode venue/source workflow, require a transportability test before use.

### Batch 155 validation warning
Missing indicators are not automatically predictive or beneficial, and complete-case deletion is not automatically wrong in every setting. The repository inspection establishes a concrete policy mismatch between the two current predictors, not that either policy currently causes poor results. No measured hit-rate or ROI gain is established. This batch authorizes diagnostic and controlled candidate testing only; production logic remains unchanged.


## Batch 156 — Fixed six-ticket selection as a constrained decision problem

### Repository inspection and concrete model behavior
- The current frozen probability model enumerates all 120 ordered trifecta outcomes from the six boats using a Plackett–Luce-style sequential ranking distribution. Its probabilities are normalized over the complete outcome space.
- The current six-ticket construction is not simply the six largest individual probabilities: it selects three highest-probability combinations sharing the single highest-utility first-place lane as `main`, then three highest-probability combinations whose first-place lane differs as `backup`. It records the sum of those six probabilities as `six_ticket_probability`.
- Therefore the current rule intentionally imposes a first-place-axis split. This may protect against a wrong top-boat call, but it can sacrifice total six-ticket hit probability relative to an unconstrained global top-six selection. The size of that trade-off is not known until evaluated on settled, point-in-time races.
- The code-level observation is specific to `trifecta_live_model.py`; it does not establish that the current rule is poor or that another rule will improve hit rate or return.

### Research synthesis
- Portfolio-selection research on “picking winners” formalizes the value of choosing a set of candidate solutions rather than evaluating each pick in isolation. It emphasizes that portfolio construction depends on the objective and on dependence among candidate payoffs; diversification is not automatically beneficial in every setting. <https://journals.sagepub.com/doi/10.1111/poms.14013>
- This literature is only a conceptual guide here. Within one boat race, the 120 exact ordered trifecta outcomes are mutually exclusive and exhaustive. Consequently, for six distinct tickets with equal stake, the probability that at least one ticket hits is exactly the sum of the six selected outcome probabilities. There is no within-race overlap benefit to be gained by treating mutually exclusive trifecta outcomes as correlated events.
- Expected hit probability and expected monetary return are different objectives. For a ticket with calibrated probability p and a point-in-time gross payout estimate O per unit stake, its simple expected gross return is p × O. With six equal fixed stakes, total expected return is the sum across selected tickets; a high-probability ticket is not necessarily the best-value ticket if its payout is sufficiently low.
- Multi-outcome betting research also warns that evaluating each outcome in isolation can miss interactions in wealth/utility objectives, and that an apparently attractive portfolio rule can lose when market odds already reflect probabilities or include a margin. This is a reason to keep utility/odds-based selection as a separate candidate, not to import Kelly staking or increase stakes into this fixed-budget project. <https://onlinelibrary.wiley.com/doi/full/10.1111/boer.12474>

### Candidate selection policies — shadow comparison only
Keep the six-ticket budget fixed at the existing 3 main + 3 backup format and compare:
1. **Current split baseline:** existing three combinations on the top first-place axis plus three combinations across other first-place axes.
2. **Global top-six probability:** select the six largest calibrated trifecta probabilities from all 120 outcomes. This is the direct hit-probability-maximizing benchmark for six distinct equal-stake tickets.
3. **Role-constrained probability:** choose three main tickets from the top first-place axis and three backups from other axes, but explicitly optimize the combined six-ticket probability rather than relying on independent top-three sorting if any role/eligibility constraints are later added.
4. **Probability × payout-value candidate:** rank eligible tickets using calibrated probability and a payout estimate captured at the same decision cutoff. Evaluate expected gross return separately from hit probability; do not use final closing odds or realized payout to choose a historical ticket.
5. **Upside-preserving constrained candidate:** reserve at most one or two backup slots for lower-probability, higher-estimated-return outcomes only when their point-in-time expected value and uncertainty justify the trade. Keep the exact slot rule fixed before validation; do not hand-pick longshots after seeing results.

### Required evaluation design
- Reconstruct the full 120-outcome probability vector and the six selected tickets for every race from immutable, prediction-time inputs. Confirm probabilities sum to one and tickets are six unique valid permutations.
- Use strictly chronological, meeting-separated evaluation. All probability calibration, payout-estimation parameters, thresholds, and slot rules must be learned or fixed using training/earlier validation data only.
- For each policy report: six-ticket hit rate, main-only hit rate, backup-only hit rate, total stake, gross return, ROI, net profit, drawdown, average and median payout on hits, and race coverage. Report confidence intervals and per-venue / per-course / probability-band slices with sample counts.
- Add a decomposition: (a) selection effect with the probability model frozen; (b) calibration effect with ticket selection frozen; (c) payout-estimation/value effect with both held fixed. This prevents a ticket-selection change from being credited for an unrelated model-probability change.
- For the hit-rate-only comparison, verify empirically that global top-six has at least as much summed model probability as any other six-ticket set on each race; this is a mathematical selection benchmark, not proof that the model probabilities are calibrated.
- For return comparisons, use odds/payout snapshots available at the actual decision time, record their timestamp and source, and quantify missing/stale odds coverage. Treat pari-mutuel payout estimates as noisy because the pool and final payout can move after the snapshot.
- Preserve a no-bet/low-confidence diagnostic separately if desired, but do not let exclusion of difficult races inflate the headline result. The user's fixed six-ticket simulation remains the primary comparable series.

### Team handoff and adoption gate
- Knowledge team: document the source, timestamp, unit, and coverage of any odds/payout snapshot; distinguish estimated odds from official settled payout.
- Logic team: build a deterministic shadow selector that consumes the existing 120 probabilities and optional point-in-time payout estimates. Do not modify the frozen probability model or production ticket rule.
- Validation team: run all candidate selectors on identical settled races and exact same input snapshots; use paired race-level differences and date/meeting block bootstrap intervals.
- Integration team: adopt only if repeated out-of-sample tests show a meaningful improvement in the intended objective without unacceptable deterioration in the other objective, and the result survives venue/course and odds-coverage checks. If no candidate wins clearly, retain the current rule.

### Batch 156 validation warning
This batch identifies an explicit, testable decision layer in the current model: the first-place-axis split versus global top-six selection. It does not establish a measured improvement in hit rate, ROI, or profit. The research literature on candidate portfolios is not direct evidence for boat-race trifecta profitability, and market odds may already incorporate much of the available information. All alternatives remain shadow-only; production logic and stake size remain unchanged.


## Batch 157 — Stage-wise calibration audit of first-, second-, and third-place probabilities

### Repository inspection and motivation
- The frozen probability model `pairwise_plackett_luce_2025_v1` was trained on 54,815 races from 2025-01-01 through 2025-12-31, using 822,225 pair rows. Its live inference constructs six racer utilities from pairwise logits, then generates each ordered trifecta probability through a sequential Plackett–Luce calculation.
- For an ordered outcome A-B-C, the model probability factorizes as P(A first) × P(B second | A first) × P(C third | A and B first). The six-ticket selector consumes the final joint probabilities, but a good first-place probability alone does not establish that the conditional second- and third-place probabilities are reliable.
- The latest stored second/third-ordering evaluation is still marked `insufficient_sample`: it records 180 exact-input replay rows, but zero settled valid joined rows and zero settled dates against a five-date minimum. The recorded replay parity is 180/180, but this is an inference-reproducibility result, not evidence of predictive calibration or profitability.
- This audit is therefore a diagnostic addition to the existing full-distribution and subgroup-calibration work, not a claim that a new calibration defect has already been measured.

### Research basis
- Strictly proper scoring rules reward reporting a coherent probability distribution truthfully in expectation. For finite outcome spaces, multiclass Brier and logarithmic scores evaluate the complete probability vector rather than only whether the top-ranked outcome was correct. <https://www.cmu.edu/dietrich/philosophy/docs/seidenfeld/Proper%20Scoring%20Rules.pdf>
- Conditional probabilities are also legitimate forecast targets: evaluating P(B second | A first) only on races where A actually finished first asks whether the conditional component is calibrated on the population where it is used. This conditional audit must be interpreted with its reduced sample size and selection uncertainty in mind. <https://www.cmu.edu/dietrich/philosophy/docs/seidenfeld/Proper%20Scoring%20Rules.pdf>
- A forecast can rank outcomes well while assigning probabilities that are too sharp or too conservative. Thus rank accuracy, top-1 calibration, exact-trifecta calibration, and conditional stage calibration should be reported as separate properties, not collapsed into one hit-rate metric. <https://www.researchgate.net/publication/353064676_Evaluating_probabilistic_forecasts_of_football_matches_the_case_against_the_ranked_probability_score/fulltext/62393b8854e2be6c993fba39/Evaluating-probabilistic-forecasts-of-football-matches-the-case-against-the-ranked-probability-score.pdf>

### Candidate diagnostics
1. From each frozen 120-outcome vector, derive: (a) six-way first-place marginal probabilities; (b) for each possible first-place lane A, five-way conditional second-place probabilities P(B | A first); and (c) for each ordered pair A-B, four-way conditional third-place probabilities P(C | A and B first). Verify each marginal/conditional vector sums to one within numerical tolerance.
2. Evaluate first-place calibration over all settled races. Evaluate second-place conditional calibration only on races where the predicted first-place lane actually won; evaluate third-place conditional calibration only where the predicted first-two lanes actually finished first and second. Also report oracle-conditioned slices (condition on the actual first lane / actual first-two order) as a diagnostic of conditional component behavior, clearly distinguishing them from the deployable predicted-condition slices.
3. For each stage report reliability tables with sample counts, mean forecast probability, observed frequency, calibration intercept/slope where estimable, multiclass Brier score, and log loss. Clip probabilities only for log-loss numerical stability and disclose the clipping threshold; do not alter the underlying ticket probabilities.
4. Evaluate exact ordered-trifecta calibration separately using predicted-probability bins and the full 120-class multiclass Brier/log score. Sparse exact-combination bins must be merged by a predeclared rule or reported as too sparse; never imply precision from tiny counts.
5. Compare the stage diagnostics across chronological, meeting-separated folds and by venue/course-known coverage. Use confidence intervals clustered or block-resampled by meeting/date, because races within a meeting are not independent observations.
6. Add a decomposition of the six-ticket coverage probability: predicted sum of the six selected joint probabilities versus the empirical hit frequency of those six tickets. Stratify by predicted coverage band and compare predicted versus observed coverage. This directly tests whether the quantity used by the selector is calibrated for the actual six-ticket event.
7. If a calibration correction is tested, fit it on earlier training/validation dates only. Prefer a low-capacity, stage-specific correction and compare against the uncorrected frozen model. Recompute a normalized 120-outcome distribution after correction; never independently rescale individual trifecta cells in a way that breaks probability coherence.
8. Keep model ranking and ticket selection fixed during the first calibration experiment. Only after calibration is evaluated independently should a separate experiment test whether corrected probabilities change the selected six tickets and improve fixed-budget outcomes.

### Team handoff and adoption gate
- Knowledge team: define exact settlement labels and the conditional population for each finishing position; track the number of eligible races at every stage.
- Logic team: build a read-only diagnostic that factorizes the existing probability vector and reports stage-wise reliability without changing inference.
- Validation team: use chronological and meeting-separated holdouts, meeting/date block uncertainty intervals, and an untouched final period. Enforce the existing minimum settled-date gate; the current zero-settled-row evaluation is not eligible for a performance conclusion.
- Integration team: consider a correction only if it improves held-out probabilistic scores and calibration without reducing data coverage or destabilizing the 120-outcome distribution; separately require fixed six-ticket hit-rate/ROI evaluation before any selector change.

### Batch 157 validation warning
The code inspection confirms the sequential factorization and the stored evaluation's insufficient-sample status. It does not show that any particular stage is miscalibrated, nor that stage-wise correction will improve six-ticket hit rate or ROI. Exact-input parity verifies reproducibility only. This batch authorizes diagnostic shadow work; the frozen model, ticket selector, production predictions, and stake size remain unchanged.


## Batch 158 — Reconcile portfolio-selection research with existing paired audits

### Why this reconciliation is necessary
- A repository-wide tree and report audit found that several ticket-allocation and axis-diversification experiments already exist outside the knowledge-base narrative. Batch 156's proposed comparisons must not be treated as wholly new or as untested hypotheses without first reconciling these artifacts.
- The audit distinguishes different cohorts and estimands. Their counts/results must not be pooled or casually compared because race dates, input sources, policies, and settlement/provenance gates differ.

### Verified empirical evidence already present in the branch
1. **Backup portfolio complementarity** — `BACKUP_PORTFOLIO_COMPLEMENTARITY_AUDIT_20261222.md`: 2,071 paired races (2026-11-25 to 2026-12-21), with a 1,607-race train period and 464-race holdout. Baseline scored 448 hits / 21.63% / 72.75% ROI. `fixed_2_axes` scored 487 / 23.52% / 68.35%; `conc3_to3_else2` scored 484 / 23.37% / 69.70%. Higher hit rates did not yield higher aggregate ROI. The report found genuine candidate-only hits, but baseline-only missed payouts were larger in aggregate. Fixed mixes did not generalize consistently; decision: HOLD / NO ADOPTION.
2. **Axis policy forward validation** — `AXIS_POLICY_HOLDOUT_AUDIT_20261222.md`: train 1,607 races and held-out test 464 races. Training selected `fixed_3_axes` with only +0.17 percentage points ROI over baseline. On the untouched test, it had +2.37pp hit rate and +4.48pp ROI relative to baseline, but absolute ROI was only 54.39% (both policies materially loss-making). Other test policies scored higher, but selecting among them after viewing the holdout would leak test outcomes. Decision: research-only; no adoption.
3. **Fixed-budget hybrid fill** — `FIXED_BUDGET_HYBRID_FILL_TEST_20261222.md`: 554 paired settled races. The fixed-six hybrid scored 149 hits / 26.90% / 86.08% ROI, versus current six 157 / 28.34% / 61.59% and saved baseline six 86 / 15.52% / 73.55%. It improved return over current six in this retrospective cohort but remained loss-making and had lower hit rate. The variable-ticket hybrid's 87.61% ROI is not directly budget-comparable because ticket count and stake differed. Decision: shadow only.
4. **Independent opposition audit** — `AFTERNOON_OPPOSITION_AUDIT_20261225.md`: runner-up axis swap underperformed current axis on 1,572 paired races (16.48% vs 16.67% hit rate; 62.88% vs 63.27% ROI). A separate 1,915-race daily three-axis result showed +0.94pp hits and +3.24pp ROI versus baseline, but aggregate ROI was 70.20% and protocol sensitivity remained. Seven-day backup blend comparisons were all loss-making and uncertainty intervals were wide; the k=1 ROI lead reversed when one date was removed. The audit also reiterates that the latest second/third-ordering exact-input subset had 180 rows but zero settled joined rows and was not representative by default.
5. These reports are branch artifacts from separate tests; their results are not interchangeable. In particular, the 180-row exact-input parity check validates inference reproducibility, not outcomes, and must not be mixed with the 554-, 1,034-, 1,572-, 1,915-, 2,071-, or 464-race portfolio cohorts.

### Updated interpretation for Batch 156
- The current three-main / three-backup selection problem is already being actively tested through axis diversification, backup complementarity, fixed-budget hybrid fill, and forward validation.
- Therefore, do not spend another cycle merely re-running generic “global top-six vs diversified six” retrospective comparisons. The next genuinely distinct test should isolate whether the frozen probability model's 120-outcome distribution adds value to ticket selection over the existing empirical policy families, using exact same race IDs, same prediction-time cutoffs, same six unique tickets, and identical ¥600 total stake.
- The global top-six probability selector is a useful mathematical benchmark only if the full 120-outcome probabilities are available and point-in-time valid. Its summed model probability is the model's claimed coverage, not verified coverage until calibrated against settled outcomes.
- Keep probability-driven selection, axis-diversification policies, and legacy baseline as separate arms. Do not splice their best historical components after looking at holdout results. Define a training-only rule or a small predeclared set, then lock it prospectively.
- Compare both hit rate and ROI, plus return concentration, maximum drawdown, per-date stability, venue/course slices, unique-ticket count, and prediction coverage. Keep refunds and voided races accounted for consistently; the fixed-six stake denominator must remain ¥600 for every eligible race.

### Team handoff and decision
- Knowledge team: maintain a single experiment ledger linking each policy name to its source script, artifact, cohort dates, input cutoff, and stake/ticket definition.
- Logic team: create a deterministic bridge that exports the full 120-outcome probability vector and compares selectors on common race IDs; do not retrain or recalibrate the frozen model in this selector experiment.
- Validation team: independently reconcile row counts and settlement joins, freeze a later untouched date window, and report paired race-level differences with date/meeting block uncertainty intervals.
- Integration team: use existing negative and mixed findings as controls; no candidate is adopted unless a genuinely later prospective lock confirms the intended hit-rate/ROI trade-off and absolute economics are acceptable.

### Batch 158 validation warning
The figures above are transcribed from named committed research reports, not newly recomputed in this batch. They establish that several diversification and hybrid policies have already been tested, with mixed relative hit-rate/ROI trade-offs but no profitable aggregate result in the cited cohorts. Different cohort sizes and dates are not directly comparable. This reconciliation does not establish a winning ticket selector. Production logic, live picks, and stake size remain unchanged.


## Batch 159 — Heavy-tailed payout concentration, refund accounting, and ROI uncertainty

### Repository evidence motivating this batch
- Existing paired portfolio reports show large differences between hit rate and ROI: in the 2,071-race backup comparison, alternatives gained hits while losing aggregate return; in the 554-race fixed-six hybrid, hit rate was lower than current while ROI was higher. This indicates that a small number of high-payout outcomes can materially affect return rankings.
- The 2026-12-25 opposition audit explicitly states that refunds were excluded from several comparisons and that the backup-blend evaluator had `refunds_accounted=false`. It also reports wide paired-bootstrap intervals for the short seven-day comparison and a k=1 ROI lead that reverses when one date is removed.
- Therefore a point-estimate ROI leaderboard can overstate confidence, especially when a few large payouts dominate and returned/voided stakes are handled inconsistently. The current batch addresses the accounting and uncertainty layer; it does not alter any pick logic.

### Research basis
- Horse-racing return studies document that realized returns vary systematically across odds bands and that longshot returns are particularly poor on average in some markets; the return distribution is not well summarized by strike rate alone. This is a useful warning about payout heterogeneity, not a transferable claim that boat-race odds have the same bias. <https://lukestein.com/files/barnes-stein-horsebetting.pdf>
- Empirical betting-market research also finds that historical odds-based strategies do not automatically deliver positive expected returns, even when market biases are observed. Therefore an apparent high-payout subgroup or longshot effect must be independently tested in the relevant market and period. <https://onlinelibrary.wiley.com/doi/10.1111/joes.12473>
- Track-blocked bootstrap intervals have been used in empirical racing-market analysis, illustrating why clustered resampling is preferable to treating all observations as independent when observations share a venue or event environment. <https://jacobslevycenter.wharton.upenn.edu/wp-content/uploads/2019/10/Parallax-and-Tax-10.11.19.pdf>

### Required return-ledger contract
For every race and every ticket policy, persist the same auditable fields:
- race key, prediction timestamp, policy version, six ordered tickets, ticket uniqueness count, stake per ticket, purchased stake, official settlement state, official payout, refund amount, and source timestamp/reference;
- distinguish a winning settled ticket, losing settled ticket, voided race, cancelled ticket, returned lane/ticket, missing result, and unresolved settlement. Missing is never silently converted to zero return;
- retain both gross official payout and returned stake as separate columns. Reconcile the sum of ticket-level payouts/refunds to the official race payout page where available.

Report two clearly labeled denominator conventions:
1. **Purchased-stake ROI (primary comparability):** total official cash returned, including refunds, divided by total purchased stake. This answers what happened to the amount committed at purchase.
2. **Effective-risk ROI (diagnostic):** total official cash returned excluding returned stake, divided by purchased stake minus returned stake. This estimates return on money actually exposed to race risk. If effective stake is zero, the race contributes no effective-risk denominator and must be counted separately.
Do not switch between these definitions across reports. Never subtract refunds from cash return and also remove them from the stake denominator without labeling the resulting statistic.

### Robustness and concentration diagnostics
- Compute each policy's total return contribution by race and by date. Report the top 1, top 3, and top 5 winning races' share of gross return; the top payout's share of net profit; and ROI after removing the single largest winning payout as a sensitivity diagnostic, never as the headline result.
- Report hit count, payout median, payout 90th/95th percentiles, maximum payout, losing-run length, chronological drawdown, and date-level net-return dispersion alongside ROI.
- For paired policy comparisons, compute race-level differences in hit indicator, cash return, purchased stake, and net profit on identical race keys. Keep the comparison paired; do not compare unmatched policy cohorts.
- Use date/week contiguous-block bootstrap as the primary temporal uncertainty method, with meeting-block bootstrap as a secondary venue/meeting sensitivity. Resample blocks, then recompute the ratio of aggregate total returns to aggregate stakes in every replicate. Do not average per-race ROI ratios.
- Report the percentile interval and the fraction of bootstrap replicates below break-even ROI=100%. The latter is a stability diagnostic, not the posterior probability that the strategy is profitable.
- Predeclare block length and include a small sensitivity analysis (for example, 3-, 5-, and 7-day blocks) because short windows and changing form/market regimes can make one block length misleading.
- When comparing many candidate policies, mark the best observed candidate as exploratory. Keep one predeclared primary comparison; use a fresh prospective lock to confirm a selected policy rather than treating the highest retrospective ROI as an unbiased winner.
- Do not use an IID ticket bootstrap: multiple tickets belong to the same race and share one mutually exclusive race outcome. Do not resample individual tickets as if independent.

### Team handoff and adoption gate
- Knowledge team: normalize official settlement states and payout/refund semantics across source feeds; record missingness and source conflicts rather than imputing silent zeros.
- Logic team: leave the forecast and six-ticket selector frozen; emit a complete ticket-level ledger and immutable policy IDs.
- Validation team: independently reconcile official payouts/refunds, run paired date-block intervals and concentration diagnostics, and report both ROI denominators.
- Integration team: require consistent positive relative performance on a later untouched prospective lock, complete settlement accounting, acceptable drawdown, and evidence that the result is not carried by one or two exceptional payouts. Absolute ROI remains visible; a relative improvement while below 100% is not profitability.

### Batch 159 validation warning
This is an evaluation-protocol upgrade motivated by verified repository reports; it is not a new backtest and supplies no new measured hit-rate or ROI improvement. Existing comparisons with `refunds_accounted=false` must retain that limitation and must not be retrospectively described as refund-complete. No pick logic, production model, or stake size is changed.

## Batch 160 — Trifecta market-quote coverage and model–market residual validation

### Why this is a distinct test
Earlier work established that odds can serve as a time-stamped benchmark, but did not specify how to compare a full ordered-trifecta probability distribution with the market without creating false probabilities from partial quote coverage. This batch defines that comparison as a shadow diagnostic only.

### Research basis
- Research on deriving probability forecasts from betting odds shows that the method used to remove market margin can change forecast accuracy; normalized inverse odds are a useful baseline, not a universal truth. Shin-style methods have outperformed simple normalization in some fixed-odds datasets, but those findings cannot simply be transferred to Japanese pari-mutuel trifecta pools. (Štrumbelj, 2014, *International Journal of Forecasting*.)
- Research on pari-mutuel markets documents that pool shares and realized frequencies can differ systematically, including favorite–longshot effects; market prices should therefore be treated as an informative benchmark, not ground truth. (Ottaviani & Sørensen, 2009, *American Economic Review*.)
- Pari-mutuel probabilities are also studied as uncertainty intervals rather than necessarily a single perfectly known probability distribution (Montes et al., 2019, *Information Sciences*).

### Proposed protocol (shadow only)
1. **Define the outcome universe.** For a six-boat race, enumerate all 120 ordered first–second–third combinations (6×5×4). Join each quote to the exact race, combination, and capture timestamp. Never normalize a subset of quotes as if it were the complete 120-outcome market.
2. **Enforce point-in-time alignment.** Store quote capture time, odds value, source, and whether the quote is provisional/final. Compare only quotes captured at or before the prediction decision time. Do not use final odds to evaluate a prediction made earlier unless explicitly labelled as a separate closing-market benchmark.
3. **Separate quote types.** Distinguish displayed odds, estimated payout, pool share, and settled payout. Do not invert an estimated payout and call it a probability unless its semantics and pool/commission treatment are established.
4. **Create market baselines only with adequate coverage.** If all 120 valid odds are available at one coherent snapshot, calculate raw inverse-odds weights and normalize them to sum to one as a transparent baseline. Record the normalization factor and coverage. Treat this as a benchmark transformation, not a proven unbiased probability. If coverage is incomplete, retain only quote-level diagnostics; do not fabricate the missing mass.
5. **Compare distributions, not just the selected six tickets.** Evaluate the model and market over the same 120 outcomes using multiclass log loss and Brier score, plus calibration by predicted-probability band. Separately report whether each ranks the realized combination in its top 1/3/6/10. Avoid claiming a market edge from a top-six hit-rate difference alone.
6. **Test residual value without leakage.** On earlier chronological training periods, fit a small, regularized calibration layer using model log-probability, market log-weight, and their interaction. Freeze it before the next time block. Compare model-only, market-only, and blended forecasts on identical settled races. Keep venue/time strata only where sample size supports them.
7. **Keep probability quality and ticket economics separate.** First assess full-distribution scores. Then evaluate the fixed six-ticket portfolio under the same stake, settlement/refund rules, and actual payouts. Report hit rate, purchased-stake ROI, payout concentration, and uncertainty intervals. A better probability score does not guarantee better six-ticket ROI.
8. **Decision gate.** Do not adopt an odds blend unless it improves out-of-time probability scores and demonstrates stable incremental value across multiple chronological blocks, with complete quote coverage and settlement joins. Otherwise retain it as a market-reference diagnostic.

### Failure modes this protocol is designed to prevent
- Treating partial trifecta quotes as a complete probability distribution.
- Mixing provisional and final odds or using post-decision quotes (look-ahead leakage).
- Assuming fixed-odds margin-removal methods are automatically valid for pari-mutuel trifecta pools.
- Calling a model–market disagreement an exploitable edge without calibration and realized-outcome validation.
- Selecting a blend from one profitable date or one unusually large payout.

### Current implementation status
This is a research specification, not a claim that the repository currently has complete 120-combination odds snapshots. Odds-source availability, quote semantics, timestamp coverage, and settled race joins must be audited before any experiment. Production predictions and ticket selection remain unchanged.


## Batch 161 — Race-level selective participation and coverage–risk evaluation

### Why this is distinct
Previous work examined uncertainty, six-ticket construction, and portfolio selection, but did not define a separate decision layer for **whether to place a six-ticket portfolio on a race at all**. This batch keeps race prediction and wagering participation distinct: every eligible race still receives a forecast, while a separate gate may recommend no stake when evidence is weak. This is not a change to the production policy.

### Research basis
- Selective prediction evaluates the trade-off between coverage (the share of cases on which a system acts) and selective risk (error among acted-on cases). Sweeping a predeclared confidence threshold produces a risk–coverage curve rather than a single cherry-picked accuracy number. (El-Yaniv & Wiener, 2010; Geifman & El-Yaniv, 2017; overview and equations summarized in the cited selective-prediction teaching material.)
- A reject option can improve aggregate performance while worsening performance in particular subgroups; therefore, overall coverage–risk curves alone are insufficient. (Shah et al., ICML/PMLR, 2022.)

### Proposed evaluation protocol (shadow only)
1. **Preserve forecast coverage.** Generate and store the ordinary six-ticket prediction for every eligible race, including races later classified as no-bet. Never delete abstained races from prediction-quality reporting.
2. **Separate two decisions.** The forecast layer ranks outcomes and constructs the fixed six-ticket set. A participation layer independently returns `BET` or `PASS`; it must not rewrite the forecast or quietly reduce the ticket count while still reporting a six-ticket policy.
3. **Use only pre-decision signals.** Candidate gate inputs may include calibrated probability mass covered by the six tickets, top-six probability gap, race-level uncertainty, missing/late feature flags, prediction disagreement, and validated market-reference diagnostics. Any market input must obey the point-in-time rules from Batch 160. Do not use realized payout, post-start information, final odds unavailable at decision time, or the result.
4. **Predeclare operating points.** On chronological training data, select a small set of target coverages (for example 100%, 90%, 80%, 70%) and a simple threshold rule. Freeze the thresholds before evaluating the next chronological block. Do not search dozens of thresholds and report only the best ROI.
5. **Plot coverage against multiple risks.** At each operating point report exact-trifecta hit rate among bet races, miss rate, and probability-score quality for all forecasted races. For the wagered subset report total stake, total return, purchased-stake ROI, net profit, maximum drawdown, losing-run length, and payout concentration. Include uncertainty intervals using date/week blocks, not independent tickets.
6. **Make the economics of PASS explicit.** A PASS race has zero stake and zero return in the participation policy; it is not a losing bet and must not be counted as a miss in bet-level hit rate. Also report race coverage and total number of skipped opportunities so apparent ROI improvement cannot hide a policy that almost never acts. For whole-period capital accounting, show cumulative cash deployed and net profit across the full calendar window.
7. **Audit subgroup behavior.** Recompute coverage, hit rate, ROI, and uncertainty by venue, race-time band, field/data completeness, confidence band, and other predeclared operational strata where sample size permits. Check whether lower coverage actually lowers risk in each adequately sampled stratum. If a subgroup becomes too small, label it inconclusive rather than pooling it away.
8. **Compare fairly.** Compare always-bet baseline and selective policy on identical race keys, with the same six tickets, unit stake per ticket, settlement/refund rules, and time window. The only changed variable is BET/PASS. Report both the paired difference and absolute policy results. Keep model version, gate version, and threshold provenance immutable.
9. **Control selection uncertainty.** Threshold selection belongs only to training/calibration blocks. Use a later untouched chronological lock for confirmation, then continue prospective shadow tracking. Require adequate distinct dates and meetings; a large count of races from one short period is not a substitute for temporal diversity.
10. **Adoption gate.** A PASS gate remains shadow-only unless it shows repeatable improvement in risk at a useful coverage level, does not merely concentrate exposure in one venue/date, preserves adequate capital deployment, and has stable net-return/drawdown behavior on untouched periods. Positive ROI in a low-coverage slice alone is not sufficient.

### Interpretation and safeguards
- Better selective hit rate is expected to trade off against lower coverage; it does not prove better underlying prediction.
- A higher ROI can arise simply because fewer races are staked, especially when one or two large payouts dominate. Always show coverage, total stake, net profit, payout concentration, and block uncertainty beside ROI.
- Do not interpret a high-confidence subset as a universally safe subset. Confidence rankings may fail or reverse across venues, time bands, and changing data regimes.
- Report forecast quality on all races separately from wager performance on accepted races. This preserves learning from PASS races and prevents survivorship bias.

### Team handoff
- Knowledge team: verify which pre-start uncertainty and completeness signals are reliably available at the actual decision timestamp.
- Logic team: implement a deterministic, versioned BET/PASS shadow gate without modifying the six-ticket forecast.
- Validation team: run the predeclared chronological coverage–risk and paired economics evaluation, including subgroup and date-block uncertainty.
- Integration team: retain PASS as advisory-only until the untouched prospective lock and operational coverage requirements pass.

### Current implementation status
This batch defines a research and evaluation protocol only. No new backtest, measured hit-rate/ROI improvement, or production change is claimed. Existing production forecasts and stake behavior remain unchanged.


## Batch 162 — Top-six selection-conditioned probability calibration

### Why this is distinct
Batch 157 addresses stage-wise first/second/third-place probability calibration, Batch 153 covers subgroup calibration, and Batch 161 separates participation from forecasting. A remaining gap is whether the probability assigned to outcomes **after the six-ticket selector has chosen them** is calibrated for that selected portfolio. Calibration measured over all 120 combinations can look acceptable while the small, high-ranked subset is systematically over- or under-confident. This batch isolates that post-selection diagnostic; it does not change the selector.

### Research basis
- Selective prediction research distinguishes population-level performance from performance conditional on a selection rule; selection can alter the error distribution and invalidate an unconditional reliability claim. (Jin & Ren, *Confidence on the Focal*, JRSS B, 2025.)
- Work on selective prediction with reject options evaluates risk at different coverage levels and emphasizes that a single global score does not characterize all selected subsets. (Shah et al., ICML/PMLR, 2022.)
- Recent work on selective omniprediction studies calibrated predictions and abstention across intersecting groups, reinforcing that calibration should be checked in the decision-relevant subsets rather than inferred from aggregate performance. (Casacuberta & Kanade, NeurIPS 2025.)

### Proposed protocol (diagnostic only)
1. **Freeze the existing selector.** For every race, preserve the full 120-outcome probability vector, its immutable model/version ID, and the exact six combinations selected by the current 3-main/3-backup rule. Do not refit or alter ticket selection for this diagnostic.
2. **Define selected-set events.** For each race define (a) whether the realized trifecta is in the selected six, (b) the sum of the six selected probabilities, (c) the maximum and minimum selected probability, and (d) the probability rank of the realized outcome. Preserve the main-three and backup-three subsets separately.
3. **Test probability-mass calibration.** Group races by predeclared bins of predicted selected-six mass and compare mean predicted mass with the observed frequency that the result lands in the six. Report reliability diagrams, bin counts, uncertainty intervals, and calibration error. This tests whether a nominal 25% or 40% six-ticket mass actually corresponds to that frequency across comparable races.
4. **Avoid the false independence shortcut.** The six ticket probabilities within a race are mutually exclusive outcomes from one race distribution. Aggregate at race level; do not treat 6 tickets × races as independent Bernoulli observations. Use date/week block resampling for uncertainty.
5. **Condition on selection role.** Repeat the selected-mass check for main-three, backup-three, and full-six portfolios. For main/backup, explicitly preserve their selector-defined membership; do not relabel tickets after seeing the result. Report whether the backup set adds realized coverage beyond the main set and whether that incremental coverage matches its predicted probability mass.
6. **Separate calibration from profitability.** First evaluate selected-set Brier score for the binary event and log loss for the realized 120-way outcome. Then, in a separate table, report exact-six hit rate and settlement-based ROI under the fixed stake and refund convention. Better selected-mass calibration is not automatically a better ticket portfolio.
7. **Handle sparse bins honestly.** Predeclare a minimum number of distinct dates and races per bin; merge adjacent probability bins only by a documented rule. If a selected probability range is too sparse, report it as inconclusive rather than smoothing until it appears calibrated.
8. **Selection-aware recalibration test.** If a systematic selected-set calibration error appears, fit a low-complexity calibration map on earlier chronological data using selected-six mass and selector role, then freeze it. Evaluate on a later untouched date block. Do not use recalibration to change ticket membership in the same test.
9. **Audit temporal and venue stability.** Report selected-set reliability by chronological block and by adequately sampled venue groups. A pooled calibration curve must not conceal a reversal or severe miscalibration in a venue/time stratum.
10. **Adoption gate.** This diagnostic may justify probability recalibration only if out-of-time selected-set calibration improves without degrading full-120 outcome scoring or creating material subgroup regressions. No ticket selector or production probability should be changed based on an in-sample reliability curve.

### Failure modes prevented
- Assuming that a globally calibrated 120-outcome distribution guarantees calibrated probability mass for the selector's top six.
- Counting six mutually exclusive tickets as six independent trials.
- Letting backup tickets appear useful solely because their observed hits are compared without their predicted incremental mass.
- Recalibrating on the same races used to report the improvement.
- Confusing probability reliability with realized payout or ROI.

### Team handoff
- Knowledge team: verify exact selector membership and probability-vector provenance for each captured race.
- Logic team: emit selected-six mass and main/backup mass as immutable shadow diagnostics; do not change picks.
- Validation team: evaluate race-level reliability, selected-set Brier/log loss, date-block uncertainty, and temporal/venue stability.
- Integration team: keep any recalibration proposal separate until the untouched chronological test passes.

### Current implementation status
This is a new validation specification, not an executed calibration experiment. It supplies no measured hit-rate, ROI, or probability-calibration improvement. Production model and six-ticket selector remain unchanged.


## Batch 163 — Joint trifecta distribution coherence and marginal consistency

### Why this is distinct
The current probability architecture produces a joint ordered top-three distribution through pairwise racer utilities and a Plackett–Luce-style ranking process. Batch 157 evaluates first/second/third-stage calibration, while Batch 162 evaluates the probability mass of the selected six tickets. This batch addresses a different structural question: **does the joint 120-outcome distribution imply internally coherent win, second-place, and third-place marginals, and do those marginals agree with independently evaluated stage forecasts?** It is a diagnostic of probability construction, not a new ranking or ticket-selection rule.

### Research basis
- Proper scoring rules assess probabilistic forecasts, but no single score fully characterizes forecast quality; complementary scores and decompositions are needed to understand different failure modes. (Gneiting & Raftery, 2007; and the 2025 multivariate scoring-rules review.)
- Multiclass calibration requires checking the relationship between the full probability vector and observed class frequencies; classwise or aggregate checks can reveal different defects. (Kull et al., *Classifier calibration: a survey*, Machine Learning, 2023.)
- Calibration procedures should be fitted on data independent of the data used to train the underlying model; otherwise reported probability quality can be optimistic. (scikit-learn calibration documentation.)

### Proposed protocol (shadow diagnostic)
1. **Preserve the joint distribution.** For each six-boat race, store all 120 ordered trifecta probabilities (P(i,j,k)), race key, decision timestamp, model version, and input snapshot hash. Confirm probabilities are finite, nonnegative, and sum to one within a declared numerical tolerance.
2. **Derive marginals from the same joint distribution.** Compute first-place marginal (P_1(i)=sum_{j
e i,k
e i,j}P(i,j,k)); second-place marginal (P_2(j)=sum_{i
e j,k
e i,j}P(i,j,k)); and third-place marginal (P_3(k)=sum_{i
e k,j
e i,k}P(i,j,k)). Each six-element marginal must sum to one. For every racer, the three marginal probabilities are separate finish-position events, not mutually exclusive across positions.
3. **Derive conditional transition probabilities.** Where (P_1(i)>0), compute (P(2=jmid1=i)) by summing (P(i,j,k)) over valid third-place racers and dividing by (P_1(i)). Where (P(1=i,2=j)>0), compute (P(3=kmid1=i,2=j)) from the corresponding joint slice. Mark zero/near-zero denominators as undefined rather than inserting arbitrary values.
4. **Check mathematical coherence.** Verify that each joint cell equals its chain-rule decomposition within tolerance; all conditional distributions sum to one over legal remaining racers; impossible repeated-racer outcomes have exactly zero mass; and summing conditionals reconstructs the original joint distribution. Log maximum absolute residual and the count of failed race vectors.
5. **Compare against independent stage forecasts.** If separate first-, second-, or third-place heads exist, compare their outputs to the marginals derived from the joint 120-way distribution on identical races. Report per-racer absolute difference, rank correlation, and proper score on realized position labels. Do not average incompatible stage scores into a single opaque number.
6. **Evaluate realized position probabilities.** For each race, score the realized winner under (P_1), the realized second-place racer under (P_2), and the realized third-place racer under (P_3), using multiclass log loss and multiclass Brier score. Also report rank accuracy and calibration diagnostics. This identifies whether an apparent trifecta miss originates in winner probability, runner-up probability, or third-place probability.
7. **Use paired temporal validation.** Compare joint-derived marginals and any independent stage heads on identical settled race keys. Fit any calibration map only on earlier chronological blocks and score it on later untouched blocks. Use date/week block uncertainty and report subgroup results only when adequately sampled.
8. **Keep structural and predictive failures separate.** A normalization/chain-rule violation is an implementation defect even if hit rate looks good. A coherent distribution with poor realized scores is a predictive weakness, not a math bug. Report these categories separately.
9. **Adoption gate.** Repair a demonstrated coherence bug immediately in a shadow branch with regression tests; do not assume the repair improves prediction. Any predictive recalibration or model redesign requires out-of-time gains in position-specific proper scores without worsening the full trifecta score or subgroup stability. No change to ticket selection is implied.

### Failure modes prevented
- Treating first/second/third marginals as three independent forecasts when they must arise consistently from one joint ranking distribution.
- Comparing stage-head scores computed on different race samples or with incompatible denominators.
- Hiding a joint-distribution construction bug behind a respectable aggregate hit rate.
- Mistaking mathematically coherent probabilities for empirically accurate probabilities.
- Fitting calibration on the same races used to claim improvement.

### Team handoff
- Knowledge team: confirm the exact semantics and availability of the stored 120-way probability vectors and any separate stage-head outputs.
- Logic team: add deterministic shadow exports for derived marginals, conditional slices, and coherence residuals without altering picks.
- Validation team: run normalization, chain-rule, conditional-sum, and position-specific proper-score audits on identical settled race keys.
- Integration team: distinguish mandatory mathematical bug fixes from optional predictive changes; keep the latter out of production until chronological validation passes.

### Current implementation status
This is a new diagnostic specification. It does not claim that separate stage heads currently exist or that the audit has been run. No measured hit-rate, ROI, or probability-score improvement is claimed. Production probabilities, predictions, and the six-ticket selector remain unchanged.


## Batch 164 — Selection-aware confidence bounds for small-sample hit-rate claims

### Why this is distinct
Batches 161–163 add participation decisions, selected-six calibration, and joint-distribution coherence. A separate remaining risk is declaring a selected subset "reliable" because its observed hit rate looks high after repeatedly trying thresholds, venues, confidence bands, or time windows. This batch defines a conservative evidence gate for claims about accepted-race hit rate, distinct from ROI evaluation and probability calibration.

### Research basis
- Selection-conditional inference shows that uncertainty statements valid for a random test case may fail for cases chosen by a data-dependent selection rule. The 2025 *Confidence on the focal* framework explicitly studies selection rules including top-K selection and constructs coverage conditional on selection. (Jin & Ren, JRSS B, 2025.)
- Online selective conformal inference highlights that sequential selection can create temporal multiplicity and that calibration data must be chosen carefully; guarantees require assumptions and a valid selection-aware procedure, not merely thresholding an uncertainty score. (Bao et al., JMLR, 2025.)
- Conditional coverage remains difficult: marginal coverage does not imply exact conditional validity for arbitrary covariate subsets, and subgroup claims need careful scope. (Jin et al., JRSS B, 2025.)

### Proposed protocol (shadow evaluation)
1. **Define the claim before analysis.** State whether the target is exact-trifecta hit rate among BET races, selected-six coverage, or a position-specific event. Do not use "accuracy" as an ambiguous umbrella.
2. **Separate discovery from confirmation.** Any search over confidence thresholds, venue subsets, time bands, feature combinations, or candidate gates is exploratory. Freeze one candidate and its threshold on prior chronological data; evaluate it once on a later untouched lock.
3. **Report denominators and intervals.** For every selected subset, show hits, accepted races, distinct dates, distinct meetings, raw rate, and a binomial interval as a descriptive baseline. Because race outcomes can cluster by date/meeting, add date- or meeting-block uncertainty; do not treat tickets from the same race as independent observations.
4. **Use selection-aware calibration where formal coverage claims are desired.** If thresholds or focal races are selected adaptively, ordinary marginal intervals are not automatically valid conditional on selection. Use a method whose assumptions match the actual selection process, or label intervals descriptive/approximate rather than guaranteed.
5. **Control repeated looks.** If monitoring a live shadow policy after every new day, predeclare review cadence and stopping criteria. Repeatedly checking ordinary 95% intervals and stopping at the first favorable result inflates false-positive risk. Use a sequentially valid confidence sequence or a predeclared alpha-spending procedure where formal ongoing claims are required.
6. **Do not overclaim subgroup safety.** A confidence band or venue subset with few distinct dates is inconclusive even if its point estimate is high. Report the number of independent temporal blocks and shrink or suppress unstable subgroup displays rather than presenting tiny samples as reliable.
7. **Keep hit rate separate from economics.** A selection-adjusted hit-rate interval does not establish positive ROI. Report fixed-stake settlement ROI, net profit, payout concentration, drawdown, and block-bootstrap uncertainty separately under the refund convention in Batch 159.
8. **Adoption gate.** No confidence label, BET/PASS threshold, or venue-specific rule is promoted based on a retrospectively selected high hit rate. Require the frozen rule to pass the untouched chronological lock and then prospective monitoring with a declared review schedule.

### Failure modes prevented
- Reusing the same historical races to discover and "confirm" a favorable confidence threshold.
- Treating a high hit rate from a tiny or temporally concentrated subset as robust evidence.
- Assuming an ordinary marginal confidence interval remains valid after adaptive selection.
- Repeated daily peeking until a favorable interval appears.
- Confusing selected-subset hit-rate reliability with profitable wagering.

### Team handoff
- Knowledge team: document how confidence bands, thresholds, and venue/time subsets were chosen and whether repeated looks occurred.
- Logic team: persist the frozen gate ID, threshold, and selection timestamp for every race, including rejected races.
- Validation team: distinguish exploratory estimates from untouched confirmation; report race/date/meeting denominators and selection-aware or explicitly descriptive uncertainty.
- Integration team: block production confidence claims and threshold adoption until the frozen prospective evidence gate is met.

### Current implementation status
This batch is a research and reporting protocol only. No new threshold has been fitted or tested, and no hit-rate, ROI, or calibration improvement is claimed. Production predictions, confidence labels, and ticket selection remain unchanged.


## Batch 165 — Six-ticket regret decomposition: forecast error versus portfolio-selection loss

### Why this is distinct
Previous batches compare candidate six-ticket portfolios, assess selected-set calibration, and evaluate the full 120-way probability distribution. A missing diagnostic is a race-by-race decomposition of **why the realized trifecta was not covered**: was it ranked poorly by the forecast, or did the six-ticket selector fail to include an outcome that the forecast itself ranked highly? This makes model improvement more targeted without changing the production selector.

### Research basis
- Proper scoring rules evaluate full probabilistic forecasts, but their aggregate values can hide different sources of failure; decompositions into reliability, resolution/information, and uncertainty can make model weaknesses actionable. (Conditional decomposition of proper scores, *Quarterly Journal of the Royal Meteorological Society*, 2023.)
- Decision-focused forecast evaluation distinguishes the quality of a probability forecast from the regret caused by the downstream decision rule; the decision's cost relative to a perfect-information oracle can be measured separately. (Decision-focused linear pooling, *International Journal of Forecasting*, 2025.)
- Different proper scoring rules emphasize different aspects of probabilistic forecasts, so ranking quality, probability quality, and realized decision utility should not be collapsed into one metric. (Machete, *Journal of Statistical Planning and Inference*, 2013.)

### Proposed protocol (shadow diagnostic)
1. **Freeze the forecast and selector.** For each settled six-boat race, retain the immutable 120-outcome probability vector, its complete descending ranking with deterministic tie-break rule, the existing 3-main/3-backup six-ticket set, and the official realized ordered trifecta.
2. **Record four distinct events.** (a) Realized outcome rank among all 120; (b) whether it falls in the model's global top six; (c) whether it falls in the actual selected six; and (d) whether it falls in main three or backup three. Never redefine ties or candidate membership after observing the result.
3. **Decompose coverage loss.** Classify misses into: forecast-ranking miss (realized outcome is outside global top six); selector omission (realized outcome is inside global top six but excluded from the actual six); and role-allocation miss (included in six but assigned to a portfolio role whose separate objective failed, while the overall six still covers it). Report counts and rates on identical settled race keys.
4. **Quantify selection regret.** Compare the frozen selector's six-outcome probability mass with the global top-six probability mass from the same forecast. Their difference is a nonnegative per-race selection-mass gap when both sets contain six unique outcomes. Report mean, median, upper quantiles, and date-block uncertainty. This is a diagnostic of probability mass left unused by the selector, not an oracle estimate of true expected payout.
5. **Keep forecast regret separate.** The global top-six set is the best six by the model's own probabilities, not the unknowable true optimal set. Therefore label its observed hit rate and payout as a *model-ranking benchmark*, never as an achievable oracle. The realized-outcome rank and full-120 log/Brier scores measure forecast limitations independently.
6. **Use a two-axis comparison.** Report (i) full-distribution quality: log loss, Brier score, position-specific scores and calibration; and (ii) decision/portfolio outcomes: selected-six coverage, global-top-six benchmark coverage, selection-mass gap, fixed-stake hit rate, purchased-stake ROI, drawdown and payout concentration. Do not infer that closing the selection-mass gap will improve ROI.
7. **Run counterfactual selector tests only in shadow.** On the same frozen probability vectors, compare current 3+3 selector with global top-six, role-constrained top-six, and other predeclared candidates. Keep ticket count and unit stake identical. Use paired race keys, identical settlement/refund accounting, date-block intervals, and a later untouched chronological lock.
8. **Attribute improvement before changing logic.** If most misses are forecast-ranking misses, work on features, race-flow assumptions, and probability estimation. If many are selector omissions with material selection-mass gaps, investigate portfolio construction. If overall six coverage is good but main/backup role metrics differ, investigate role allocation. These are diagnostic priorities, not automatic adoption rules.
9. **Guard against hindsight and multiple testing.** Predeclare candidate selectors and tie-breaking rules; do not enumerate many selector variants and report only the best historical result. Any chosen candidate must be frozen before untouched out-of-time confirmation.
10. **Adoption gate.** No selector change is justified by a smaller probability-mass gap alone. Require repeatable out-of-time improvement in the intended portfolio metric, stable temporal performance, complete settlement accounting, and no material deterioration in full-distribution probability quality.

### Failure modes prevented
- Blaming the probability model for outcomes that were highly ranked but discarded by the ticket selector.
- Blaming the selector when the realized trifecta was ranked poorly across all 120 outcomes.
- Treating the model's own top six as a true oracle or guaranteed profitable portfolio.
- Confusing probability mass captured by six tickets with actual payout-weighted return.
- Changing the selector based on hindsight-selected counterfactuals.

### Team handoff
- Knowledge team: verify settled result joins, immutable 120-way vectors, and exact historical ticket membership.
- Logic team: export global top-six benchmark, actual selected-six membership, and per-race probability-mass gap without changing picks.
- Validation team: produce miss-attribution tables and paired shadow comparisons with date-block uncertainty and full settlement accounting.
- Integration team: direct feature/model work or selector work according to the dominant measured miss category; require untouched confirmation before adoption.

### Current implementation status
This is a research specification and diagnostic proposal, not an executed counterfactual test. The global top six is explicitly only a model-ranking benchmark. No new hit-rate, ROI, or probability-score improvement is claimed. Production forecasts, six-ticket selection, and stake behavior remain unchanged.


## Batch 166 — Shrinkage and stability gate for hybrid model weights

### Why this is distinct
Batch 098 considers combining components with complementary errors, and Batch 152 examines pairwise-probability aggregation. This batch narrows the question to a practical weakness in the user's desired hybrid: **how much should learned weights be trusted when only a limited number of settled races are available or the error relationship changes?** It defines a conservative fallback between a fixed blend and learned weights, rather than assuming that a more adaptive blend is automatically better.

### Research basis
- Forecast-combination research finds that sophisticated estimated weights do not systematically beat simple averages; weight estimation can be unstable under small samples and structural change. (Blanc & Setzer, 2016, *Journal of Business Research*.)
- A review of more than 50 years of forecast-combination research emphasizes the joint role of component accuracy, error diversity, and the instability of combination weights. (Wang, Hyndman, Li & Kang, 2023, *International Journal of Forecasting*.)
- Lichtendahl & Winkler (2020, *International Journal of Forecasting*) show that a weaker component can help when its errors provide genuinely different information, but highly correlated errors can make it redundant or harmful. This supports screening weights and components by out-of-sample behavior, not by in-sample fit alone.

### Proposed protocol (shadow experiment)
1. **Define the components explicitly.** Freeze the probability-model forecast, the legacy/rule-based forecast, and any market-reference forecast as separate immutable versions. Record input timestamps and missingness for each; do not let a component silently change its data window.
2. **Create a common comparison set.** Score all components and every candidate blend on identical settled race keys. Report coverage differences separately; never compare one blend on an easier subset simply because another component's inputs were missing.
3. **Establish simple baselines first.** Evaluate probability-only, legacy-only, and a predeclared fixed blend (for example, equal weight after compatible probability normalization). Fixed blend weights are chosen before the test period and remain unchanged throughout that lock.
4. **Estimate learned weights only inside chronological training windows.** Use a rolling or expanding prior window to estimate weights, then freeze them for the next untouched time block. Apply regularization/shrinkage toward the fixed blend so a small or noisy training sample cannot produce extreme weights. Weight constraints and penalty strength must be predeclared or selected inside nested chronological validation.
5. **Measure weight instability.** For each training window record weight vector, maximum absolute change from the previous window, effective component count, and sensitivity to removing one date or meeting. Flag a learned blend that repeatedly swings between near-0 and near-1 weights.
6. **Use a conservative fallback rule.** If the training sample lacks a predeclared minimum number of distinct dates/meetings, the component error correlation is too uncertain, or the learned weights are unstable under date deletion, revert to the fixed blend for that evaluation block. Do not choose the fallback after observing the block's result.
7. **Check whether diversity is real.** Compute component-specific proper scores and paired race-level error co-movement on prior data. A component is not valuable merely because its predictions differ; it must add out-of-time information without introducing excessive standalone error. Report both marginal skill and incremental blend skill.
8. **Evaluate more than one target.** For 120-way probabilities use log loss and multiclass Brier score; for derived position forecasts use separate position-specific scores; for the frozen six-ticket portfolio report hit rate and settlement-based ROI separately. No one metric can substitute for the others.
9. **Guard against regime drift.** Compare fixed and learned blends across chronological blocks and adequate venue strata. If component performance or error dependence shifts, report the shift and revert to the predeclared conservative blend until new prior data support a revised weight. Do not estimate a weight from the same block it is evaluated on.
10. **Adoption gate.** A learned-weight hybrid is eligible only if it improves the predeclared out-of-time probability score over both component baselines and the fixed blend, with stable weights across multiple chronological blocks. Any six-ticket ROI benefit must be separately demonstrated with identical stakes, settlement/refund accounting, and block uncertainty. Otherwise retain the fixed blend or the stronger standalone component.

### Failure modes prevented
- Assuming a fitted optimal weight is more reliable than a fixed blend.
- Overreacting to a short profitable or unprofitable streak by changing component weights.
- Confusing forecast diversity with useful independent information.
- Comparing blends on different race samples because of missing inputs.
- Claiming that better full-distribution scores automatically improve fixed-six ROI.

### Team handoff
- Knowledge team: verify historical availability, timestamp, and semantic compatibility of each component's probability vector.
- Logic team: expose immutable component probabilities and implement shrinkage/fallback only in a shadow branch.
- Validation team: run nested chronological comparisons, weight-stability diagnostics, date-deletion sensitivity, and identical-race proper-score/portfolio evaluations.
- Integration team: prefer the fixed blend unless learned weights show repeatable out-of-time gains and stable weights; do not alter production on in-sample results.

### Current implementation status
This batch is a targeted hybrid-weight research specification, not an executed experiment. It does not claim a new best blend, measured hit-rate/ROI improvement, or calibrated weight schedule. Production model, existing legacy behavior, and six-ticket selector remain unchanged.


## Batch 167 — Conditional information test for the legacy forecast component

### Why this is distinct
Batch 098 studies complementary component errors, and Batch 166 governs the stability of hybrid weights. This batch answers a prior question that should come **before** weight fitting: does the legacy/rule-based forecast contain outcome-relevant information that is not already represented in the probability model? A forecast can look different, or have a profitable historical streak, without adding conditional predictive information.

### Research basis
- Forecast-encompassing tests ask whether a candidate forecast can improve on a reference forecast after conditioning on the reference, rather than judging each forecast only by its standalone score. This provides a direct framework for testing incremental information. (Chong & Hendry-style forecast-encompassing literature; see the probability-forecast discussion in the linked working paper.)
- Proper scoring rules evaluate the complete probabilistic claim, while conditional score decompositions can distinguish calibration and information contributions and reveal circumstances where a forecast performs poorly. (A conditional decomposition of proper scores, *Quarterly Journal of the Royal Meteorological Society*, 2023.)
- Forecast-combination reviews warn that adding weak or redundant components can degrade accuracy; component inclusion should be justified by out-of-sample contribution, not diversity alone. (Wang, Hyndman, Li & Kang, 2023, *International Journal of Forecasting*.)

### Proposed protocol (pre-weight shadow test)
1. **Freeze the reference and candidate.** For each race, retain the exact 120-outcome probability vector from the probability model and the legacy component's forecast in its original form. Record model versions, timestamps, input coverage, and race key. No re-generation from current data is allowed for historical replay.
2. **Build one common settled sample.** Include only race keys with both forecasts, a valid official settled trifecta, and complete settlement status. Publish excluded-race counts and reasons. Compare on identical races; do not let missing legacy data create an easier test subset.
3. **Test incremental information, not forecast disagreement.** On chronological training data, fit a predeclared low-complexity combination that predicts the realized outcome using the probability-model forecast as the reference and the legacy forecast as the candidate. Use a regularized coefficient or a small number of predeclared transformations; avoid an unconstrained 120-way model with too many degrees of freedom. The null is that the legacy contribution is zero after conditioning on the probability forecast.
4. **Use cross-fitting / chronological holdouts.** Estimate the incremental coefficient only on earlier races and evaluate it on later untouched blocks. If hyperparameters or transformations are selected, select them inside the training period only. Do not test and tune on the same settled outcomes.
5. **Score the full distribution.** Compare probability-only against the candidate conditional combination on the same held-out races using 120-way log loss and multiclass Brier score. Also report top-rank and position-specific scores as diagnostics; do not replace the full-distribution score with exact-hit rate.
6. **Check calibration and concentration.** For held-out races, compare calibration of the selected outcome probabilities, probability assigned to the realized trifecta, and whether any gain comes from a tiny set of high-confidence races. Report per-date and per-venue blocks only where sample sizes support them.
7. **Keep portfolio outcomes separate.** Freeze the six-ticket selector and stake at the current setting while comparing probability-only and candidate-combined forecasts. Report exact hit rate, settled ROI, refund handling, and date-block uncertainty separately. A better 120-way score does not automatically imply better six-ticket ROI.
8. **Run a negative-control test.** Shuffle legacy forecasts among races within suitable date/venue strata, preserving broad distributions but breaking race-specific alignment. If the apparent gain remains after shuffling, suspect leakage, shared time effects, or an overly flexible combination rather than genuine incremental information.
9. **Require repeatability.** A legacy contribution is credible only if its direction and held-out score gain recur across multiple chronological blocks, survive reasonable date-deletion sensitivity, and are not driven by one venue or one payout outlier. If the coefficient changes sign or the score gain disappears, treat the evidence as inconclusive.
10. **Decision rule.** If the legacy component adds no repeatable conditional proper-score value, do not give it weight merely to preserve a traditional signal; retain it as a diagnostic or longshot candidate generator only if separate ticket-level tests support that role. If it adds stable conditional information, pass the evidence to Batch 166's shrinkage/stability gate before any hybrid weight is considered. Production adoption still requires a separate untouched confirmation.

### Failure modes prevented
- Rewarding the legacy component simply because its picks differ from the probability model.
- Fitting hybrid weights before establishing that the candidate contributes incremental information.
- Confusing an isolated high-payout hit with general predictive improvement.
- Allowing missing-data subsets, leakage, or post-hoc strata to create a false gain.
- Treating a better full-distribution score as proof of higher six-ticket ROI.

### Team handoff
- Knowledge team: confirm that legacy and probability forecasts are timestamp-aligned and semantically comparable, and document any unavailable or non-probabilistic legacy fields.
- Logic team: export immutable per-race component forecasts and a minimal, regularized conditional-combination candidate in shadow only.
- Validation team: run chronological cross-fitting, proper-score comparisons, negative controls, date-block uncertainty, and fixed-selector portfolio evaluation.
- Integration team: pass only a repeatable incremental-information result to the weight-stability gate; otherwise keep legacy logic outside the probability blend and preserve it only where independently validated.

### Current implementation status
This is a new research specification, not an executed replay or a measured model improvement. No new hit-rate, ROI, calibration, or conditional-score gain is claimed. Production predictions, hybrid weights, and six-ticket selection remain unchanged.


## Batch 168 — Paired shadow replay: hit-frequency advantage and legacy upside concentration

### Purpose
This batch executes the first direct, fixed-budget comparison supporting Batch 167. It uses archived race-by-race forecasts rather than inferring old-model performance from aggregate dashboard totals. The question is not whether to blend immediately, but what distinct role the legacy rank model actually contributes.

### Data and strict inclusion
- Joined `data/predictions_probability_shadow.csv`, `data/predictions.csv`, and `data/results_probability_shadow.csv` by date, venue, and race number.
- Required identical `generated_at` timestamps, six unique tickets per model, a settled trifecta result, and a payout record.
- For 2026-12-05 through 2026-12-17, used the contemporaneous rank-model picks recorded in `predictions.csv` where the selection-model field was blank (before the later selector integration).
- For 2026-12-18 through 2026-12-21, used the explicit `baseline_main_candidates` / `baseline_backup_candidates` fields and excluded probability-shadow rows marked as partial-course fallback, so the probability side represented the actual probability candidate rather than the fallback baseline.
- Strict paired sample: **2,517 races across 17 dates**. Excluded 11 early-period timestamp mismatches and 110 later-period rows lacking an eligible pure-probability/baseline pair. Both portfolios were fixed at six distinct 100-yen tickets (600 yen per race).

### Paired results
| Metric | Probability model | Legacy rank model |
|---|---:|---:|
| Settled races | 2,517 | 2,517 |
| Six-ticket hits | 727 | 420 |
| Hit rate | 28.88% | 16.69% |
| Total stake | ¥1,510,200 | ¥1,510,200 |
| Total return | ¥1,005,000 | ¥995,740 |
| ROI | 66.55% | 65.93% |
| Net | -¥505,200 | -¥514,460 |

The probability model's hit-rate advantage was **+12.20 percentage points**. Paired hit discordance: probability-only hits 485 races; legacy-only hits 178; both hit 242; neither hit 1,612. Only 17 races had exactly the same six-ticket set.

### What the legacy component contributes
The 178 legacy-only hits returned ¥722,510 in total, an average winning payout of about **¥4,059**. The 485 probability-only hits returned ¥731,770, an average of about **¥1,509**. Thus, in this sample the legacy model's exclusive hits were much less frequent but substantially more payout-heavy. This is evidence of a distinct upside/longshot profile, not evidence that adding all legacy tickets improves ROI.

### Uncertainty and interpretation
- Overall ROI difference was only **+0.61 percentage points** for the probability model (¥9,260 more return on the same stake).
- A date-cluster bootstrap over the 17 daily blocks gave an approximate 95% interval for the ROI difference of **-13.50 to +13.23 percentage points**. The return advantage is therefore not established; a few large payouts can move ROI materially.
- Both six-ticket portfolios remained loss-making on this sample. A higher hit rate must not be described as profitability.
- This is a paired historical shadow audit, not an untouched final confirmation. It does not estimate a new hybrid weight, and it does not prove that a hybrid selector will capture legacy upside without sacrificing probability-model hits.

### Decision
1. **Keep the probability model as the hit-frequency reference.** Its paired hit-rate advantage is large in this archived sample.
2. **Do not discard legacy signals wholesale.** Its exclusive winning tickets were fewer but carried much higher average payouts, consistent with preserving a limited upside/longshot role.
3. **Do not blend probabilities or replace tickets yet.** The aggregate ROI difference is small and uncertain, and both approaches lose money at the tested fixed stake.
4. **Next experiment:** on the same frozen race set, compare predeclared six-ticket portfolios that reserve 0, 1, or 2 positions for legacy-only candidates while retaining a fixed six-ticket budget. Train/choose any gating rule only on earlier dates, evaluate on later untouched dates, and report hit rate, ROI, exclusive-hit payout distribution, and date-block uncertainty separately. Do not select the best reserve count after viewing the full sample.
5. **Adoption gate:** retain a legacy reserve only if it improves a predeclared out-of-time portfolio objective without materially degrading hit rate, and the result repeats on a later untouched block.

### Research basis
- Incremental predictive validity should be assessed out of sample to avoid overfitting and unstable in-sample conclusions (Pratiwi, Dusseldorp & de Rooij, 2024).
- Conditional predictive-ability testing compares forecast usefulness in different information states and accounts for estimation uncertainty (Giacomini & White, 2006).
- Proper-score decompositions help separate calibration, information content, and conditional forecast weaknesses (2023 study in *Quarterly Journal of the Royal Meteorological Society*).

### Team handoff
- Knowledge team: preserve the timestamp, version, fallback marker, and source provenance for every paired row.
- Logic team: prototype only the predeclared 0/1/2 legacy-ticket reserve policies; leave the probability distribution unchanged in the first selector-only test.
- Validation team: use chronological train/holdout separation, paired race keys, fixed stakes, and date-block uncertainty; report all predeclared variants, not only the winner.
- Integration team: keep production unchanged until the later untouched test confirms a repeatable benefit.

### Current implementation status
A paired historical replay was executed and summarized above. The hit-frequency difference is measurable in this sample; the ROI difference is small and uncertain. The legacy-only wins show a higher-payout profile, but no hybrid portfolio has yet been validated. **No production picks, weights, selector rules, or stakes were changed.**


## Batch 169 — Chronological holdout test of a one-ticket legacy reserve

### Question
Can the legacy rank model's relatively rare, high-payout exclusive hits be retained by reserving only one of six positions, without materially weakening the probability model's hit frequency? This is a selector-only test: the probability distribution itself is not blended or altered.

### Frozen selection rule
- Baseline: the probability model's six tickets in their recorded order.
- Reserve-1: take the first legacy ticket (in the legacy model's recorded order) that is absent from the probability model's six; then fill the remaining five positions with the probability model's tickets in their recorded order, skipping duplicates.
- Reserve-2: take the first two legacy-only tickets, then fill remaining positions from the probability model in order.
- If fewer than the requested number of unique legacy-only tickets exist, fill all remaining slots from probability tickets. Every race retains six distinct tickets and ¥600 total stake.
- This rule uses only archived predictions, not the realized outcome. No re-ranking based on payout or result was used.

### Chronological design
- Training period: 2026-12-05 through 2026-12-17, 2,016 paired settled races.
- Holdout period: 2026-12-18 through 2026-12-21, 501 paired settled races.
- Paired timestamps, race keys, settlement status, six-ticket budget, and the same eligible sample rules as Batch 168 were retained.
- The training comparison was used to select the smallest legacy reserve with the best hit rate, consistent with the stated priority of hit-rate stability before ROI. Reserve-1 was selected: training hit rate 28.92% vs 28.42% for reserve-0; reserve-2 was lower at 28.47%. Reserve-2 had higher training ROI, but it did not satisfy the hit-rate-first selection rule.
- The four-date holdout is short and must be treated as preliminary, not a final independent confirmation.

### Results
| Portfolio | Train hit rate | Train ROI | Holdout hits | Holdout hit rate | Holdout ROI |
|---|---:|---:|---:|---:|---:|
| Reserve-0 (probability six) | 28.42% | 66.48% | 154/501 | 30.74% | 66.83% |
| Reserve-1 | **28.92%** | 69.24% | **160/501** | **31.94%** | **73.88%** |
| Reserve-2 | 28.47% | 72.50% | 147/501 | 29.34% | 67.08% |

On the 501-race holdout, Reserve-1 added 6 net hits (+1.20 percentage points) and ¥21,210 in return versus Reserve-0, improving ROI by 7.06 percentage points (73.88% vs 66.83%). The inserted legacy-only ticket itself won in 10 races; four wins from the probability model's sixth ticket were displaced, leaving a net gain of six hits. Reserve-1 improved holdout hit rate on each of the four dates, while daily ROI was not uniformly higher (three dates improved, one declined).

Reserve-2 did not reproduce its stronger training ROI in the holdout: holdout hit rate was below the probability-only baseline, and ROI was only 67.08%.

### Interpretation and limits
- This is an encouraging **preliminary selector signal** for a one-ticket legacy reserve, not proof of a durable improvement.
- The holdout contains only four daily blocks. One or two payout events can materially change ROI; uncertainty remains wide and date-level generalization is not established.
- All three portfolios remained below break-even ROI. Reserve-1's 73.88% holdout ROI is better than the comparison baseline but is still loss-making.
- The one-ticket reserve rule was chosen from the training period, then applied unchanged to the later holdout. The holdout was not used to choose the reserve count.
- The experiment does not validate a probability blend, a dynamic confidence gate, or a venue-specific override. It only tests one fixed selector position.

### Decision
1. Retain Reserve-1 as a **shadow candidate** for prospective observation; do not deploy it to production.
2. Do not adopt Reserve-2 based on the training ROI peak; its holdout hit rate fell below baseline.
3. Continue recording the probability-six baseline and Reserve-1 side by side on future races, with immutable pre-deadline predictions and identical settlement joins.
4. Require a longer untouched confirmation spanning substantially more dates before adoption. Predeclare hit-rate non-inferiority, ROI improvement, and date-block uncertainty criteria before examining that confirmation period.
5. Keep the probability model's full outcome distribution unchanged; any later forecast-level blend must separately pass Batch 167's incremental-information and Batch 166's stability gates.

### Research basis
- Out-of-sample portfolio comparisons can have low statistical power and are affected by estimation risk; a short apparent advantage should not be treated as conclusive (Kazak & Pohlmeier, 2019, *International Journal of Forecasting*).
- Forecast-combination weights and strategies do not reliably outperform simple benchmarks when estimation is unstable; conservative selection and out-of-sample confirmation are warranted (Blanc & Setzer, 2016, *Journal of Business Research*).
- Robust forecast-combination methods explicitly constrain candidate weights and penalize departures from a reference scheme, supporting conservative rather than unrestricted component inclusion (Roccazzella, Gambetti & Vrins, 2022, *International Journal of Forecasting*).

### Team handoff
- Logic team: preserve Reserve-1 as a fixed shadow selector; do not introduce a learned dynamic gate yet.
- Validation team: accumulate prospective daily paired records and evaluate after a predeclared minimum number of independent dates.
- Integration team: no production change until the longer confirmation passes the predefined gates.
- Knowledge team: keep the rule's exact ticket-ordering and duplicate-handling semantics documented so future replays remain reproducible.

### Current implementation status
The chronological 0/1/2 reserve comparison was executed on archived paired forecasts. Reserve-1 improved both hit rate and ROI in the 501-race four-date holdout, but the sample is too short to establish statistical reliability or profitability. **Shadow candidate only; production picks, weights, selector, and stakes remain unchanged.**


## Batch 169 — One-slot legacy reserve: chronological fixed-six-ticket selector test

### Objective
Test whether the legacy model's lower-frequency, higher-payout exclusive wins can be retained by reserving a very small part of the fixed six-ticket portfolio, without changing the probability model's distribution or estimated weights. This is a selector-only experiment following Batch 168.

### Frozen selector rules
For each eligible paired race:
- **k=0:** retain the six probability-model tickets unchanged.
- **k=1:** retain the first five probability-model tickets in their recorded order; replace only the sixth ticket with the first legacy ticket (legacy main order, then legacy backup order) that is not already among the six probability tickets.
- **k=2:** retain the first four probability tickets; fill two vacancies with the first two distinct legacy-only tickets in the same legacy order.
- Stake remains six distinct tickets × ¥100 = ¥600 per race. No probability weights are retrained, no odds-based selection is used, and no payout-dependent ticket ordering is permitted.
- Eligibility and paired race set follow Batch 168 exactly: same forecast timestamp, valid settled outcome, pre-integration contemporaneous legacy picks for 2026-12-05 to 2026-12-17, and explicit baseline picks with partial-course fallback rows excluded for 2026-12-18 to 2026-12-21.

### Chronological split
- Training/selection period: 2026-12-05 to 2026-12-17, **2,016 races**.
- Untouched later test period: 2026-12-18 to 2026-12-21, **501 races**.
- k is not re-selected using the later test results. Training shows k=1 has the highest hit rate of the three tested rules (28.92% vs 28.42% for k=0 and 28.32% for k=2). k=2 has the highest training ROI, but it loses more probability-model hits and is not chosen for this hit-rate-first experiment. Therefore k=1 is carried forward as the predeclared test candidate based on the training hit-rate criterion.

### Results
| Portfolio | Period | Hits | Hit rate | ROI | Net |
|---|---|---:|---:|---:|---:|
| k=0 probability six | Train | 573/2,016 | 28.42% | 66.48% | -¥405,480 |
| k=1 one legacy reserve | Train | 583/2,016 | 28.92% | 69.24% | -¥372,040 |
| k=2 two legacy reserves | Train | 571/2,016 | 28.32% | 71.89% | -¥340,000 |
| k=0 probability six | Later test | 154/501 | 30.74% | 66.83% | -¥99,720 |
| **k=1 one legacy reserve** | **Later test** | **160/501** | **31.94%** | **73.88%** | **-¥78,510** |
| k=2 two legacy reserves | Later test | 147/501 | 29.34% | 67.08% | -¥98,960 |

### Later-test interpretation
- k=1 vs k=0: **+1.20 percentage points** hit rate and **+7.06 percentage points** ROI; return increased by ¥21,210 on the same ¥300,600 total stake.
- k=1 recorded more hits than k=0 on each of the four later test dates (2026-12-18: 29 vs 27; 12-19: 37 vs 35; 12-20: 51 vs 50; 12-21: 43 vs 42).
- k=1 ROI was higher on three of those four dates; 12-20 was lower. The aggregate return advantage is still sensitive to payout concentration.
- k=2 failed to preserve the hit-rate advantage in the later test (29.34% vs 30.74% for k=0), despite its higher training ROI. This is a warning against selecting reserve size by in-sample ROI alone.
- All three portfolios remained below break-even. k=1 is not profitable and the 501-race/four-date later block is too short to establish durable ROI improvement.

### Decision
**Promote k=1 to a prospective shadow candidate only; do not adopt in production.** It passed this limited later-period check on hit rate and ROI, with the hit-rate lift appearing on all four later dates. However, this is still a small, adjacent chronological test block with payout-sensitive ROI. Keep k=0 as the control and continue prospective paired recording for additional dates before any production change. Do not increase the reserve to two tickets based on the training ROI result.

### Research rationale
Forecast combination research emphasizes out-of-sample evaluation, model accuracy, error diversity, and robustness of the combination rule; adding a component is not automatically beneficial. Simple or constrained rules can be more stable than fitting flexible weights on limited samples (Blanc & Setzer, 2016; Lichtendahl & Winkler, 2020; Wang et al., 2023).

### Team handoff
- Knowledge team: keep the exact paired race key, forecast timestamp, model version, fallback marker, and payout provenance.
- Logic team: maintain k=1 as a shadow-only selector variant; preserve five probability tickets and substitute only the lowest-priority sixth slot with the first unique legacy candidate.
- Validation team: accumulate later prospective dates with k=0 control and k=1 shadow, report paired hit discordance, per-date ROI, payout concentration, and date-block uncertainty. Do not tune k again on the current holdout.
- Integration team: require a materially longer prospective confirmation and no meaningful hit-rate regression before considering adoption.

### Current implementation status
A chronological selector experiment was run on archived paired data. The one-slot reserve improved both hit rate and ROI in the 501-race later block, but the sample is only four dates and both portfolios remain loss-making. This is preliminary evidence, not proof of a stable or profitable improvement. **Production model, live six-ticket selector, stakes, and user-facing predictions remain unchanged.**


## Batch 170 — Extend the one-slot reserve shadow set with a later 144-race paired block

### Objective
Carry Batch 169's fixed six-ticket k=1 candidate into the next available chronological archive block without looking at its outcomes or changing production. This creates a pre-specified comparison artifact that can be scored only after matching official settled results become available.

### Source audit and eligibility
- Read the branch snapshots of `data/predictions_probability_shadow.csv`, `data/predictions.csv`, and `data/results_probability_shadow.csv`.
- Found **144 probability forecasts dated 2026-12-22** with matching same-race legacy baseline rows and identical `generated_at` timestamps.
- All 144 rows use `pairwise_plackett_luce_2025_v1` as the probability model; the baseline six-ticket list is present for all 144.
- Each probability control portfolio has six distinct tickets. A unique legacy-only ticket exists in **141/144** races. In the other three, the legacy six-ticket set is already contained in the probability six-ticket set; to preserve exactly six distinct tickets, the k=1 shadow portfolio falls back to the unchanged probability six rather than dropping a ticket or inventing one.
- At the time of this repository snapshot, `results_probability_shadow.csv` contains settled rows only through 2026-12-21. Therefore the 2026-12-22 block has **no joined settled outcomes yet** in this dataset and is not scored here.

### Captured artifact
Created `data/legacy_reserve_shadow_20261222.csv` with 144 race-level rows and these frozen fields:
- race key (date, venue, race number) and forecast timestamp;
- probability model version and legacy selector identifier;
- probability six-ticket control;
- legacy six-ticket baseline;
- the first unique legacy-only ticket, if any;
- the resulting fixed-six k=1 shadow portfolio;
- settlement status initialized to `pending`.

The file was re-fetched from GitHub and byte-for-byte verified after commit. All 144 rows pass the six-distinct-ticket integrity check for both control and k=1 shadow portfolios.

### Decision and limitations
- This is an **unscored later archive holdout**, not a performance result. No hit rate, ROI, payout advantage, or improvement is claimed.
- Do not tune the reserve rule using this block. Keep the k=1 rule exactly as specified in Batch 169.
- When official results are appended, join only by the full race key and verify settlement/payout status. Exclude voids/refunds from ordinary win/loss denominators and report them separately according to the project's settlement policy.
- Score k=0 and k=1 on exactly the same eligible rows and fixed ¥600 stake. Report paired hit discordance, ROI, payout concentration, per-date results, and date-block uncertainty. If this later block is used for any rule selection, it ceases to be an untouched confirmation block; a still-later block will then be required.

### Research rationale
Time-ordered forecasting evaluations should preserve chronological order; repeated or sequential holdouts are preferable to random splits when the data have temporal dependence, and performance claims require genuinely unseen outcomes (Evaluation Procedures for Forecasting with Spatiotemporal Data, 2021; Tashman, 2000). Forecast-combination methods should be judged on later out-of-sample performance rather than the same data used to choose the rule (Shaub, 2020).

### Team handoff
- Knowledge team: preserve source snapshot, timestamps, model versions, and the pending settlement status.
- Logic team: keep k=1 unchanged and do not generate new candidate variants from the 2026-12-22 outcomes.
- Validation team: score the captured 144 rows only after settled results are present; publish exact join counts and exclusions.
- Integration team: no production action until this block and additional later blocks provide stable evidence.

### Current implementation status
A new 144-race paired shadow artifact was captured and verified. 141 races have a unique legacy-only reserve candidate; 3 safely fall back to the unchanged probability portfolio. The outcome file has no 2026-12-22 settled rows in this snapshot, so the block remains pending and unscored. **Production model, live selector, stakes, and user-facing predictions remain unchanged.**


## Batch 171 — Correct model provenance labels in the one-slot shadow artifact

### Audit finding
A field-level provenance audit compared all 144 rows in `data/legacy_reserve_shadow_20261222.csv` against the contemporaneous 2026-12-22 rows in `data/predictions.csv`. The shadow artifact's `legacy_six` is sourced from the archived `baseline_main_candidates` plus `baseline_backup_candidates` fields, while the probability control comes from the current probability candidate fields. The previous artifact incorrectly populated `legacy_model` with `pairwise_plackett_luce_2025_v1`, the probability model identifier, rather than identifying the legacy baseline source.

### Correction
- Renamed the source identifier value in all 144 rows to `rank_score_baseline_unversioned`.
- This is a descriptive provenance label, not a claim that a formal versioned legacy model exists. The archived baseline candidate fields are the source of the six-ticket comparison.
- Ticket combinations, row keys, forecast timestamps, reserved candidate, and k=1 shadow portfolios are unchanged.
- The field `legacy_model` is retained for schema compatibility; downstream analysis must treat the value as a source-family label and not a model release/version.

### Integrity checks
- Reconciled all 144 shadow rows to 144 same-race 2026-12-22 prediction rows.
- Verified that the six legacy tickets match the concatenation of `baseline_main_candidates` and `baseline_backup_candidates` for every reconciled race.
- Confirmed the probability-model identifier remains separately recorded in `probability_model`.
- No settled 2026-12-22 outcomes are present in `results_probability_shadow.csv` in this repository snapshot (latest settled date: 2026-12-21); therefore the block remains unscored.

### Decision
Treat Batch 170's ticket set as unchanged but use the corrected provenance label for all future analysis. Do not score or promote the candidate based on this correction. The k=1 selector remains shadow-only; production model and user-facing picks remain unchanged.

### Research rationale
Chronological forecast evaluation requires matching the true source procedure, prediction origin, and identical test cases; mislabeled model provenance can invalidate a comparison even when ticket values themselves are correct. Rolling-origin and prequential evaluation must preserve the information available at each forecast origin (Cerqueira et al., 2022; Tashman, 2000). See https://pmc.ncbi.nlm.nih.gov/articles/PMC9718476/ and https://link.springer.com/article/10.1007/s10618-022-00894-5.

### Team handoff
- Knowledge team: preserve the corrected source-family label and distinguish source provenance from formal model version.
- Logic team: no selector change; maintain k=1 as a fixed shadow candidate.
- Validation team: use only matched settled outcomes, exact race keys, and identical fixed-six stake; report pending rows separately.
- Integration team: no production adoption until longer chronological evidence demonstrates robust improvement.

### Current implementation status
The provenance label was corrected without changing any prediction or ticket. The 144-race block is still pending and unscored. **No hit-rate or ROI improvement is claimed; production remains unchanged.**


## Batch 172 — Feature-availability cohort audit for the 2026-12-22 one-slot shadow block

### Measured audit
The 144-row shadow block dated 2026-12-22 was joined by date, venue, and race number to `data/predictions_probability_shadow.csv`. All 144 keys matched. The probability-side forecast metadata shows:
- `generated_at` is the same early-day timestamp (2026-12-22 07:01:02) for all 144 races.
- `course_known_count=0` for all 144; both API and official course-known masks are `000000` throughout.
- `official_snapshot_captured_at` and `official_snapshot_minutes_left` are blank for all 144.
- The corresponding legacy prediction records have `exhibition_count=0` for all 144.
- No settled results dated 2026-12-22 exist in the current `results_probability_shadow.csv`; its latest settled date remains 2026-12-21.

### Interpretation
This is a valid paired comparison of the two six-ticket portfolios at the same race/time origin, but it is specifically an **early-information / before-course-and-exhibition-availability cohort**. It must not be pooled unstratified with later pre-start forecasts that include actual course assignments, exhibition times, or updated official snapshots. The present 144 races cannot establish how the one-slot reserve behaves after those late-arriving inputs become available.

### Validation protocol update
For future shadow evaluation, preserve forecast-origin cohorts separately:
1. Early program cohort: no course/exhibition information available.
2. Updated pre-start cohort: course assignment and/or exhibition information available at forecast time.
3. Near-deadline cohort: latest valid official snapshot, with captured-at timestamp and minutes-to-close.

Compare k=0 and k=1 only within identical race keys and forecast-origin cohorts; do not replace early forecasts with later revisions after seeing outcomes. Report sample count, missingness masks, forecast timestamp, hit rate, ROI, payout concentration, and date-block uncertainty per cohort. If multiple forecasts exist for a race, freeze a predeclared selection rule (e.g. latest snapshot strictly before cutoff) before scoring.

### Decision
Keep the 144-race block as an early-information cohort. Do not merge it into a generic k=1 performance estimate until its results arrive and its cohort label is retained. No production changes and no hit-rate/ROI improvement claim.

### Research basis
Forecast evaluation should respect chronological order and the information actually available at each forecast origin; temporal dependence can make ordinary random splits optimistic, and use of later-arriving information creates leakage. See Cerqueira, Torgo & Mozetič, “Evaluating time series forecasting models: An empirical study on performance estimation methods” (2022), https://pmc.ncbi.nlm.nih.gov/articles/PMC9718476/; and the review of spatiotemporal validation procedures, https://www.mdpi.com/2227-7390/9/6/691.

### Team handoff
- Knowledge team: retain the early-information cohort distinction.
- Logic team: no change to k=0/k=1 selection rule; later-arriving course/exhibition inputs need separate treatment.
- Validation team: score only once settled outcomes arrive, with identical-origin paired comparisons and date-block uncertainty.
- Integration team: keep k=1 shadow-only pending settled, cohort-specific evidence.

**Status: cohort audit complete; 144 rows identified as early-information forecasts; outcomes pending; production unchanged.**


## Batch 173 — Quantify partial-course probability failure and verify the fallback gate

### Paired historical audit
Joined `data/predictions_probability_shadow.csv` to `data/results_probability_shadow.csv` on exact date, venue, and race keys. There are 2,638 paired settled races (2026-12-05 through 2026-12-21), of which 2,585 have nonblank probability outputs and are not explicitly marked as partial-course fallback rows. The partial-course subgroup with valid probability outputs contains 239 races (course-known counts 1–5); another 53 partial-course rows have blank probabilities and are excluded from probability scoring.

For the valid-output subgroup, course-known counts showed severe instability:
- 1 known course: n=55; mean top-1 probability 0.9701 vs observed top-1 hit rate 0.0364; top-1 Brier 0.9060. Six-ticket probability mean 0.4169 vs observed six-ticket hit rate 0.0909; six-ticket Brier 0.1829.
- 2 known courses: n=45; mean top-1 probability 0.6679 vs observed 0.0444; top-1 Brier 0.4429. Six-ticket probability mean 0.8643 vs observed 0.0000; six-ticket Brier 0.7498.
- 3 known courses: n=44; mean top-1 probability 0.5337 vs observed 0.3182; top-1 Brier 0.2331. Six-ticket probability mean 0.9062 vs observed 0.0455; six-ticket Brier 0.7826.
- 4 known courses: n=58; mean top-1 probability 0.4684 vs observed 0.4310; top-1 Brier 0.2052. Six-ticket probability mean 0.5648 vs observed 0.0862; six-ticket Brier 0.3048.
- 5 known courses: n=37; mean top-1 probability 0.3749 vs observed 0.5946; top-1 Brier 0.2698. Six-ticket probability mean 0.3204 vs observed 0.1351; six-ticket Brier 0.1624.

Across the 54 valid forecasts assigning at least 90% to the top-1 lane, only 2 were correct (3.70%); all 54 were in partial-course rows (52 with one known course, 2 with two known courses). These are strong warning signals, but subgroup sample sizes are limited and the results are retrospective diagnostics, not a fresh independent holdout.

### Code-path verification
Inspected `main.py` at the prediction selection path. The current code explicitly checks `0 < course_known_count < 6`, switches the selected picks back to the established rank baseline, marks the model version with `_partial_course_fallback_base`, and blanks `top1_probability`, `six_ticket_probability`, and `probability_mass`. It also records `selection_model=rank_points_v1_partial_course`. Thus the fallback guard is already present in the current branch; no code change was needed in this batch.

### Decision
Keep the partial-course fallback as a hard gate. Never use partial-course probability outputs for calibration, confidence display, six-ticket selection, or ROI ranking. Preserve the rows for diagnostic/audit purposes, but exclude them from probability-model performance claims. Keep zero-course and full-course cohorts separately reported as well; do not assume their performance is interchangeable. No production change and no new improvement claim.

### Validation follow-up
Add an automated assertion to future evaluations: if `0 < course_known_count < 6`, the selected model must be `rank_points_v1_partial_course`, probability fields must be blank, and the model version must carry the fallback suffix. Also report counts by course-known count and prohibit mixing invalid probability rows into Brier/ECE summaries. Probability calibration must compare forecast probabilities with observed event frequencies using proper scores and reliability bins; small high-probability groups should be shown with counts and not interpreted as definitive evidence. See the calibration survey (https://link.springer.com/article/10.1007/s10994-023-06336-7) and forecast reliability guidance (https://iea-wind.org/wp-content/uploads/2022/07/IEAWind_Task36_Recommended_Practice_Part3_2nd_Edition_public.pdf).

### Team handoff
- Knowledge team: retain the measured partial-course failure profile and provenance.
- Logic team: no new change; preserve the existing hard fallback and do not tune around invalid probability outputs.
- Validation team: add assertions and subgroup reporting; use only valid probability outputs for probability calibration.
- Integration team: keep partial-course probability forecasts out of production confidence and selection decisions.

**Status: historical failure quantified; existing fallback guard verified; no production change; no hit-rate/ROI improvement claimed.**


## Batch 174 — Enforce course-cohort isolation in the forward calibration experiment

### Audit finding
A follow-up code review found that `probability_calibration_forward_validation.py` still admitted all nonblank probability rows into one pooled calibrator, including the 1–5-known-course rows that Batch 173 had identified as invalid for probability evaluation. The script displayed course-count subgroup metrics after fitting, but that did not prevent partial-course observations from influencing the fitted sigmoid and isotonic calibrators. It also fitted one global calibrator across the zero-course and full-course regimes, despite the earlier decision not to assume those regimes are interchangeable.

### Research-only correction
Updated `probability_calibration_forward_validation.py`:
- Exclude all rows with `0 < course_known_count < 6` before either fitting or scoring.
- Exclude unsupported course counts and invalid/non-finite probability values, and report their counts.
- Fit and evaluate separate calibrators for `course_known_count=0` and `course_known_count=6`.
- Use whole-calendar-date chronological splits independently inside each cohort; the later dates remain untouched for evaluation.
- Report raw, sigmoid-calibrated, and isotonic-calibrated Brier/log-loss metrics and decile reliability summaries per cohort.
- Keep the script research-only; it does not edit `main.py`, live predictions, ticket selection, or stakes.

### Validation status and decision
The revised script was committed and fetched back from the target branch. Static content checks confirmed the partial-course exclusion and separate cohort fitting are present. The calibration experiment itself has **not yet been executed**, so there are no new Brier/log-loss results and no evidence that either calibrator improves out-of-time performance. A successful script fetch is not a successful model validation.

Keep the current production model and selection logic unchanged. Do not apply either calibrator until the revised experiment has run successfully and each cohort demonstrates stable improvement on untouched future dates. If a cohort lacks sufficient dates or both outcome classes in its training split, report it as insufficient rather than pooling it with the other cohort.

### Team handoff
- Knowledge team: retain the distinction between zero-course and full-course forecast origins.
- Logic team: no production model change; calibration is a separate post-processing research candidate.
- Validation team: run the corrected script and inspect per-cohort raw-vs-calibrated proper scores and reliability deciles.
- Integration team: hold all calibrators until repeated chronological holdouts support adoption.

**Status: calibration leakage-by-cohort defect corrected in research script; source re-fetch verified; experiment execution pending; no hit-rate/ROI improvement claimed; production unchanged.**


## Batch 175 — Forward calibration test results: raw probabilities remain the default

Executed the corrected course-cohort-isolated forward calibration experiment through GitHub Actions. Run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/51810736574 . Workflow completed successfully and uploaded artifact `probability-calibration-forward-validation` (JSON report; artifact ID 17857873240).

### Data and split
- 2,346 usable settled race rows matched to probability forecasts.
- Course-information cohorts: 407 rows with `course_known_count=0`; 1,939 rows with `course_known_count=6`.
- Excluded 239 partial-course rows (counts 1–5) and 53 rows with invalid/blank probabilities; no unsupported course-count rows.
- Both cohorts use the same strict whole-calendar-date chronological split: 2026-12-05 through 12-14 for fitting and 12-15 through 12-21 as untouched test.
- Zero-course cohort: train 279 / test 128. Full-course cohort: train 1,075 / test 864.

### Untouched-test results (six-ticket hit probability calibration)
| Cohort | Method | Test Brier (lower better) | Test log-loss (lower better) | Mean predicted | Observed hit rate |
|---|---|---:|---:|---:|---:|
| 0 known courses | Raw | 0.199941 | 0.589245 | 24.20% | 28.906% |
| 0 known courses | Sigmoid | 0.200838 | 0.590031 | 26.842% | 28.906% |
| 0 known courses | Isotonic | 0.198751 | 0.584412 | 25.219% | 28.906% |
| 6 known courses | Raw | 0.204487 | 0.597572 | 32.846% | 30.208% |
| 6 known courses | Sigmoid | 0.205391 | 0.600330 | 34.016% | 30.208% |
| 6 known courses | Isotonic | 0.207074 | 0.612729 | 34.341% | 30.208% |

### Interpretation and decision
- Sigmoid calibration worsened both proper scores in both cohorts; reject it for now.
- Isotonic was slightly better than raw in the zero-course cohort (Brier -0.001190; log-loss -0.004833), but this is only 128 test races from 7 test dates and the decile reliability bins are small. Treat as an exploratory signal, not an adoption result.
- Isotonic worsened both scores in the full-course cohort (Brier +0.002587; log-loss +0.015157); reject it for now.
- Calibration changes predicted probabilities, not the observed hit rate. This test does not establish an improvement in ticket hit rate or ROI.
- Decision: **HOLD all calibrators; keep raw probabilities**. Require additional rolling forward windows / more untouched dates before reconsidering the zero-course isotonic candidate. Preserve the hard fallback for partial-course counts 1–5.
- Research-only. No production prediction, ticket selection, or stake logic changed.

**Status: forward experiment executed successfully; raw remains default; no hit-rate/ROI improvement claimed; production unchanged.**


## Batch 176 — Expanding-window calibration stability: no robust case for deployment

Added a research-only expanding-window validation script and wired it into the calibration workflow. Run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/51811122424 . Both the original chronological cohort calibration and the new rolling-window script completed successfully; the rolling JSON artifact was downloaded and inspected. The follow-up commit corrected the script's descriptive window-count text; the executed run contains four valid two-date test windows per cohort.

### Design
- Separate `course_known_count=0` and `=6`; exclude partial counts 1–5 and invalid probabilities.
- Expanding training history, with calibrators refit at each origin; evaluate on four consecutive, non-overlapping two-calendar-date test windows.
- The four test windows cover Dec 14–21, 2026. Each window's labels remain outside that window's fit.
- Pooled scores combine the four out-of-time windows, not in-sample predictions.

### Pooled rolling holdout results
| Cohort | Method | Test n | Brier | Log-loss |
|---|---|---:|---:|---:|
| 0 known courses | Raw | 155 | **0.190510** | **0.566972** |
| 0 known courses | Sigmoid | 155 | 0.193132 | 0.573624 |
| 0 known courses | Isotonic | 155 | 0.193045 | 0.572226 |
| 6 known courses | Raw | 980 | 0.206185 | **0.600979** |
| 6 known courses | Sigmoid | 980 | **0.206149** | 0.601698 |
| 6 known courses | Isotonic | 980 | 0.207216 | 0.611248 |

### Decision
- Zero-course cohort: raw probabilities beat both calibrators on both pooled proper scores. The small apparent isotonic gain from the single 60/40 split does not reproduce across the expanding-window test.
- Full-course cohort: sigmoid Brier is effectively tied with raw (0.000036 lower), but log-loss is worse; isotonic is worse on both. This is not a robust, multi-metric improvement.
- Individual two-day windows vary; no calibrator wins consistently enough to justify replacing raw probabilities.
- **Decision: HOLD calibration changes; keep raw probabilities in both cohorts.** Do not tune further on these same test windows; use later newly accumulated dates for the next independent confirmation.
- Observed ticket hit rates are unchanged across methods because only probability values are transformed. This is not evidence of improved hit rate or ROI.
- Research-only; live predictions, ticket choices, stakes, and the partial-course fallback are unchanged.

**Status: rolling stability experiment executed and artifact inspected; no calibrator approved; no hit-rate/ROI improvement claimed; production unchanged.**


## Batch 177 — Course-hybrid freshness gate audit: apparent gain does not survive operational availability check

The earlier course-hybrid forward test reported a large winner-top1 gain on races with six complete pre-race course snapshots (test n=239; +15.07 percentage points). This follow-up tested whether those snapshots were available sufficiently early to be actionable, using the existing `snapshot_minutes_before_deadline` and `snapshot_captured_at` fields. Research-only workflow: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/51812475446 . Artifact `course-hybrid-timeliness-validation` (ID 17858868730) was downloaded and inspected.

### Design
- Source: `data/racer_history.csv`; 25,842 entrant rows, 998 valid six-entrant race records from 2026-12-02 through 2026-12-21 after baseline-feature completeness checks.
- Strict whole-date split: Dec 2–15 train (724 races); Dec 16–21 untouched test (274 races).
- Baseline: mean within-race rank of national and local win rates.
- Hybrid: blend baseline rank with the six unique `snapshot_course_number` ranks; choose weight from 0.0–1.0 in 0.1 increments on training dates only.
- Freshness gate: all six snapshot records must have a capture timestamp and each `snapshot_minutes_before_deadline` must meet the cutoff. Predeclared cutoffs: 5 and 10 minutes.

### Results
| Gate | Train eligible / coverage | Test eligible / coverage | Train-selected weight | Test baseline top1 | Test hybrid top1 | Test hybrid top2 | Test hybrid top4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| No freshness gate (earlier test) | 401 | 239 | 0.8 | 30.54% | 45.61% | 61.51% | 92.05% |
| All six snapshots >=5 min before deadline | 82 / 11.33% | 17 / 6.20% | 0.7 | 52.94% | 47.06% | 76.47% | 100.00% |
| All six snapshots >=10 min before deadline | 26 / 3.59% | 2 / 0.73% | 0.7 | — | — | — | — |

For the 5-minute test subset, hybrid vs baseline top1 was -5.88 pp, top2 +11.76 pp, top4 +11.76 pp; the sample is only 17 races and cannot support a stable conclusion. The 10-minute test has only two races and is unusable for inference.

### Interpretation and decision
- The previous +15.07 pp top1 result is conditional on snapshot availability without a minimum lead-time requirement. It does not establish that the signal is reliably available at a practical decision time.
- With a 5-minute minimum lead, coverage falls to 6.20% of test races and top1 does not improve; top2/top4 gains are descriptive only because n=17.
- A 10-minute gate leaves only two test races.
- **HOLD course-hybrid deployment.** Do not infer the course feature is intrinsically ineffective; rather, its current snapshot availability is too late/sparse for a reliable operational validation.
- Next research priority: improve earlier snapshot capture / point-in-time coverage, then repeat the frozen-weight forward test on newly collected dates. Do not use the same holdout dates to retune.
- This is winner-rank evaluation only, not six-ticket hit rate or ROI. No hit-rate/ROI gain is established.
- Research-only; no production prediction, ticket selection, or stake logic changed.

**Status: freshness audit completed and artifact inspected; course hybrid remains HOLD; snapshot-cadence/coverage is the blocking issue; production unchanged.**


## Batch 178 — Audit of the official course/exhibition ablation: course feature was not actually consumed by the legacy scorer

A source-level and paired-output audit found a material validity issue in the existing 12–20-minute official-beforeinfo ablation. The report had labelled one arm `course_only`, but the legacy `main.predict_race()` metric list contains national win rate, local win rate, motor top-2%, average start timing, and exhibition time; it does **not** contain `course_number`. `race_with_official_beforeinfo()` copies official course number into preview data, but the scorer never ranks or scores that field.

### Reconciliation on the existing 425-race ablation history
- The stored `both` ticket sets (official course + exhibition) are identical to `exhibition_only` in **425/425** races.
- `course_only` ticket sets happen to equal the saved pre-snapshot baseline in 336/425 races, but differ in 89/425. Because the scorer ignores course number, those differences cannot be attributed to a course feature; the `course_only` arm reruns the scorer against the current daily race object, while the baseline is a previously saved prediction. This is a baseline/replay mismatch, not a valid course-only treatment contrast.
- Therefore the earlier aggregate `course_only` result (64/423 hits, 54.035% ROI) must **not** be interpreted as the predictive effect of official course information.
- The `both` = `exhibition_only` identity is consistent with course number being inert in the legacy scorer. It does not show that course is useless; it shows this particular scorer does not consume it.

### Capture pipeline facts
- `.github/workflows/near-deadline-snapshot.yml` schedules official beforeinfo capture every five minutes.
- `official_beforeinfo_snapshot.py` targets races within 120 minutes of deadline and suppresses another capture for the same race for four minutes; this is a nominal capture cadence, not proof of complete per-race coverage.
- The official capture diagnostics last read on 2026-12-26 01:03 JST showed 156 valid race deadlines but zero races in the next 120-minute window, so that run had no preview capture opportunity; this is a time-window condition, not evidence of a parser outage. Historical DOM probe succeeded with all six course, exhibition-time, and ST fields parsed.

### Decision and correction
- Mark the previous legacy 12–20-minute `course_only` arm as **not a valid course-feature experiment**.
- Retain its exhibition-only arm as a separate candidate, but do not adopt it based on this audit alone; its hit rate was below baseline despite higher payout-driven ROI, and all methods remained loss-making.
- Any future course feature must be explicitly added to a research scorer and evaluated with a matched no-course control using the same race, same frozen snapshot, same prediction origin, and untouched chronological holdout.
- No production code, live predictions, ticket selection, or stakes changed.

### Corrected same-race / same-snapshot replay (executed)

A separate control workflow replayed the exact same race object and official snapshot under four conditions. The research branch had 315 complete paired races (314 settled), with no missing race, snapshot, or scorer rows. Artifact: `official-course-feature-control-audit`, run https://github.com/macchi1014-oss/boat-race-auto/actions/runs/51812899937 .

| Variant | Settled | Hits | Hit rate | ROI |
|---|---:|---:|---:|---:|
| No official fields | 314 | 45 | 14.331% | 38.838% |
| Course only | 314 | 45 | 14.331% | 38.838% |
| Exhibition only | 314 | 48 | 15.287% | 68.259% |
| Both | 314 | 48 | 15.287% | 68.259% |

- Course-only tickets equal no-official-fields tickets in **315/315** paired races.
- Both tickets equal exhibition-only tickets in **315/315** paired races.
- This confirms on a matched replay that the legacy scorer does not use official course number. Exhibition-only is a separate candidate with +0.956 pp hits and +29.421 pp ROI in this sample, but it remains loss-making and is not approved for production.
- The earlier main-branch 425-row equality count and this branch's 315-row matched replay are different dataset snapshots; use the matched 315-race control for causal attribution.

**Status: source audit and matched 315-race control completed; previous course-only attribution withdrawn; exhibition-only remains shadow-only; no positive ROI or production improvement established.**


## Batch 179 — Venue × assigned-course prior: strict same-snapshot forward test with fixed six-ticket evaluation

Built an explicit course-aware research scorer because the legacy `predict_race()` does not consume `course_number`. The candidate estimates historical win frequency by venue × assigned course, shrinks the venue estimate toward the global course prior (Laplace smoothing, fixed alpha=20), then blends the course-prior rank with the mean rank of national/local win rates.

### Point-in-time and leakage controls
- Source: `data/racer_history.csv` joined to settled `data/race_results.csv`.
- A race is eligible only when all six entrants have six unique `snapshot_course_number` values, all six rows share the same nonblank `snapshot_captured_at`, and all six positive `snapshot_minutes_before_deadline` values agree within 0.05 minutes.
- Training: 401 races, whole dates 2026-12-02–15 (14 dates).
- Untouched test: 239 races, whole dates 2026-12-16–21 (6 dates).
- Training course priors are expanding-window out-of-fold: each training date uses only earlier dates. Test priors use training dates only.
- Blend weight selected on training six-ticket hit rate (then top-1 winner ranking), not ROI. Selected course-prior weight = 0.4.
- Ticket policy held fixed at 3 main + 3 backup, 600 yen per race. Baseline is a research comparator using mean national/local win-rate ranks; it is not the complete production model.

### Untouched test results
| Method | Hits / 239 | Six-ticket hit rate | ROI |
|---|---:|---:|---:|
| National/local rank baseline | 34 | 14.23% | 31.30% |
| Venue × course prior only | 43 | 17.99% | 70.38% |
| Hybrid (course weight 0.4) | 52 | **21.76%** | 52.78% |

Hybrid vs baseline: +7.53 percentage points hit rate, +10.88 pp top-1 winner rank accuracy, +21.48 pp ROI. Both baseline and hybrid remain materially loss-making; the candidate does not establish positive expected returns.

### Robustness and timing caveats
- Paired results: hybrid-only hits 26 races; baseline-only hits 8.
- Whole-date block bootstrap (5,000 resamples across six test dates): 95% interval for hit-rate difference +3.02 to +10.93 pp. ROI-difference interval -0.36 to +41.17 pp, which includes zero; ROI gain is not statistically established.
- Hybrid hit rate exceeded baseline on 5 of 6 test dates; one date (Dec 16) was worse.
- Lead-time subgroup results were not uniform:
  - 0–1 min: baseline 12.07%, hybrid 22.41% (n=58)
  - 1–3 min: 14.17%, 21.67% (n=120)
  - 3–5 min: 20.45%, 13.64% (n=44; hybrid worse)
  - 5+ min: 5.88%, 41.18% (n=17; too small to trust)
- This heterogeneity means a single 0.4 blend weight is not yet a safe deployment setting. The 3–5 minute result in particular requires a training-only time-conditioned weight experiment and another untouched forward window.

### Decision
**SHADOW CANDIDATE ONLY — do not merge into production.** The hit-rate signal is promising on this holdout, but the sample spans only six test dates, the lead-time effects vary, and ROI uncertainty includes no improvement. Next: train-only freshness-conditioned weight selection, then a new untouched-date test; compare directly against the full live six-ticket model before any adoption.

Artifacts and run:
- Workflow run: https://github.com/macchi1014-oss/boat-race-auto/actions/runs/51813684653
- Artifact ID: 17859251726
- Script: `venue_course_prior_forward_validation.py`
- Workflow: `.github/workflows/venue-course-prior-forward-validation.yml`
- Script commit: `ce63cc6`; script content SHA `eeb129301afa590cc88087510f1359adf02baf32`

**Status: strict same-snapshot forward test and paired date-block robustness completed; promising hit-rate candidate, no proven ROI improvement, production unchanged.**


## Batch 180 — Snapshot cadence and prediction-time availability audit: nominal five-minute trigger does not produce five-minute per-race coverage

Audited the actual GitHub Actions capture configuration, snapshot collectors, and the latest committed quality reports. This is a capture-pipeline audit only; no prediction logic or schedule was changed.

### Pipeline configuration
- `.github/workflows/near-deadline-snapshot.yml` is scheduled at `3-58/5 * * * *`, and captures near-deadline race snapshots, official BOAT RACE before-information, and related research feeds.
- `official_beforeinfo_snapshot.py` is run by that workflow. The existing Batch 178 audit records its four-minute per-race suppression rule.
- The primary `main.yml` prediction pipeline runs at minutes 7, 22, 37, and 52 (15-minute cadence).
- The external scheduler relay can dispatch the near-deadline workflow every five minutes and the main pipeline on 15-minute ticks. The separate `race_snapshot_history_collector.py` merges normal, fast, and official snapshot sources into append-only racer observations.
- Therefore the five-minute workflow schedule is a trigger cadence, not a guarantee that each race receives a complete six-boat observation every five minutes. Workflow queueing, run duration, source availability, and per-race suppression all affect actual intervals.

### Measured capture quality (latest committed report)
Source: `data/official_beforeinfo_asof_audit.json`.
- 16,293 official snapshot rows across 2,680 unique races.
- Repeated capture interval: mean 11.25 minutes, median 11.68 minutes (13,613 intervals), range 4.00–36.68 minutes.
- First complete normal six-boat snapshot occurred a mean 11.22 minutes and median 11.16 minutes before deadline (2,565 races).
- 2,099/2,680 races (78.32%) had an official snapshot at or before the saved prediction time. The remaining 581/2,680 (21.68%) had only post-prediction snapshots; first post-prediction capture arrived a median 2.67 minutes after prediction.
- Of those 581 races, 752 races overall later obtained a complete normal six-boat snapshot after prediction; first complete post-prediction snapshot arrived a median 2.75 minutes after prediction and with a median 5.47 minutes remaining to deadline. These are later observations and cannot be retroactively treated as available to the original forecast.

Source: `data/snapshot_quality_report.json`.
- 264,786 unique racer observations across 44,131 six-boat capture groups; all reported groups contain six boats.
- Course-number coverage across all observations is 32.78%, but varies strongly by lead-time window: 22.74% at 15–30 minutes, 57.19% at 10–15, 79.71% at 5–10, and 92.70% at 0–5.
- Exhibition-time coverage follows a similar timing gradient: 11.05%, 53.47%, 78.50%, and 91.91% respectively.

### Implications for model experiments
- The main bottleneck is not merely the nominal schedule interval. Complete course/exhibition fields become available progressively close to the deadline, and many first complete snapshots arrive after the saved baseline prediction.
- A single "latest snapshot" join can leak later information unless every feature is explicitly joined as-of the forecast timestamp. The existing official-beforeinfo as-of audit correctly distinguishes these cohorts; future experiments must preserve this rule.
- The 12–20-minute official preview shadow has only 315 historical shadow races (314 settled) in its latest report. This is too small to establish stable six-ticket performance or profitability.
- Do not use the 0–5-minute high-coverage cohort to claim a 10–20-minute forecast improvement. Report lead-time cohorts separately and freeze the prediction origin before outcomes.

### Decision and next experiment
- **HOLD any claim that the current capture pipeline provides reliable five-minute per-race coverage.** The measured per-race median repeat interval is 11.68 minutes.
- Do not change the user's scheduler or production workflow as part of this research.
- Next: create a research-only coverage monitor by race and lead-time bucket, recording trigger time, actual capture time, completeness, and as-of-prediction status. Use it to identify whether missed early captures are due to workflow dispatch/queueing, source readiness, or per-race suppression before proposing a schedule change.
- Any new course-hybrid or exhibition refresh must be evaluated only on the snapshot actually available at its frozen prediction time and on a new untouched date window.

**Status: configuration and committed-report audit completed; measured capture cadence is slower than the nominal five-minute trigger; no new hit-rate/ROI improvement established; production and schedules unchanged.**


## Batch 181 — Workflow trigger and serialization audit: scheduled capture cadence is not actually five minutes in the observed run history

Followed the Batch 180 cadence finding into the workflow definitions and the existing schedule_run_audit generated by second_gen_near_deadline_snapshot.py. This audit identifies a concrete operational risk, but does not prove that concurrency is the sole cause of every missed capture.

### Configuration findings
- main.yml runs the prediction workflow on a 15-minute cron (7,22,37,52) and uses concurrency group boat-race-auto-${{ github.ref }} with cancel-in-progress=false and queue=max.
- near-deadline-snapshot.yml has a nominal five-minute cron (3-58/5), also triggers after successful Boat Race Auto workflow completion (workflow_run), and uses the same concurrency group with cancel-in-progress=false and queue=max.
- The near-deadline workflow can therefore be queued behind, or serialize with, the main workflow and other same-ref writers. It is also triggered by both its schedule and every qualifying main-workflow completion, so trigger count is not equivalent to independent scheduled capture opportunities.
- Both workflows contain substantial jobs and have 10- and 12-minute job timeouts respectively. The near-deadline workflow runs multiple capture/audit/shadow steps, not just a lightweight API poll.

### Observed run-history diagnostics (existing committed report)
Source: data/race_snapshot_capture_diagnostics.json; audit scope is the first 100 runs per workflow, all event types, as of the stored 2026-12-21 capture.
- Main workflow: 100 runs = 79 workflow_dispatch + 21 schedule; scheduled-run count 21; largest gap between scheduled run creation timestamps 82.72 minutes.
- Near-deadline workflow: 100 runs = 82 workflow_run + 18 schedule; scheduled-run count 18; largest scheduled-run creation gap 83.12 minutes.
- In the near-deadline workflow's latest five recorded scheduled events, gaps were approximately 42.1–49.9 minutes; the main workflow's latest five scheduled gaps were approximately 41.8–51.4 minutes.
- Reported created_at to run_started_at queue-delay median and maximum were both zero for the sampled runs. This metric does not measure time waiting for a workflow-level concurrency group before a run is considered started, and therefore cannot rule out serialization effects.
- The diagnostics are historical and stale relative to the current date; they establish a prior pattern, not current live scheduler health.

### Interpretation
- The nominal five-minute cron is not evidenced as a reliable five-minute trigger in the stored GitHub run history. Observed scheduled trigger creation gaps were often 40–50 minutes, with maxima above 80 minutes.
- Shared concurrency plus the workflow_run trigger is a plausible contributor to capture delay and workload contention. However, GitHub scheduled-event delivery delays, queued workflow behavior, and external scheduler relay behavior are not fully separable from this historical report.
- The earlier 11.68-minute median per-race observation interval is consistent with missed or delayed scheduled triggers, but cannot by itself identify which layer caused each gap.

### Decision / next test
- Do not change either production workflow or external scheduler yet. Separating concurrency groups or changing trigger design could alter repository write ordering and should not be done on inference alone.
- The next useful test is a research-only, short rolling audit that stores each workflow run's event, created_at, run_started_at, updated_at, and capture completion timestamp, then compares scheduled-trigger gaps, actual workflow start gaps, and per-race snapshot gaps.
- If repeated fresh observations confirm serialization, propose a minimal isolated capture workflow or separate concurrency group on the research branch first; verify append-only writes and race-key deduplication before considering production.

**Status: workflow definitions and existing 100-run diagnostics audited; shared concurrency and sparse scheduled-event delivery identified as plausible bottlenecks, not proven sole causes; no workflow, scheduler, prediction, ticket, or stake settings changed.**


## Batch 182 — Partial official snapshots can mask earlier usable values in prediction-time joins

### Code-path audit
- `official_beforeinfo_snapshot.py` intentionally saves a capture whenever at least one counted field exists; it does not require all six boats to have complete exhibition time, course, and ST. This preserves partial observations, which is useful for research.
- `snapshot_storage.latest_by_race()` returns one latest row per race, not the latest valid value per field.
- More importantly, `official_beforeinfo_asof_audit.py` builds all pre-prediction candidates, then selects exactly one row with `max(eligible, key=captured_at)`. It evaluates that row's six-boat completeness and field availability; it does not fall back to an earlier pre-prediction snapshot for fields missing from the latest row.
- Therefore, if a race first has a complete snapshot and a later capture is partial (e.g. one field temporarily blank or a page only partly populated), the latest-row selector can discard usable earlier values. This is a demonstrated code-path risk, not yet a measured count of affected races.

### Related source-readiness evidence
- The stored 2026-12-22 diagnostics show three official pages returned HTTP-successful HTML with the expected table containers but blank exhibition/start cells and zero matching start selectors. Those cases were deferred as “preview fields not yet available or unrecognized”; the DOM samples show blank cells rather than a network failure. Sample size is only three, so this is not a general publication-time estimate.
- The parser also has a successful historical probe on 2026-12-03 with six exhibition times, six courses, and six ST values. That supports the view that the parser can work on populated pages, but it does not prove every current DOM variant is handled.

### Recommended isolated test
1. For each race and prediction timestamp, compare the current latest-single-row selection against a field-wise as-of selector that chooses the latest non-null value per boat and field, with every source timestamp constrained to be at or before prediction time.
2. Keep course, exhibition time, ST numeric value, and ST status flag separate; do not carry a numeric ST across an F/L/unknown status change.
3. Report the number of races/boats/fields recovered, value age at prediction, conflicts between captures, and whether the recovered values alter frozen predictions. Evaluate hit rate and ROI only on an identical settled-race cohort with fixed tickets and stake.
4. Keep the current production selector unchanged until a chronological replay shows the fallback is leakage-safe and improves data coverage without degrading prediction quality.

**Decision: HOLD.** A field-wise as-of fallback is a worthwhile research candidate, but no recovered-row count or prediction/ROI gain has yet been measured. No production code, workflow, schedule, or ticket logic changed in this batch.


## Batch 183 — Field-wise as-of fallback replay: no valid historical values recovered

### Test scope and method
- Replayed the stored official snapshot partitions for 2026-12-04 through 2026-12-21 against the saved prediction timestamps in `data/predictions.csv`.
- 2,796 prediction rows in the date range; 16,293 official snapshot rows; 2,680 prediction races had at least one official snapshot; 2,099 had at least one snapshot captured no later than the prediction timestamp.
- For each prediction, selected the latest eligible snapshot, then checked missing/invalid boat fields against every earlier eligible snapshot for that same race. All checks were point-in-time safe: no post-prediction capture was considered.
- Validity rules: course must be integer 1–6; exhibition time must be greater than zero (zero is a parser/source placeholder, not a usable lap time); ST value is usable only when numeric and its paired status is NORMAL/F/L; ST status itself must be NORMAL/F/L.

### Results
- 651 races had at least one missing/invalid value in their latest eligible row.
- Across those rows, 12,128 boat-field cells were missing/invalid under the rules above.
- **Zero** valid values were recoverable from earlier pre-prediction snapshots; **zero** races gained a valid field by field-wise fallback.
- An initial nullable-only scan appeared to find six recoverable exhibition-time cells in one race. Inspecting the raw records showed all six were literal `0` values from a capture with no published exhibition values, so these are placeholders and must not be treated as data. This is why non-null-only merging is unsafe.

### Decision
- **Reject field-wise as-of fallback as a coverage-improvement candidate on this dataset.** It produced no valid recovered values across 2,099 point-in-time-covered races.
- Batch 182's code-path concern remains logically possible in other source states, but the measured replay does not support implementing a fallback now. The larger observed issue is that required values were not yet available at any earlier pre-prediction capture, or were absent from the capture history altogether.
- Keep the production selector and parser unchanged. Future work should focus on source publication/readiness and capture timing, not merging older null/placeholder fields. No hit-rate/ROI gain was demonstrated or claimed.


## Batch 184 — Same-day race snapshot source complement audit: lightweight captures add one complete race, but coverage gain is rare

### Scope and point-in-time method
- Compared the two existing same-day race snapshot streams for 2026-12-21: `data/snapshots/race/20261221.part000.jsonl` (552 rows) and `data/snapshots/race_fast/20261221.part000.jsonl` (1,494 rows), against all 144 saved predictions for that date.
- For each prediction, independently selected the latest record from each stream with `captured_at <= generated_at`. No later capture was used.
- Evaluated preview fields for all six lanes: course number (integer 1–6), exhibition time (>0), and start timing (nonblank numeric value). Compared the normal race stream alone with the union of both streams.

### Results
- Both streams had an eligible pre-prediction record for all 144 races.
- Latest normal race stream: 1,683 / 2,592 valid preview cells (64.93%); 91 / 144 races had all 18 preview cells.
- Latest lightweight stream: 714 / 2,592 valid preview cells (27.55%); 36 / 144 races had all 18 preview cells.
- Combining the latest eligible record from each stream added **18 valid cells in exactly one race** (2026-12-21, venue 16, race 12): all six lanes' course, exhibition time, and ST values. Union coverage rose from 64.93% to 65.63% (+0.69 percentage points); fully complete races rose from 91 to 92.
- In that one race, the normal snapshot was captured at 16:01:28 and had no valid values for those 18 cells; the lightweight snapshot at 16:04:41 contained the full set; prediction was generated at 16:15:47. The lightweight capture was therefore 11m06s before prediction and was point-in-time eligible.
- A within-stream field-wise fallback over earlier captures recovered zero additional cells in either stream on this one-day cohort. The observed gain came from a distinct source stream, not from an older record within the same stream.

### Interpretation and decision
- The lightweight stream is not a general replacement for the normal race stream: on this cohort its latest-row preview coverage was substantially lower. However, it did provide a real, complete, prediction-time-safe rescue for one race where the normal stream remained blank.
- This is a small one-day sample and only one rescued race. It does not establish a stable coverage gain or any hit-rate/ROI improvement.
- Keep this as a research-only candidate: a future multi-day replay should quantify how often the lightweight stream uniquely rescues complete or partial fields, how old those values are at prediction time, and whether they change frozen predictions. Do not merge streams in production on this evidence alone.
- No production parser, selector, schedule, prediction, ticket, or stake logic changed.

**Status: cross-stream complement confirmed for one race (18 cells) in 144 predictions; overall preview coverage +0.69pp; HOLD pending multi-day replication; no hit-rate/ROI improvement demonstrated.**


## Batch 185 — Multi-day replication of normal vs lightweight race snapshot complement

### Scope and method
- Replayed saved predictions on 2026-12-04 through 2026-12-13 and 2026-12-21, where both snapshot streams were present in the research branch. (The lightweight partitions for 2026-12-14 through 2026-12-20 were not present in the branch tree, so those dates are not inferred.)
- Prediction-time join: for each race, independently selected the latest normal `race` and lightweight `race_fast` snapshot with `captured_at <= generated_at`.
- Tested 18 preview cells per race: six lanes × course number, exhibition time (>0), and start timing (nonblank). Union counted a cell if either stream had a valid value. Later captures were excluded.

### Results
- 1,680 prediction rows in the 11 observed dates; 1,621 had an eligible pre-prediction record in both streams (59 races had no eligible lightweight record and were excluded from the paired comparison).
- Across the 1,621 paired races (29,178 cells):
  - Normal stream alone: 17,953 valid cells (61.53%).
  - Union of normal + lightweight latest eligible records: 17,971 valid cells (61.59%).
  - Net gain: **18 cells / 0.06 percentage points**, all concentrated in one race.
  - Fully complete races: 961 normal-only vs 962 union.
- By day, 2026-12-04 through 2026-12-13 produced **zero** additional valid cells from the lightweight stream across 1,477 paired predictions. The only observed rescue was the previously documented 2026-12-21 venue 16 race 12, where all 18 cells were supplied by the lightweight record.
- The rescue record was captured 11m06s before the saved prediction. It was therefore point-in-time eligible; it did not rely on lookahead.
- In the paired sample, the lightweight stream did not produce any additional usable field values on the other ten observed dates. It is not a general coverage remedy in this dataset.

### Decision
- The one-race complement is reproducible as a valid observed event, but its frequency is too low to justify production merge or complexity.
- **HOLD** the cross-stream merge. Keep the normal stream as the current input; retain lightweight snapshots for diagnostics and continue only if later data show repeated, material rescues.
- The 59 races without a pre-prediction lightweight capture are missing from paired comparison; do not treat them as evidence of zero potential rescue.
- No prediction candidates, ranking weights, selectors, ticket construction, stake, capture schedule, or production code changed.
- No hit-rate or ROI improvement was tested or demonstrated; this is a data-coverage result only.

**Status: 1,621 paired races / 11 observed dates; +18 valid cells (+0.06pp) in one race; HOLD; no prediction-performance gain established.**


## Batch 186 — Six-ticket ordering integrity and upside-location audit (2026-12-26)

### Purpose
Check whether the stored order of the three main and three backup combinations carries a stable realized signal, and whether the historical high-payout reserve is concentrated in particular ticket positions. This is a diagnostic of the existing six-ticket portfolio, not a proposed reordering rule.

### Method
- Joined `data/predictions.csv` to `data/race_results.csv` on date, stadium, and race number.
- Included settled rows with a winning combination and payout: 4,255 matched races, covering 2026-11-24 through 2026-12-21.
- For each hit, recorded the exact position (1st/2nd/3rd) in main_candidates or backup_candidates. A race can appear once in each group if the same winning combination is duplicated across groups; therefore group-position counts must not be summed as unique race hits.
- Split by selection_model to avoid blending the legacy blank-label period with the later pairwise model. The sample contained 3,701 blank-label rows, 501 `pairwise_plackett_luce_2025_v1`, and 53 partial-course rank-point rows.

### Results
- Main hit positions: 1st 185, 2nd 170, 3rd 149 (504 main hits in total).
- Backup hit positions: 1st 118, 2nd 99, 3rd 84 (301 backup hits in total).
- Main/backup group hit counts overlap; there were 648 unique races with at least one hit in either group.
- Legacy blank-label subset: main positions 136 / 131 / 117; backup 103 / 81 / 80. This preserves a clear main-ticket order gradient, while backup hit counts also decline by slot.
- Pairwise model subset: main positions 48 / 39 / 31; backup 14 / 18 / 4. Main order gradient remains visible, but backup position 2 slightly exceeds position 1 in this smaller sample.
- Payouts >= ¥10,000 in the legacy blank-label subset: main positions 1/2/3 = 1/5/4; backup positions 1/2/3 = 4/8/6. The later pairwise subset had no >=¥10,000 hit in these position counts.
- Across all rows, backup positions 2 and 3 account for 14 of the 18 legacy high-payout hits, while main positions 2 and 3 account for 9 of 10. These are realized outcome frequencies, not a causal effect of slot position.

### Interpretation and decision
- Do not shuffle or reverse ticket order: observed main hit frequency declines with position in both the legacy and pairwise subsets. The backup ordering is less stable, especially in the pairwise sample, and needs a larger out-of-time sample before any positional change.
- Preserve the existing backup portfolio's upside function for now: the historical high-payout hits are disproportionately found outside backup slot 1, but the evidence does not show that moving those tickets would improve fixed-budget hit rate or ROI.
- HOLD: no ticket-selection, ordering, staking, or production changes. This audit does not establish a hit-rate or ROI improvement; it only supports retaining current ordering pending stronger prospective validation.
- Limitations: realized hit position is conditioned on the current selector's output; payout counts are sparse and heavy-tailed; date-level dependence and market odds are not controlled; the 53 partial-course rows are too few for policy inference.


## Batch 187 — First-place axis omission versus second/third-place combination miss (2026-12-26)

### Purpose and method
Separate six-ticket misses into (A) the winning first-place lane was absent from every ticket's first position, and (B) the winning first-place lane was represented, but the exact 1-2-3 combination was not. This identifies whether errors arise before or after axis selection.
- Joined predictions and settled results on date/stadium/race; 4,255 settled matched races, 2026-11-24 through 2026-12-21.
- Axis inclusion means the winner's first-place lane appears as the first element of at least one of the six stored combinations. This is a retrospective diagnostic, not a live feature.
- Read each race's stored `evaluation_details` rankings and summed the five existing field point maps (national/local win rate, motor top-2, average ST, exhibition time) to obtain a descriptive aggregate lane rank. It is not a new trained model; exhibition rank is absent when exhibition data is unavailable.

### Results
- Winning first-place lane was present in at least one ticket axis in 3,114/4,255 races (73.19%); absent in 1,141/4,255 (26.81%).
- The 1,141 axis-omitted races are structurally unwinnable with the stored six tickets: 0 hits, ¥0 return, ¥631,800 stake.
- Axis-included races had 648 hits in 3,114 (20.81%); aggregate return ¥1,634,810 on ¥1,868,400 stake (87.50% ROI). This group includes the 53 partial-course rank-point rows.
- By model:
  - Legacy blank-label: axis omitted 1,053/3,701, 0 hits; axis included 648/2,648, 24.47% hit, 102.60% ROI.
  - Pairwise Plackett-Luce: axis omitted 74/501, 0 hits; axis included 154/427, 36.07% hit, 78.41% ROI.
  - Partial-course rank-point: axis omitted 14/53, 0 hits; axis included 3/39, 7.69% hit, 16.37% ROI.
- In axis-omitted races with aggregate ranks available (1,128):
  - Winning first-place lane's mean aggregate rank was 4.58; only 119 (10.55%) ranked in the aggregate top three.
  - Individual-field top-three frequency: national win rate 377/1,128 (33.42%); local win rate 402/1,128 (35.64%); motor top-2 381/1,128 (33.78%); average ST 484/1,128 (42.91%); exhibition 194/454 (42.73%).
- In axis-included races (3,071 with aggregate ranks), mean winner aggregate rank was 1.82; 3,017 (98.24%) were aggregate top three.

### Interpretation and decision
- The largest hard ceiling is first-place axis coverage: more than one quarter of settled races had no ticket whose first lane matched the eventual winner. No second/third-place reshuffle can repair those races.
- However, blindly expanding the axis pool is not validated: omitted winners usually ranked low in the existing aggregate, and adding axes would displace combinations under the fixed six-ticket budget. Need a separate chronological shadow test for a narrowly defined alternative axis policy and its displaced-ticket regret.
- Do not use the retrospective ROI split as a forecast claim; it is conditioned on the realized winner's axis inclusion. The partial-course subset is small and weak.
- HOLD: no production changes. This is an error-location result, not a demonstrated hit-rate or ROI improvement.


## Batch 188: Third-ranked axis one-slot rescue test (fixed six tickets)

### Question and method
- Follow-up to Batch 187: can a third aggregate-ranked first-place axis be covered by changing only one ticket, without increasing the six-ticket budget?
- Joined `data/predictions.csv` to `data/race_results.csv` by date/venue/race; required a settled result, six existing tickets, and parseable pre-race `evaluation_details`.
- Reconstructed a pre-race lane score by summing each metric's stored points multiplied by its stored weight; ranked lanes by this score. No result or payout was used to choose the replacement.
- Candidate policy: if the third-ranked lane is not already a ticket's first lane, find the weakest-scored existing first-lane axis and replace its last-listed ticket's first lane with the third-ranked lane, retaining that ticket's second/third lanes. If this would duplicate a lane, do not swap. Exactly six tickets and ¥600 stake remain.
- This is a deliberately narrow shadow heuristic, not a claim that a low-ranked lane should generally be added. The test uses only existing ticket tails and stored pre-race scores.

### Results
- 4,199 eligible settled rows: 3,645 legacy/unlabelled rows and 554 pairwise Plackett-Luce rows.
- Legacy/unlabelled aggregate (mostly historical development period): baseline 637/3,645 hits (17.48%), ¥1,572,780 return / ¥2,187,000 stake (71.91% ROI). One-slot axis-3 variant: 630 hits (17.28%), ¥1,671,110 return (76.41% ROI). It rescued 7 baseline misses but displaced 14 baseline hits; net hit count fell by 7. Return rose ¥98,330 because the retained/added hit payouts were uneven, not because hit rate improved.
- Pairwise model cohort, 554 rows from Dec 18–21: baseline 157/554 (28.34%), ¥204,710 / ¥332,400 (61.59% ROI). Variant 156/554 (28.16%), ¥215,720 / ¥332,400 (64.90% ROI). It rescued 2 misses but lost 3 baseline hits; net hit count fell by 1. Return increased ¥11,010 due to payout mix.
- Pairwise daily hit counts baseline → variant: Dec 18, 27→28 (one rescue); Dec 19, 35→35; Dec 20, 50→47 (three displaced hits); Dec 21, 42→43 (one rescue). The apparent aggregate ROI gain is not consistent across days.
- For comparison, replacing with the fourth-ranked axis on the pairwise cohort yielded 152/554 hits (27.44%) and 60.24% ROI; fifth-ranked yielded 147/554 (26.53%) and 61.65% ROI. Neither is attractive.

### Interpretation and decision
- A third-ranked axis one-slot swap does not improve hit count in either cohort; the pairwise result is especially fragile across four days.
- The ROI increase is driven by payout composition and comes with displaced winning tickets. It does not establish a repeatable return advantage or positive expected value.
- HOLD: do not change production ticket selection. Keep the current six-ticket output and preserve this as a shadow-only hypothesis. A credible next test needs a longer, later chronological holdout and an explicitly calibrated first-place probability / displacement-cost criterion rather than rank position alone.
- No production changes; no demonstrated hit-rate improvement; ROI uplift is exploratory and unvalidated.


## Batch 189: Score-gap gated third-axis swap (chronological cross-model shadow test)

### Question and method
- Batch 188 showed that an unconditional third-ranked-axis swap did not improve hit count. This batch tests whether the swap should be restricted to races where the stored weighted-score gap between ranks 2 and 3 is small.
- Reconstructed lane scores strictly from each prediction's stored `evaluation_details`: sum(metric points × stored metric weight), then rank lanes. No result/payout was used in the swap decision.
- Candidate action remains a single ticket replacement: when rank-3 lane is not already represented as a first-place axis and rank-2 minus rank-3 score gap is at or below threshold T, replace the last-listed ticket under the weakest existing first-place axis with the rank-3 lane, preserving its second/third lanes. Six tickets and ¥600 stake remain fixed.
- Chronological design: use legacy/unlabelled rows through 2026-12-17 as development/train; test on pairwise Plackett-Luce rows from 2026-12-18 through 2026-12-21. Because the model cohort changes across the split, this is a cross-model transport check, not a clean same-model holdout. Only rows with six complete score ranks and six tickets were eligible.

### Results
- Development cohort: 3,588 legacy settled rows. Baseline 627 hits (17.47%), ROI 71.66%.
- Threshold sweep T=0,1,2,3,4,5,6,8,10,12,15,20,30,100. T=20 had the highest development ROI among tested thresholds (76.41%; 622 hits, 17.34%), while hit count was five below baseline. This threshold was selected using development data only.
- Test cohort: 501 eligible pairwise rows (out of 554 pairwise rows; 53 did not have a complete six-lane score ranking). Baseline 154 hits (30.74%), ¥200,880 return / ¥300,600 stake (66.83% ROI).
- Applying T=20 to the later pairwise cohort: 154 hits (30.74%, no hit-rate gain), ¥212,990 return / ¥300,600 stake (70.85% ROI), +¥12,110 return and +4.02 percentage points ROI versus baseline.
- Test displacement accounting: 2 baseline misses were rescued and 2 baseline hits were displaced; net hit count unchanged. 187 rows triggered a ticket swap. Daily hit counts baseline→variant: Dec18 27→28; Dec19 35→35; Dec20 50→48; Dec21 42→43. Daily return changes were +¥10,440, ¥0, -¥5,040, and +¥6,710 respectively.
- Nearby thresholds were unstable: T=12 yielded 153 hits and 66.59% ROI; T=15 yielded 153 hits and 68.62% ROI; T=30 yielded 153 hits and 70.49% ROI. The modest T=20 result is not a smooth threshold response.

### Interpretation and decision
- Score-gap gating improves neither holdout hit count nor the number of correctly covered races; it only changes which winning payouts are retained. The ROI uplift is therefore highly sensitive to four days of payout composition and should not be interpreted as a proven expected-return improvement.
- The train and test model families differ, and the test covers only four dates; transportability and statistical uncertainty remain substantial.
- HOLD: do not deploy. Keep the T=20 policy shadow-only. A next validation should use a longer same-model prospective holdout, and evaluate calibrated first-place probabilities / expected marginal ticket value rather than this raw score gap alone.
- No production changes; no demonstrated hit-rate improvement; ROI result is exploratory and unvalidated.


## Batch 190 — Legacy aggregate-score softmax calibration, chronological holdout
- Purpose: test whether the legacy five-feature aggregate score can be converted into a usable six-lane win-probability distribution without changing its rank order or tickets.
- Data: joined `data/predictions.csv` and `data/race_results.csv` by date/stadium/race; only records with all five feature-point maps and a valid settled winning lane. 3,645 legacy rows available overall; 3,108 legacy training rows through 2026-12-14; 537 legacy holdout rows from 2026-12-15 through 2026-12-21. Partial-course rank-point rows excluded. Pairwise Plackett-Luce rows are not calibrated here because there are no pre-holdout rows for that model in this joined sample.
- Method: sum the five existing feature point maps per lane, convert six lane scores to softmax probabilities. Fit one temperature by minimizing training log loss (grid 0.5–30, step 0.1); apply the fixed temperature to the later holdout. This is a probability-scale transform only; it does not change lane ranking, ticket order, or the six stored combinations.
- Training-selected temperature: 11.6.
- Holdout (n=537): unscaled softmax temperature 1.0 — multiclass Brier 1.2184, log loss 6.2794. Temperature 11.6 — Brier 0.7797, log loss 1.6235. Uniform six-lane reference — Brier 0.8333, log loss 1.7918. Thus the calibrated score distribution beats the uniform reference on both proper scores in this holdout; raw overconfident softmax is materially miscalibrated.
- Limitations: the holdout is one seven-day block and only 537 legacy races; no venue/racer subgroup stability, confidence intervals, independent second holdout, or comparison to an empirically estimated base-rate prior yet. Calibration does not improve top-1 ranking accuracy by construction and does not prove higher ticket hit rate or ROI. Pairwise model probability calibration remains untested due to zero training rows under that model label in the pre-holdout period.
- Portfolio/expected-value limitation: available historical files provide settled winning combination and payout but not a complete, time-stamped pre-race trifecta odds surface for all 120 combinations. Therefore the displaced-ticket expected value cannot be calculated honestly from this dataset; payout-weighted hindsight is not a substitute for pre-race expected value.
- Decision: RESEARCH CANDIDATE ONLY / HOLD. Keep production logic and six tickets unchanged. Next test should check stability by date and venue, fit shrinkage/temperature only on training folds, and use a timestamped full-coverage odds source before claiming expected-value or ROI improvement.


## Batch 191 — Calibration stability by date and venue
- Follow-up to Batch 190: reused the same fixed legacy temperature (11.6), with no refit on holdout data. Rejoined current prediction/result CSVs and retained only legacy rows with all five feature-point maps and a valid settled winning lane.
- Actual available chronological holdout is 537 races across four dates (2026-12-15 to 2026-12-18), not seven dates: legacy-model rows are absent on later dates in the current joined export. The 537-race overall holdout result in Batch 190 is unchanged.
- Daily calibrated proper scores beat the uniform six-lane reference on all four available dates:
  - 12/15 n=156: Brier 0.7957, log loss 1.6605.
  - 12/16 n=168: Brier 0.7910, log loss 1.6681.
  - 12/17 n=156: Brier 0.7579, log loss 1.5577.
  - 12/18 n=57: Brier 0.7622, log loss 1.5713.
  - Uniform reference: Brier 0.8333, log loss 1.7918.
- Venue audit: 19 of 24 venues represented, with only 8–45 races per venue. The calibrated aggregate Brier beat uniform in 18/19 represented venues; venue 5 (n=29) was worse (0.8560 vs 0.8333), and its log loss was also worse (1.8144 vs 1.7918). This sample is too small for venue-specific tuning or deployment.
- Top-1 ranking accuracy did not change because temperature scaling preserves score order. The test therefore supports probability-scale calibration stability across the four observed dates, not hit-rate or ROI improvement.
- Limitation: dates after 12/18 lack legacy-model observations in the current joined export; venue samples are small and non-independent. The next proper replication requires a later chronological period with the same legacy scoring inputs, and venue-level shrinkage rather than per-venue independent fitting.
- Decision: keep temperature 11.6 as a shadow research candidate only; no production changes. Do not claim universal venue stability or betting improvement.


## Batch 192 — Pairwise cohort feature ablation: motor-score contribution to first-place ranking (2026-12-26)

### Purpose and method
- Audit whether the existing weighted aggregate lane score is being pulled away from the actual winning first-place lane by any one of its five input features. This is a ranking diagnostic only; it does not reconstruct or change the Plackett–Luce ticket selector.
- Joined current predictions and settled results by date/venue/race. Restricted to the same-model `pairwise_plackett_luce_2025_v1` cohort: 501 settled races, 2026-12-18 through 2026-12-21.
- Reconstructed the stored aggregate score as the sum of each feature's saved point map multiplied by its saved weight. Re-ranked lanes after removing one feature at a time; no outcomes or payouts were used to form the scores.
- For the headline top-rank comparison, ties were treated neutrally: if the winner shared the highest score with k lanes, it contributed 1/k rather than being arbitrarily resolved by lane number. Top-three coverage uses the corresponding fractional treatment at the boundary.

### Results
- Full five-feature aggregate: tie-aware top-1 equivalent 135.5/501 (27.05%); top-3 equivalent 360.0/501 (71.86%).
- Remove motor_top_2_percent entirely: top-1 equivalent 168.0/501 (33.53%), a +6.49 percentage-point difference; top-3 equivalent 357.67/501 (71.39%), -0.47pp.
- Removing national_win_rate reduced top-1 to 22.95% under deterministic lane tie-break; national win rate was the strongest individual feature in the separate field-rank audit (164/501 top-ranked, 32.73%). This indicates the national signal should be retained.
- Individual field top-1 hit counts in the same 501-race cohort: national win rate 164/501 (32.73%); local win rate 134/501 (26.75%); motor top-2 96/501 (19.16%); average start timing 133/501 (26.55%); exhibition time 111/382 valid observations (29.06%).
- The no-motor result is a retrospective four-day ablation. It is not a ticket-level hit-rate or ROI test; the 501-race cohort is small, the feature ranks are correlated, and removing a feature changes tie frequency and score geometry.

### Interpretation and decision
- Motor top-2 has the weakest individual first-place ranking in this cohort, and its removal improves the aggregate's tie-aware top-1 ranking while barely changing top-three coverage. This is a concrete reason to test a reduced motor contribution, not evidence that motor data is generally useless: it may still help second/third-place ordering or identify upside.
- Keep national win-rate signal. Do not remove motor from production or change any weights yet.
- Next validation: compare a small predeclared motor-weight ladder (current 2, reduced 1, zero) on a strictly later same-model holdout, scoring both winner-axis ranking and the fixed six-ticket hit/ROI portfolio; preserve the current model as control.
- Decision: SHADOW CANDIDATE ONLY / HOLD. No production code, weights, tickets, stakes, or schedules changed. No hit-rate or ROI improvement demonstrated.


## Batch 193 — Frozen Plackett–Luce live-shadow probability audit + Batch 192 attribution correction (2026-12-26)

### Batch 192 attribution correction (important)
- Re-inspected `main.py` and `trifecta_live_model.py`. The `evaluation_details` field in `predictions.csv` is produced by the established `predict_race()` rank-points baseline before the Plackett–Luce shadow output is selected. Therefore, Batch 192's feature-rank ablation on the 501 rows labelled `pairwise_plackett_luce_2025_v1` actually measures the embedded rank-points baseline feature maps, not the frozen Plackett–Luce model.
- Withdraw Batch 192's interpretation that removing motor improves the Plackett–Luce model or that its result supports reducing the PL motor contribution. The reported numbers may be retained only as a rank-points baseline diagnostic; they must not be used to tune or describe the PL model.
- The frozen PL inference uses a 26-column feature vector (six continuous racer attributes with missingness indicators, course one-hot, lane one-hot, course-lane difference and course-missing indicator), pairwise linear logits, then Plackett–Luce ranking. It is not the five-weight rank-points model. No PL motor ablation has yet been performed.

### Correct PL shadow evaluation
- Sources: `data/predictions_probability_shadow.csv` and `data/results_probability_shadow.csv`, joined by date/venue/race. Keep model version `pairwise_plackett_luce_2025_v1`; exclude partial-course rows and retain only course_known_count 0 or 6.
- Usable paired shadow cohort: 2,346 races, 2026-12-05 through 2026-12-21. Chronological split: 1,788 races before 2026-12-18; 558-race holdout 2026-12-18 through 2026-12-21.
- Fixed-six ticket event: at least one of the six saved trifecta combinations matches the result. Training: 557/1,788 hits (31.15%); mean predicted six-ticket probability 30.74%; Brier 0.2063 versus constant training-rate reference 0.2145. Holdout: 177/558 hits (31.72%); mean predicted probability 32.16%; Brier 0.2120 versus train-rate constant reference 0.2166. Aggregate event probability is reasonably aligned in this holdout, with a modest Brier improvement over the constant reference.
- Holdout simulated portfolio: 558 races × ¥600 = ¥334,800 stake; ¥233,810 return; ROI 69.84%; net -¥100,990. Thus calibration is not equivalent to profitable ticket selection.
- Full 2,346-race shadow cohort: 734/2,346 hit races (31.29%); mean predicted six-ticket probability 31.07%; ¥1,407,600 stake; ¥983,790 return; ROI 69.89%; net -¥423,810.
- Top-1 lane probability is materially underconfident in the holdout: mean forecast 46.88% vs observed top-1 lane win frequency 57.35%; Brier 0.2480 vs constant training-frequency reference 0.2447. Do not apply a top-1 probability calibration or use it as a confidence label without further chronological validation.
- Model-version output and shadow-result files are the appropriate sources for evaluating the PL model; `evaluation_details` in the primary predictions file is not.

### Decision and next work
- The six-ticket event probability passes a basic chronological aggregate-calibration check, but the portfolio remains materially loss-making. Keep the model shadow-only; no production changes.
- Do not tune PL motor influence based on Batch 192. A valid feature ablation requires rerunning `predict_probability_race()` counterfactually with a declared transformation to the motor input, then evaluating on a later untouched holdout with paired ticket hit, ROI, and probability scores. The frozen model's learned coefficient alone is not an ablation result.
- Decision: HOLD. Calibration signal is promising; profitability is not demonstrated. Preserve all six tickets and current model as control.


## Batch 194 — Plackett–Luce motor ablation: input-parity gate failed (2026-12-26)

### Purpose and audit
- Follow-up to Batch 193: attempt a true counterfactual motor-input ablation by rerunning the frozen `predict_probability_race()` logic, rather than using the unrelated `evaluation_details` rank-points maps.
- Reconstructed the frozen 26-feature inference from `trifecta_live_model.py` and `data/trifecta_probability_model.json`. Candidate live inputs were taken from the latest six-racer record in `data/snapshots/race/` at or before each saved shadow prediction's `generated_at`; a second parity check used the nearest available six-racer snapshot.
- Compared reconstructed six-ticket outputs at unchanged motor input against the exact stored `main_candidates + backup_candidates` for the same PL shadow rows. This is the required control-parity check before interpreting any counterfactual.

### Results
- For 703 PL shadow predictions dated 2026-12-18 through 2026-12-21, 559 had a six-racer snapshot available in the four daily race snapshot files inspected.
- Latest snapshot at or before `generated_at`: exact six-ticket parity on only 162/559 (28.98%).
- Nearest snapshot regardless of before/after: exact parity on 232/559 (41.50%); median timestamp offset was 0 minutes, so timestamp proximity alone does not explain the mismatch.
- A preliminary motor ladder (current / half-strength toward the model default / replace motor value with default and mark missing) was run on the subset with settled results, but its unchanged-motor reconstruction did not reproduce the stored model outputs. Therefore those counterfactual hit/ROI figures are invalid as model comparisons and are deliberately not reported as evidence.
- The parity gap indicates that the retained race snapshots are not the exact input state used by the shadow prediction, or that some input/source/normalization detail is not represented in those snapshots. It would be unsafe to infer that weakening or removing motor improves or worsens PL.

### Decision and next work
- HARD HOLD: no motor-weight/input change, no production changes, and no model adoption.
- Before any valid ablation, identify the exact raw six-lane input payload (or persist it alongside each shadow prediction) and reproduce the saved six tickets at 100% parity on a control cohort. Only then compare predeclared motor transformations on a later untouched holdout.
- This batch produces no demonstrated hit-rate, ROI, or calibration improvement. It prevents a false conclusion from non-parity data.


## Batch 195 — Restore PL replay parity with the official-beforeinfo overlay; corrected motor ablation (2026-12-26)

### Replay-source correction
- Batch 194 reconstructed from the ordinary race snapshot alone. That was incomplete: main.py calls race_with_official_beforeinfo(race, official_snapshot) before predict_probability_race(), overlaying official course_number and exhibition_time into preview.racers. The ordinary race snapshot stores the unmodified API race object, so omitting this overlay caused the low replay parity.
- Rebuilt each race from the retained six-racer race snapshot and, where the shadow row records official_snapshot_captured_at, overlaid the official snapshot with that exact timestamp. The race snapshot was selected by matching its embedded saved prediction tickets when available; otherwise the nearest complete six-racer snapshot was used.
- On the settled, complete-course PL holdout (2026-12-18 to 2026-12-21), the unchanged-model control reproduced the stored six tickets on **558/558 races (100%)**. The 559 forecast-row cohort had 558 matched settled outcomes. The official timestamped snapshot was found for 465/558 settled rows; the remaining rows required no official overlay to reproduce their stored tickets.
- Important limitation: this is exact **ticket-output parity**, not proof that every one of the 26 input columns was byte-for-byte captured for every race. For some rows no race snapshot carried the same embedded ticket set, so the nearest complete six-racer snapshot was used. Future shadow rows should persist the exact six-lane feature payload or a lossless input record and its fingerprint at inference time.

### Corrected exploratory motor-input counterfactual
- With control parity restored, reran the frozen PL inference on the same 558 settled races. Motor transform was predeclared as shrink observed motor top-2 percentage toward the model default (35) by a factor alpha; missingness indicator was preserved. Alpha=1 is unchanged control, 0.5 halves the deviation from 35, and 0 replaces observed motor values with 35.
- Control: 177/558 hits (31.72%), stake ¥334,800, return ¥233,810, ROI 69.84%, net -¥100,990.
- Half-strength motor (alpha=0.5): 175/558 (31.36%), return ¥235,680, ROI 70.39%, net -¥99,120. Relative to control: -0.36 percentage points hit rate, +0.56pp ROI, +¥1,870 net; 4 newly hit races and 6 control hits lost. Hit counts by date were 51, 35, 48, 41 versus control 50, 35, 50, 42, so the tiny aggregate return lift is not a stable hit-rate gain.
- Motor-to-default (alpha=0): 171/558 (30.65%), return ¥219,350, ROI 65.52%, net -¥115,450. Relative to control: -1.08pp hit rate, -4.32pp ROI, -¥14,460 net; 6 newly hit races and 12 control hits lost.
- This is a corrected retrospective exploratory rerun on the same four-day holdout previously inspected, not an untouched confirmation. The half-strength ROI difference is small and payout-sensitive; full removal clearly degrades this sample but is not a universal causal estimate.

### Decision
- **HOLD full motor input unchanged.** No demonstrated stable hit-rate or ROI improvement from reducing motor influence; do not tune motor strength from this reused four-day sample.
- Before any prospective motor experiment, persist the exact model input vector / source timestamps alongside each shadow prediction. Then freeze a predeclared alpha candidate and evaluate on a later untouched chronological block with paired date-level hit and return reporting.
- No production code or live prediction changes in this batch.
## Batch 196 — PL inference input audit and forward-validation readiness (2026-12-26)

### Scope
- Checked the current research branch's main.py, trifecta_live_model.py, frozen model JSON, and the complete PL shadow prediction/result CSVs.
- No production files or live prediction logic were changed.

### Findings
1. The PL inference vector is built inside build_live_vectors() and is not returned by predict_probability_race(). The vector contains 26 values per lane: six continuous inputs each paired with a missingness flag, six course one-hot values, six lane one-hot values, course-minus-lane, and course-missing.
2. The shadow CSV records ticket/probability summaries, course counts/masks, and the official snapshot timestamp. It does not persist the actual six-lane feature vectors, raw source values for the six continuous inputs, per-field missingness, model parameter hash, or a canonical inference-input fingerprint.
3. main.py overlays official beforeinfo course_number and exhibition_time onto the ordinary race object before PL inference. The current course masks and official timestamp help identify part of this overlay, but they do not prove all 26 feature inputs were identical during retrospective reconstruction.
4. Current shadow files contain 2,784 prediction rows through 2026-12-22 and 2,638 result rows only through 2026-12-21. The 144 predictions on 2026-12-22 have no joined result rows yet. Therefore there is no settled, untouched post-2026-12-21 PL cohort available for prospective confirmation in this data snapshot.

### Recommended research-branch instrumentation (not implemented)
For each newly generated PL shadow row, persist a compact, deterministic audit payload:
- feature_schema_version, model_version, and SHA-256 of the exact model JSON bytes (or canonicalized model parameters);
- all six lane vectors exactly as consumed by inference (156 numeric values total), preferably canonical JSON rather than reconstructing from snapshots;
- per-lane raw six-feature inputs and missingness flags, if payload size permits;
- source provenance/timestamps for base race data and official beforeinfo, plus the official snapshot ID/captured_at;
- SHA-256 of canonicalized feature payload and a boolean inference-complete marker.
Keep this instrumentation shadow-only; do not alter ticket selection, model coefficients, or production behavior. Add unit tests that (a) recompute the stored vector fingerprint, (b) replay stored vectors through the frozen model and reproduce all six tickets/probability summaries, and (c) verify missing-value handling and the official-beforeinfo overlay.

### Validation decision
- Model performance: not evaluated; no new hit-rate or ROI gain established.
- Forward validation: HOLD until settled results after 2026-12-21 are available.
- Input reproducibility: current logging is insufficient for exact future forensic replay; the proposed feature-payload logging would close the main gap.
- Production: no change. Research-branch instrumentation should be tested independently before any merge.
## Batch 197 — PL shadow inference audit payload implementation (research branch only, 2026-12-26)

### Changes implemented
- Added deterministic canonical JSON serialization and SHA-256 fingerprints for the exact 6-lane × 26-feature PL input vectors and the frozen model parameter object.
- Added feature schema version, serialized feature vectors, input fingerprint, and model-parameter fingerprint to the PL shadow inference output.
- Added an inference replay function that accepts the stored vectors and frozen model parameters, validates six lanes × 26 finite values, and recomputes the six tickets and probability diagnostics without rebuilding inputs from snapshots.
- Persisted the PL model's raw inference tickets/axis/probability diagnostics separately from the selected shadow tickets. This matters because the partial-course fallback can replace selected tickets with rank-baseline tickets; the raw PL output must remain independently replayable.
- Added the API race-payload capture time, alongside the existing official-beforeinfo capture timestamp.
- Extended unit tests to check vector dimensions, deterministic fingerprints, model fingerprint, schema version, and replay equivalence.

### Validation status
- GitHub Actions Prediction Logic Tests run #50 completed successfully on the initial implementation commit (head 7a9ebdab).
- Subsequent additive raw-PL-output fields and their test assertions were committed afterward; a new CI run for the final branch head was not returned by the available run lookup, so those latest assertions are not yet claimed as CI-verified.
- All three modified source/test files were fetched again from the research branch after writes. No production branch or live ticket-selection logic was changed.

### Decision
- Research-only instrumentation is in place; no prediction performance gain is claimed.
- HOLD any model or production adoption until the final test suite is confirmed green and a later untouched settled cohort can be replayed from stored vectors and evaluated.
- New shadow rows should now carry the exact input payload needed to prevent the Batch 194/195 retrospective reconstruction ambiguity.
## Batch 198 — PL replay payload validation hardening (2026-12-26)

### Audit and changes
- Re-audited the Batch 197 integration path: main.py spreads the returned PL shadow dictionary into the shadow CSV row. The fallback only replaces the selected ticket/probability fields; the separate pl_inference_* raw PL fields and feature payload remain intact. This confirms raw PL outputs are not overwritten by the partial-course fallback.
- Hardened replay lane-key normalization so JSON string keys and integer lane keys are handled consistently before exact six-lane validation.
- Extended unit tests to verify fingerprint invariance to JSON key order, raw PL top1/six-ticket/mass diagnostics against vector replay, and rejection of malformed 25-value lane vectors.
- Re-fetched the modified model and test files after writes; both matched their returned content SHAs.

### CI status
- The final-head Prediction Logic Tests workflow run #54 was created for commit 57aadc3965d42e7d90a185edf0793fe663fa9889.
- At the time of this record, the job was still in progress at checkout; no final pass/fail conclusion is claimed.
- Earlier run #50 passed, but it ran against the earlier initial implementation, not this final hardened commit.

### Decision
- Research-only; no production selection changes.
- Input replay design is materially more robust, but final CI remains pending and no hit-rate/ROI gain has been demonstrated.
- Keep production adoption on HOLD until final-head CI passes and new settled shadow data supports forward replay.
## Batch 199 — Batch 198 final CI and shadow-data freshness audit (2026-12-26)

### CI result
- Prediction Logic Tests run #54 for final Batch 198 code commit 57aadc3965d42e7d90a185edf0793fe663fa9889 completed successfully; all listed job steps, including Run ranking tests, concluded success.
- Snapshot Storage Migration Checks run #460 for the same code commit also completed successfully.
- The current research branch head is 3d5ad9c290bc42e559773c33fe45836aa29db481 (Batch 198 knowledge-base record commit). The CI run was attached to the preceding code commit; the following commit only changed this knowledge-base file.

### Forward-data availability
- Re-fetched the tracked shadow files. predictions_probability_shadow.csv contains 2,784 rows, latest prediction date 2026-12-22; results_probability_shadow.csv contains 2,638 rows, latest settled date 2026-12-21.
- The tracked prediction CSV still has the legacy 19-column header and no stored feature_vectors_json, payload hash, model hash, or raw PL output audit columns. Therefore the new replay payload implementation has not yet been populated in the committed shadow dataset.
- No new settled post-2026-12-21 PL cohort is present. The 144 predictions dated 2026-12-22 remain outside the settled results file.
- main.py rewrites the probability shadow CSV using PROBABILITY_SHADOW_FIELDS on its normal run; historical records loaded under the old header will have empty values for newly introduced audit fields, while future generated rows can populate them. This is a storage-format transition, not retrospective recovery of old exact feature vectors.

### Decision
- Keep production adoption on HOLD. CI now verifies the Batch 198 code changes, but no new forward replay cohort exists and no hit-rate/ROI improvement has been measured.
- Next useful evidence requires a subsequent normal data-collection run that writes the expanded schema, then a settled cohort with non-empty feature vectors and matching payload/model fingerprints.


## Batch 200 — PL forward-audit instrumentation execution-path blocker (2026-12-26)

### Findings
- Re-fetched the repository metadata: the default branch is `main`; the prediction workflow `.github/workflows/main.yml` is scheduled on the default branch and its checkout step explicitly uses `ref: main`.
- Compared `main.py` on `main` with the research branch. The research branch contains the Batch 197/198 expanded `PROBABILITY_SHADOW_FIELDS` and writes the exact feature vectors/fingerprints/raw PL inference fields. The default-branch `main.py` does not contain `feature_vectors_json` or the corresponding new audit schema.
- Therefore normal scheduled production runs cannot populate the new replay payload while this code exists only on `research/multi-team-pilot`. The lack of new payload rows is not merely a wait-for-settlement issue; the scheduled execution path is still running the old default-branch code.
- The research branch code itself builds the PL shadow prediction after applying the official-beforeinfo overlay, carries the replay payload in the shadow dictionary, and writes it via the expanded field list. This path is present on the research branch.
- Existing shadow CSV still has the old 19-column header, latest prediction date 2026-12-22, and latest settled result date 2026-12-21. No prospective cohort with stored vectors is available.

### Decision and safe next step
- Do not change `main`, merge, or alter live ticket selection without explicit user approval.
- The next valid route is either (a) user-approved merge of only the audit instrumentation after a final review, or (b) a separate research-branch workflow that explicitly checks out the research branch and writes isolated research artifacts. Do not assume workflow_dispatch from the research branch is sufficient: the current production workflow hardcodes checkout of `main`.
- Until one of those routes is authorized and executed, no new feature-payload data can be expected from the scheduled production collector. Continue retrospective analysis only where valid data exists; no hit-rate or ROI improvement is claimed.

### Verification
- Repository default branch confirmed as `main` via GitHub repository metadata.
- `.github/workflows/main.yml` on `main` re-fetched and inspected: scheduled workflow, explicit checkout `ref: main`.
- `main.py` re-fetched from both refs: research branch has audit fields; `main` does not.
- Current shadow prediction/result files re-fetched; no schema/data extension since Batch 199.
